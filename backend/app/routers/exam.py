"""Candidate side: list tests, start/resume attempts, autosave, submit, results, history."""
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ..ai_analysis import analyse
from ..config import EXAMS, SUBMIT_GRACE_SECONDS
from ..database import get_db
from ..explanations import ask_ai, known
from ..models import Attempt, Paper, utcnow
from ..schemas import AnswersIn, StartAttempt, SubmitIn, iso, ms
from ..scoring import evaluate, max_score_for, percentage_for, score_for
from ..syllabus import coverage, has_syllabus, with_syllabus_tags

router = APIRouter(prefix="/api", tags=["exam"])

LETTERS = "ABCDE"


def _key(name: str) -> str:
    return " ".join(name.lower().split())


def _get_attempt(db: Session, attempt_id: str) -> Attempt:
    attempt = db.get(Attempt, attempt_id)
    if not attempt:
        raise HTTPException(404, "Attempt not found")
    return attempt


def _clean_answers(attempt: Attempt, body: AnswersIn) -> tuple[dict, list]:
    """Keep only answers for this paper's questions with a valid option letter."""
    valid = {str(q.id): len(q.options) for q in attempt.paper.questions}
    answers = {}
    for qid, letter in body.answers.items():
        if qid in valid and letter and letter in LETTERS[: valid[qid]]:
            answers[qid] = letter
    marked = sorted({m for m in body.marked if str(m) in valid})
    return answers, marked


def _clean_times(attempt: Attempt, times: dict[str, float]) -> dict:
    """Seconds per question of this paper; what was saved earlier is kept if nothing new is sent."""
    limit = attempt.paper.duration_minutes * 60
    valid = {str(q.id) for q in attempt.paper.questions}
    new = {k: round(min(max(v, 0), limit), 1) for k, v in times.items() if k in valid}
    return {**(attempt.question_times or {}), **new}


def _past_grace(attempt: Attempt) -> bool:
    return utcnow() > attempt.deadline + timedelta(seconds=SUBMIT_GRACE_SECONDS)


def _finalise(db: Session, attempt: Attempt, answers: dict | None, marked: list | None, auto: bool) -> bool:
    """Atomically move an attempt to 'submitted'. Returns False if it already was (duplicate)."""
    now = utcnow()
    claimed = db.execute(
        update(Attempt)
        .where(Attempt.id == attempt.id, Attempt.status == "in_progress")
        .values(status="submitted", submitted_at=now)
    ).rowcount
    if not claimed:
        db.rollback()
        db.refresh(attempt)
        return False

    db.refresh(attempt)
    if answers is not None:
        attempt.answers = answers
        attempt.marked = marked or []
    result = evaluate(attempt.paper.questions, attempt.answers or {})
    attempt.auto_submitted = auto or now >= attempt.deadline
    attempt.total_questions = result["total_questions"]
    attempt.correct, attempt.wrong = result["correct"], result["wrong"]
    attempt.unanswered, attempt.score = result["unanswered"], result["score"]
    attempt.accuracy = result["accuracy"]
    end = min(now, attempt.deadline)
    attempt.time_taken_seconds = max(0, int((end - attempt.started_at).total_seconds()))
    attempt.breakdown = {"subjects": result["subjects"], "topics": result["topics"]}
    db.commit()
    return True


def _evaluate(attempt: Attempt) -> dict:
    """Result with each question matched to the syllabus of the exam, when it has one."""
    result = evaluate(with_syllabus_tags(attempt.paper), attempt.answers or {})
    for row in result["review"]:
        if not row["explanation"]:
            row["explanation"] = known(row["text"], row["options"], row["correct_option"])
    result["syllabus"] = coverage(attempt.paper.exam, result)
    return result


def _expire_if_needed(db: Session, attempt: Attempt) -> None:
    if attempt.status == "in_progress" and _past_grace(attempt):
        _finalise(db, attempt, None, None, auto=True)


def _attempt_state(attempt: Attempt) -> dict:
    paper = attempt.paper
    return {
        "id": attempt.id, "candidate_name": attempt.candidate_name, "status": attempt.status,
        "paper": {"id": paper.id, "title": paper.title, "duration_minutes": paper.duration_minutes},
        "started_at": iso(attempt.started_at), "deadline": iso(attempt.deadline),
        "deadline_ts": ms(attempt.deadline), "server_time_ts": ms(utcnow()),
        "answers": attempt.answers or {}, "marked": attempt.marked or [],
        "times": attempt.question_times or {},
        # correct answers are never sent to the exam screen
        "questions": [
            {"id": q.id, "number": i, "text": q.text, "options": q.options, "subject": q.subject}
            for i, q in enumerate(paper.questions, start=1)
        ],
    }


