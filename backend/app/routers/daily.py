"""Daily 100-question test, weak-area practice and the progress page of one candidate."""
import random
from collections import defaultdict
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import LAB_ASSISTANT_ZOOLOGY
from ..database import get_db
from ..models import Attempt, Paper, Question
from ..question_bank import BLUEPRINT, MIN_ANSWERED, compose, load, plan_counts
from ..schemas import StartDaily, StartPractice, iso
from ..scoring import max_score_for, percentage_for, score_for
from ..syllabus import FOCUS_BELOW, STRONG_FROM, ZOOLOGY, with_syllabus_tags
from .exam import _attempt_state, _expire_if_needed, _key, begin

router = APIRouter(prefix="/api", tags=["daily"])

EXAM = LAB_ASSISTANT_ZOOLOGY
DAILY_MINUTES = 120
PRACTICE_QUESTIONS, PRACTICE_MINUTES = 50, 60


def _today() -> str:
    return datetime.now().date().isoformat()


def _nice(day: str) -> str:
    d = datetime.fromisoformat(day)
    return f"{d.day} {d:%b %Y}"


def _attempts(db: Session, key: str) -> list[Attempt]:
    """Finished tests of this candidate on this exam, oldest first."""
    rows = db.scalars(select(Attempt).join(Paper).where(Attempt.candidate_key == key, Paper.exam == EXAM)
                      .order_by(Attempt.started_at)).all()
    for a in rows:
        _expire_if_needed(db, a)
    return [a for a in rows if a.status == "submitted"]


def _mastery(attempts: list[Attempt]) -> dict[str, dict]:
    """Chapter -> questions, correct, wrong, skipped and mastery over all finished tests.

    Unanswered questions of a test that was hardly tried say nothing, so such a test is left out.
    """
    units = {u: {"unit": u, "total": 0, "correct": 0, "wrong": 0, "unanswered": 0,
                 "topics": defaultdict(lambda: [0, 0])} for u in ZOOLOGY}
    for a in attempts:
        if len(a.answers or {}) * 5 < a.total_questions:
            continue
        for q in with_syllabus_tags(a.paper):
            if q.subject not in units:
                continue
            u, chosen = units[q.subject], (a.answers or {}).get(str(q.id))
            outcome = "unanswered" if not chosen else "correct" if chosen == q.correct_option else "wrong"
            u["total"] += 1
            u[outcome] += 1
            u["topics"][q.topic][0] += 1
            u["topics"][q.topic][1] += outcome == "correct"
    for u in units.values():
        u["mastery"] = round(u["correct"] / u["total"] * 100, 1) if u["total"] else 0.0
        u["status"] = ("not_tested" if u["total"] < MIN_ANSWERED else "focus" if u["mastery"] < FOCUS_BELOW
                       else "improve" if u["mastery"] < STRONG_FROM else "strong")
    return units


def _question_history(db: Session, key: str) -> tuple[dict[str, int], set[str], set[str], int]:
    """What this candidate has been asked: concept -> tests ago, concepts to retry, exact questions, tests made."""
    papers = db.scalars(select(Paper).where(Paper.owner_key == key).order_by(Paper.id.desc())).all()
    seen, last_result, texts = {}, {}, set()
    for ago, paper in enumerate(papers, start=1):
        attempt = next((a for a in paper.attempts if a.status == "submitted"), None)
        for q in paper.questions:
            if not q.concept:
                continue
            seen.setdefault(q.concept, ago)
            if q.correct_option:
                texts.add(q.text + q.options["ABCD".index(q.correct_option)])
            if attempt and q.concept not in last_result:  # newest first: only the latest answer counts
                last_result[q.concept] = (attempt.answers or {}).get(str(q.id)) == q.correct_option
    return seen, {c for c, ok in last_result.items() if not ok}, texts, len(papers)


