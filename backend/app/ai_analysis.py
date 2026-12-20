"""Performance analysis.

The numbers (strong/weak subjects, most-missed topics) are always computed
deterministically so they are accurate. A local Ollama model then writes the
narrative parts: summary, study plan and new practice questions. If Ollama is
not running, a rule-based plan is produced instead, so the feature never fails.
"""
from __future__ import annotations

import json
import logging

import httpx

from .config import OLLAMA_MODEL, OLLAMA_TIMEOUT, OLLAMA_URL

log = logging.getLogger(__name__)

STRONG_THRESHOLD = 70.0
WEAK_THRESHOLD = 50.0


# ------------------------------------------------------------------ Ollama I/O

def ollama_status() -> dict:
    try:
        r = httpx.get(f"{OLLAMA_URL}/api/tags", timeout=2.5)
        r.raise_for_status()
        names = [m.get("name", "") for m in r.json().get("models", [])]
        installed = any(n == OLLAMA_MODEL or n.split(":")[0] == OLLAMA_MODEL for n in names)
        return {"available": True, "model": OLLAMA_MODEL, "model_installed": installed, "models": names}
    except Exception:  # noqa: BLE001
        return {"available": False, "model": OLLAMA_MODEL, "model_installed": False, "models": []}


def _ollama_json(prompt: str) -> dict | None:
    try:
        r = httpx.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "format": "json",
                "stream": False,
                "options": {"temperature": 0.3, "num_ctx": 4096},
            },
            timeout=OLLAMA_TIMEOUT,
        )
        r.raise_for_status()
        return json.loads(r.json().get("response", ""))
    except Exception as exc:  # noqa: BLE001
        log.warning("Ollama analysis unavailable: %s", exc)
        return None


# ------------------------------------------------------- deterministic insight

def _subject_insights(result: dict) -> tuple[list, list, list]:
    subjects = result["subjects"]
    strong = [
        {"subject": s["subject"], "mastery": s["mastery"], "accuracy": s["accuracy"],
         "comment": f"{s['correct']}/{s['total']} correct"}
        for s in subjects if s["mastery"] >= STRONG_THRESHOLD
    ]
    weak = [
        {"subject": s["subject"], "mastery": s["mastery"], "accuracy": s["accuracy"],
         "comment": f"{s['correct']}/{s['total']} correct, {s['wrong']} wrong, {s['unanswered']} skipped"}
        for s in subjects if s["mastery"] < WEAK_THRESHOLD
    ]
    strong.sort(key=lambda x: -x["mastery"])
    weak.sort(key=lambda x: x["mastery"])

    mistakes = [
        {"subject": t["subject"], "topic": t["topic"], "mistakes": t["wrong"], "skipped": t["unanswered"],
         "total": t["total"], "mastery": t["mastery"]}
        for t in result["topics"] if t["wrong"] or t["unanswered"]
    ]
    mistakes.sort(key=lambda x: (-x["mistakes"], -x["skipped"], x["mastery"]))
    return strong, weak, mistakes[:8]


def _rule_based(result: dict, strong, weak, mistakes) -> dict:
    total = result["total_questions"] or 1
    attempted = result["correct"] + result["wrong"]
    pct = result["score"] / total * 100

    if pct >= 75:
        level = "Excellent performance - you are well prepared."
    elif pct >= 55:
        level = "Good performance with clear room for improvement."
    elif pct >= 35:
        level = "Average performance - focused revision is needed."
    else:
        level = "Below the expected level - build fundamentals before the next mock."

    strategy = []
    if attempted and result["wrong"] / attempted > 0.35:
        lost = result["wrong"] * 0.5
        strategy.append(
            f"Negative marking cost you {lost:g} marks. Attempt a question only when you can "
            "eliminate at least two options."
        )
    if result["unanswered"] / total > 0.25:
        strategy.append(
            f"You left {result['unanswered']} questions unanswered. Practise timed sections to "
            "improve speed, and make educated guesses when you can eliminate options."
        )
    strategy.append("Do a first pass on easy questions, mark doubtful ones for review, then revisit them.")

    focus = [m["topic"] + f" ({m['subject']})" for m in mistakes] or \
        [w["subject"] for w in weak] or ["Mixed revision of all subjects"]
    improvement = [
        {"topic": m["topic"], "subject": m["subject"],
         "reason": f"{m['mistakes']} wrong and {m['skipped']} skipped out of {m['total']}",
         "priority": "High" if i < 3 else "Medium"}
        for i, m in enumerate(mistakes)
    ]

    plan = []
    for day in range(7):
        if day == 6:
            plan.append({"day": "Day 7", "focus": "Full-length timed mock test",
                         "tasks": ["Attempt a complete mock under exam conditions",
                                   "Analyse every mistake and update your notes"]})
            continue
        topic = focus[day % len(focus)]
        plan.append({"day": f"Day {day + 1}", "focus": topic, "tasks": [
            f"Revise core concepts and formulae of {topic} (45 min)",
            f"Solve 25 practice MCQs on {topic} (40 min)",
            "Review mistakes and write short notes (20 min)",
            "Read the newspaper / current affairs digest (20 min)",
        ]})

    practice = [
        {"topic": r["topic"], "question": r["text"], "options": r["options"],
         "answer": r["correct_option"], "explanation": "Re-attempt this question you missed in the test.",
         "source": "from your test"}
        for r in result["review"] if r["outcome"] != "correct" and r["correct_option"]
    ][:10]

    return {
        "summary": (f"You scored {result['score']:g} out of {result['total_questions']} with "
                    f"{result['correct']} correct, {result['wrong']} wrong and {result['unanswered']} "
                    f"unanswered (accuracy {result['accuracy']:g}%). {level}"),
        "overall_assessment": level,
        "improvement_topics": improvement,
        "study_plan": plan,
        "practice_questions": practice,
        "exam_strategy": strategy,
    }