# ------------------------------------------------------------------- endpoints

@router.get("/exams")
def list_exams():
    return EXAMS


@router.get("/tests")
def published_tests(db: Session = Depends(get_db)):
    papers = db.scalars(
        select(Paper).where(Paper.status == "published", Paper.kind == "paper").order_by(Paper.created_at.desc())
    ).all()
    return [
        {"id": p.id, "title": p.title, "exam": p.exam, "duration_minutes": p.duration_minutes,
         "question_count": len(p.questions), "max_marks": max_score_for(len(p.questions))}
        for p in papers
    ]


@router.post("/attempts")
def start_attempt(body: StartAttempt, db: Session = Depends(get_db)):
    paper = db.get(Paper, body.paper_id)
    if not paper or paper.status != "published" or paper.kind != "paper":
        raise HTTPException(404, "This test is not available")
    return begin(db, paper, body.candidate_name)


def begin(db: Session, paper: Paper, candidate_name: str) -> dict:
    # The timer starts now: the server clock is the source of truth.
    now = utcnow()
    attempt = Attempt(
        paper_id=paper.id, candidate_name=candidate_name, candidate_key=_key(candidate_name),
        started_at=now, deadline=now + timedelta(minutes=paper.duration_minutes),
        answers={}, marked=[], total_questions=len(paper.questions),
    )
    db.add(attempt)
    db.commit()
    return _attempt_state(attempt)


@router.get("/attempts/{attempt_id}")
def get_attempt(attempt_id: str, db: Session = Depends(get_db)):
    attempt = _get_attempt(db, attempt_id)
    _expire_if_needed(db, attempt)
    return _attempt_state(attempt)


@router.put("/attempts/{attempt_id}/answers")
def autosave(attempt_id: str, body: AnswersIn, db: Session = Depends(get_db)):
    attempt = _get_attempt(db, attempt_id)
    _expire_if_needed(db, attempt)
    if attempt.status != "in_progress":
        raise HTTPException(409, "This test has already been submitted; answers can no longer be changed")
    attempt.answers, attempt.marked = _clean_answers(attempt, body)
    attempt.question_times = _clean_times(attempt, body.times)
    attempt.last_saved_at = utcnow()
    db.commit()
    return {"saved_at": iso(attempt.last_saved_at), "answered": len(attempt.answers)}


@router.post("/attempts/{attempt_id}/submit")
def submit(attempt_id: str, body: SubmitIn, db: Session = Depends(get_db)):
    attempt = _get_attempt(db, attempt_id)
    if attempt.status == "submitted":
        return {"status": "submitted", "duplicate": True}
    if _past_grace(attempt):
        # too late: ignore the posted answers, keep the last autosave
        created = _finalise(db, attempt, None, None, auto=True)
    else:
        answers, marked = _clean_answers(attempt, body)
        attempt.question_times = _clean_times(attempt, body.times)
        db.flush()
        created = _finalise(db, attempt, answers, marked, auto=body.auto)
    return {"status": "submitted", "duplicate": not created}


def _previous(db: Session, attempt: Attempt) -> dict | None:
    """The candidate's last test of the same kind before this one, to show the change."""
    before = db.scalars(
        select(Attempt).join(Paper).where(
            Attempt.candidate_key == attempt.candidate_key, Attempt.status == "submitted", Attempt.id != attempt.id,
            Attempt.submitted_at < attempt.submitted_at, Paper.exam == attempt.paper.exam,
            Paper.kind == attempt.paper.kind)
        .order_by(Attempt.submitted_at.desc()).limit(1)
    ).first()
    if not before:
        return None
    return {"id": before.id, "title": before.paper.title, "submitted_at": iso(before.submitted_at),
            "percentage": percentage_for(before.correct, before.wrong, before.total_questions),
            "accuracy": before.accuracy}