def _make_paper(db: Session, key: str, kind: str, title: str, minutes: int, counts: dict[str, int], day: str) -> Paper:
    seen, retry, texts, _ = _question_history(db, key)
    paper = Paper(title=title, exam=EXAM, duration_minutes=minutes, status="published", extraction_notes=[],
                  kind=kind, owner_key=key, day=day)
    for number, q in enumerate(compose(random.Random(), counts, seen, retry, texts), start=1):
        paper.questions.append(Question(number=number, **q))
    db.add(paper)
    db.commit()
    return paper


def _todays(db: Session, key: str) -> list[Paper]:
    return list(db.scalars(select(Paper).where(Paper.owner_key == key, Paper.kind == "daily", Paper.day == _today())
                           .order_by(Paper.id)).all())


@router.post("/daily/start")
def start_daily(body: StartDaily, db: Session = Depends(get_db)):
    """Today's 100 questions. The same test is resumed until it is submitted."""
    key, papers = _key(body.candidate_name), None
    papers = _todays(db, key)
    if papers:
        attempt = papers[-1].attempts[-1] if papers[-1].attempts else None
        if attempt is None:
            return begin(db, papers[-1], body.candidate_name)
        _expire_if_needed(db, attempt)
        if attempt.status == "in_progress":
            return _attempt_state(attempt)
        if not body.another:
            raise HTTPException(409, "Today's test is already finished. A new one will be ready tomorrow.")
    mastery = _mastery(_attempts(db, key))
    counts = plan_counts({u: (m["total"], m["mastery"]) for u, m in mastery.items()})
    extra = f" (set {len(papers) + 1})" if papers else ""
    paper = _make_paper(db, key, "daily", f"Daily Test - {_nice(_today())}{extra}", DAILY_MINUTES, counts, _today())
    return begin(db, paper, body.candidate_name)


def _priority(units: dict[str, dict]) -> list[dict]:
    """Tested chapters worth revising: most marks to gain in a real paper first."""
    todo = [u for u in units.values() if u["status"] in ("focus", "improve")]
    return sorted(todo, key=lambda u: -(100 - u["mastery"]) * BLUEPRINT[u["unit"]])