# ------------------------------------------------------------------ main entry

def _build_prompt(candidate: str, result: dict, strong, weak, mistakes) -> str:
    missed = [
        {"q": r["text"][:220], "topic": r["topic"], "subject": r["subject"],
         "chosen": r["selected"], "correct": r["correct_option"]}
        for r in result["review"] if r["outcome"] == "wrong"
    ][:12]
    data = {
        "candidate": candidate,
        "total_questions": result["total_questions"], "correct": result["correct"],
        "wrong": result["wrong"], "unanswered": result["unanswered"], "score": result["score"],
        "marking": "+1 correct, -0.5 wrong, 0 unanswered",
        "subjects": [{k: s[k] for k in ("subject", "total", "correct", "wrong", "unanswered", "mastery")}
                     for s in result["subjects"]],
        "strong_subjects": [s["subject"] for s in strong],
        "weak_subjects": [s["subject"] for s in weak],
        "topics_with_most_mistakes": mistakes,
        "sample_wrong_answers": missed,
    }
    return (
        "You are an expert mentor for Indian SSB / NDA / CDS / AFCAT written examinations.\n"
        "Analyse this candidate's mock test result and respond ONLY with a JSON object with keys:\n"
        '  "summary": 3-4 sentence personalised analysis,\n'
        '  "overall_assessment": one sentence,\n'
        '  "improvement_topics": [{"topic","subject","reason","priority":"High|Medium|Low"}],\n'
        '  "study_plan": exactly 7 items [{"day":"Day 1","focus","tasks":[3-4 short strings]}],\n'
        '  "practice_questions": 5 NEW multiple-choice questions on the weakest topics '
        '[{"topic","question","options":[4 strings],"answer":"A|B|C|D","explanation"}],\n'
        '  "exam_strategy": [2-4 short tips, consider negative marking].\n'
        "Be specific, factual and encouraging. Data:\n" + json.dumps(data, ensure_ascii=False)
    )


def _valid_list(value, keys: tuple[str, ...]) -> list | None:
    if not isinstance(value, list) or not value:
        return None
    cleaned = [v for v in value if isinstance(v, dict) and all(k in v for k in keys)]
    return cleaned or None


def analyse(candidate: str, result: dict, use_ai: bool = True) -> tuple[dict, str]:
    strong, weak, mistakes = _subject_insights(result)
    base = _rule_based(result, strong, weak, mistakes)
    source = "rule-based"

    if use_ai:
        ai = _ollama_json(_build_prompt(candidate, result, strong, weak, mistakes))
        if isinstance(ai, dict):
            source = f"ollama:{OLLAMA_MODEL}"
            if isinstance(ai.get("summary"), str) and ai["summary"].strip():
                base["summary"] = ai["summary"].strip()
            if isinstance(ai.get("overall_assessment"), str) and ai["overall_assessment"].strip():
                base["overall_assessment"] = ai["overall_assessment"].strip()
            if (v := _valid_list(ai.get("improvement_topics"), ("topic",))):
                base["improvement_topics"] = v
            if (v := _valid_list(ai.get("study_plan"), ("day", "focus"))):
                for item in v:
                    item["tasks"] = [str(t) for t in item.get("tasks", []) if t][:6]
                base["study_plan"] = v
            if (v := _valid_list(ai.get("practice_questions"), ("question", "options"))):
                generated = [dict(q, source="AI generated") for q in v
                             if isinstance(q["options"], list) and len(q["options"]) >= 2]
                base["practice_questions"] = generated + base["practice_questions"][:5]
            if isinstance(ai.get("exam_strategy"), list) and ai["exam_strategy"]:
                base["exam_strategy"] = [str(t) for t in ai["exam_strategy"]][:6]

    base.update({"strong_subjects": strong, "weak_subjects": weak, "top_mistake_topics": mistakes})
    return base, source