@router.get("/attempts/{attempt_id}/result")
def result(attempt_id: str, db: Session = Depends(get_db)):
    attempt = _get_attempt(db, attempt_id)
    _expire_if_needed(db, attempt)
    if attempt.status != "submitted":
        raise HTTPException(409, "The test has not been submitted yet")
    evaluation = _evaluate(attempt)
    marked, times = set(attempt.marked or []), attempt.question_times or {}
    for row in evaluation["review"]:
        row["marked"] = row["question_id"] in marked
        row["seconds"] = times.get(str(row["question_id"]))
    for i, row in enumerate(evaluation["review"], start=1):
        row["number"] = i
    return {
        "id": attempt.id, "candidate_name": attempt.candidate_name,
        "paper": {"id": attempt.paper.id, "title": attempt.paper.title,
                  "duration_minutes": attempt.paper.duration_minutes, "kind": attempt.paper.kind},
        "previous": _previous(db, attempt),
        "started_at": iso(attempt.started_at), "submitted_at": iso(attempt.submitted_at),
        "auto_submitted": attempt.auto_submitted,
        "total_questions": attempt.total_questions, "correct": attempt.correct, "wrong": attempt.wrong,
        "unanswered": attempt.unanswered, "score": score_for(attempt.correct, attempt.wrong),
        "max_score": max_score_for(attempt.total_questions),
        "accuracy": attempt.accuracy,
        "percentage": percentage_for(attempt.correct, attempt.wrong, attempt.total_questions),
        "time_taken_seconds": attempt.time_taken_seconds,
        "subjects": evaluation["subjects"], "topics": evaluation["topics"], "review": evaluation["review"],
        "syllabus": evaluation["syllabus"],
        "analysis": attempt.analysis, "analysis_source": attempt.analysis_source,
        "analysis_created_at": iso(attempt.analysis_created_at),
    }


@router.post("/attempts/{attempt_id}/analysis")
async def generate_analysis(
    attempt_id: str, use_ai: bool = True, regenerate: bool = False, db: Session = Depends(get_db)
):
    attempt = _get_attempt(db, attempt_id)
    if attempt.status != "submitted":
        raise HTTPException(409, "Submit the test before requesting analysis")
    if attempt.analysis and not regenerate:
        return {"analysis": attempt.analysis, "source": attempt.analysis_source,
                "created_at": iso(attempt.analysis_created_at)}
    evaluation = _evaluate(attempt)
    analysis, source = await run_in_threadpool(analyse, attempt.candidate_name, evaluation, use_ai)
    attempt.analysis, attempt.analysis_source, attempt.analysis_created_at = analysis, source, utcnow()
    db.commit()
    return {"analysis": analysis, "source": source, "created_at": iso(attempt.analysis_created_at)}


@router.post("/attempts/{attempt_id}/questions/{question_id}/explain")
async def explain(attempt_id: str, question_id: int, db: Session = Depends(get_db)):
    """Let the local model explain one answer. The text is kept, so it is written only once."""
    attempt = _get_attempt(db, attempt_id)
    if attempt.status != "submitted":
        raise HTTPException(409, "Explanations are shown after the test is submitted")
    q = next((q for q in attempt.paper.questions if q.id == question_id), None)
    if q is None:
        raise HTTPException(404, "Question not found in this test")
    if not q.correct_option:
        raise HTTPException(409, "This question has no correct answer set")
    text = q.explanation or known(q.text, q.options, q.correct_option)
    if text:
        return {"explanation": text, "explained_by": q.explained_by}
    text = await run_in_threadpool(ask_ai, q.text, q.options, q.correct_option)
    if not text:
        raise HTTPException(503, "The AI on this computer did not answer. Check that Ollama is running, then try again.")
    q.explanation, q.explained_by = text, "ai"
    db.commit()
    return {"explanation": text, "explained_by": "ai"}


@router.get("/history")
def history(name: str = Query(min_length=1, max_length=80), db: Session = Depends(get_db)):
    attempts = db.scalars(
        select(Attempt)
        .where(Attempt.candidate_key == _key(name), Attempt.status == "submitted")
        .order_by(Attempt.submitted_at)
    ).all()
    return [
        {
            "id": a.id, "candidate_name": a.candidate_name, "paper_id": a.paper_id, "paper_title": a.paper.title, "kind": a.paper.kind,
            "submitted_at": iso(a.submitted_at), "total_questions": a.total_questions,
            "correct": a.correct, "wrong": a.wrong, "unanswered": a.unanswered, "score": score_for(a.correct, a.wrong),
            "max_score": max_score_for(a.total_questions),
            "accuracy": a.accuracy,
            "percentage": percentage_for(a.correct, a.wrong, a.total_questions),
            "time_taken_seconds": a.time_taken_seconds, "auto_submitted": a.auto_submitted,
            "subjects": (_evaluate(a) if has_syllabus(a.paper.exam) else a.breakdown or {}).get("subjects", []),
            "analysis_summary": (a.analysis or {}).get("summary"),
            "improvement_topics": (a.analysis or {}).get("improvement_topics", [])[:5],
            "analysis_source": a.analysis_source,
        }
        for a in attempts
    ]