@router.post("/practice/start")
def start_practice(body: StartPractice, db: Session = Depends(get_db)):
    """50 questions from one chapter, from all chapters, or from the candidate's weakest chapters."""
    key = _key(body.candidate_name)
    if body.whole_syllabus:
        units = list(BLUEPRINT)
    elif body.unit:
        if body.unit not in BLUEPRINT:
            raise HTTPException(404, "This chapter is not in the syllabus")
        units = [body.unit]
    else:
        units = [u["unit"] for u in _priority(_mastery(_attempts(db, key)))][:4]
        if not units:
            raise HTTPException(409, "Finish a daily test first, so that your weak chapters are known")
    if body.whole_syllabus:  # half of a full paper, chapter by chapter
        counts = {u: n // 2 for u, n in BLUEPRINT.items()}
        odd = sorted((u for u, n in BLUEPRINT.items() if n % 2), key=lambda u: -BLUEPRINT[u])
        for u in odd[: PRACTICE_QUESTIONS - sum(counts.values())]:
            counts[u] += 1
    else:
        counts = {u: PRACTICE_QUESTIONS // len(units) + (i < PRACTICE_QUESTIONS % len(units)) for i, u in enumerate(units)}
    title = f"Practice - {'whole syllabus' if body.whole_syllabus else body.unit or 'weak chapters'}"
    return begin(db, _make_paper(db, key, "practice", title, PRACTICE_MINUTES, counts, _today()), body.candidate_name)


def _weak_topics(unit: dict) -> str:
    rows = sorted(unit["topics"].items(), key=lambda t: (t[1][1] / t[1][0], -t[1][0]))
    names = [name for name, (n, ok) in rows if ok < n][:2]
    covers = ZOOLOGY[unit["unit"]][0]
    return " and ".join(names) if len(ZOOLOGY[unit["unit"]][2]) > 1 and names else covers


def _plan(units: dict[str, dict], tested: bool, retry: int, done_today: bool) -> list[dict]:
    """Seven days, each with one or two chapters. The most marks to gain come first."""
    todo = _priority(units)
    if tested:
        order = todo + sorted((u for u in units.values() if u["status"] == "not_tested"), key=lambda u: -BLUEPRINT[u["unit"]]) \
            + sorted((u for u in units.values() if u["status"] == "strong"), key=lambda u: u["mastery"])
    else:
        order = sorted(units.values(), key=lambda u: -BLUEPRINT[u["unit"]])
    big = [u for u in order if BLUEPRINT[u["unit"]] > 2]
    small = [u for u in order if BLUEPRINT[u["unit"]] <= 2]
    start, days = datetime.now().date(), []
    for i in range(7):
        chapters = big[i:i + 1] + (small[i:i + 1] if len(big) > i else small[i:i + 2])
        if not chapters:
            break
        tasks = [f"Revise {u['unit']}: {_weak_topics(u)} ({45 if BLUEPRINT[u['unit']] > 2 else 20} min)" for u in chapters]
        tasks.append(f"Do {PRACTICE_QUESTIONS} practice questions on {chapters[0]['unit']} ({PRACTICE_MINUTES} min)")
        if i == 0 and retry and not done_today:
            tasks.append(f"Read the explanations of the {retry} fact{'s' if retry != 1 else ''} you still get wrong (20 min)")
        tasks.append("Read the explanation of every mistake in today's test" if i == 0 and done_today
                     else "Take the daily test and read the explanation of every mistake")
        d = start + timedelta(days=i)
        days.append({"day": "Today" if i == 0 else f"{d:%a} {d.day} {d:%b}", "focus": " + ".join(u["unit"] for u in chapters),
                     "units": [u["unit"] for u in chapters], "tasks": tasks})
    return days


@router.get("/daily")
def dashboard(name: str = Query(min_length=1, max_length=80), db: Session = Depends(get_db)):
    key = _key(name)
    attempts = _attempts(db, key)
    units = _mastery(attempts)
    seen, retry, _, _ = _question_history(db, key)
    papers = _todays(db, key)
    latest = papers[-1].attempts[-1] if papers and papers[-1].attempts else None
    daily = [a for a in attempts if a.paper.kind == "daily"]

    done_days, streak, day = {a.paper.day for a in daily}, 0, datetime.now().date()
    if day.isoformat() not in done_days:
        day -= timedelta(days=1)
    while day.isoformat() in done_days:
        streak, day = streak + 1, day - timedelta(days=1)

    return {
        "exam": EXAM, "date": _today(), "questions": sum(BLUEPRINT.values()), "duration_minutes": DAILY_MINUTES,
        "max_marks": max_score_for(sum(BLUEPRINT.values())),
        "today": {"status": latest.status if latest else "new", "attempt_id": latest.id if latest else None, "sets": len(papers)},
        "streak": streak,
        "bank": {"facts": len(load()), "seen": len(seen), "to_retry": len(retry)},
        "tests": [
            {"id": a.id, "title": a.paper.title, "submitted_at": iso(a.submitted_at), "score": score_for(a.correct, a.wrong),
             "max_score": max_score_for(a.total_questions), "accuracy": a.accuracy,
             "percentage": percentage_for(a.correct, a.wrong, a.total_questions)} for a in daily],
        "units": [{**{k: v for k, v in u.items() if k != "topics"}, "covers": ZOOLOGY[u["unit"]][0], "in_paper": BLUEPRINT[u["unit"]],
                   "revise": _weak_topics(u) if u["total"] else ZOOLOGY[u["unit"]][0]} for u in units.values()],
        "weak": [u["unit"] for u in _priority(units)][:4],
        "plan": _plan(units, bool(attempts), len(retry), bool(latest and latest.status == "submitted")),
    }
