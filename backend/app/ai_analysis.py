"""Performance analysis.

The numbers (strong/weak subjects, most-missed topics) are always computed
deterministically so they are accurate, and so are the study plan and exam
strategy. A local Ollama model then adds personal advice and a revision tip for
the weakest topics. Without Ollama the rest still works, so the feature never fails.
"""
from __future__ import annotations

import json
import logging
import re
import time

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


# Kept short on purpose: a 3B model on a CPU writes only a few words per second,
# and it is unreliable with numbers. Scores, exam strategy and the study plan
# therefore come from the rules below; the model adds only personal advice.
AI_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "topic_tips": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 3},
    },
    "required": ["summary", "topic_tips"],
}

# Sentences the model must not add: its own figures, or "attempt everything" advice,
# which is wrong with negative marking.
_UNRELIABLE = re.compile(r"\d|\b(?:all|every|each)\b[^.]*\bquestions?\b|\bguess", re.I)


def _safe_sentences(text) -> str:
    if not isinstance(text, str):
        return ""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    return " ".join(x for x in sentences if x and not _UNRELIABLE.search(x))


def _parse_partial_json(text: str) -> dict | None:
    """Parse a JSON object, dropping an unfinished tail if the text was cut off."""
    try:
        value = json.loads(text)
        return value if isinstance(value, dict) else None
    except ValueError:
        pass
    stack: list[str] = []
    in_string = escaped = False
    cuts: list[tuple[int, str]] = []  # (end of a complete value, brackets still to close)
    for i, ch in enumerate(text):
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
                cuts.append((i + 1, "".join(reversed(stack))))
        elif ch == '"':
            in_string = True
        elif ch in "{[":
            stack.append("}" if ch == "{" else "]")
        elif ch in "}]" and stack:
            stack.pop()
            cuts.append((i + 1, "".join(reversed(stack))))
    for end, closing in reversed(cuts):
        try:
            value = json.loads(text[:end] + closing)
        except ValueError:
            continue
        return value if isinstance(value, dict) and value else None
    return None


def _ollama_json(prompt: str) -> dict | None:
    """Ask the local model; after OLLAMA_TIMEOUT seconds keep what it has written so far."""
    deadline = time.monotonic() + OLLAMA_TIMEOUT
    text = ""
    try:
        with httpx.stream(
            "POST",
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "format": AI_SCHEMA,
                "stream": True,
                "keep_alive": "10m",
                "options": {"temperature": 0.3, "num_ctx": 2048, "num_predict": 350},
            },
            timeout=httpx.Timeout(OLLAMA_TIMEOUT, connect=5),
        ) as r:
            r.raise_for_status()
            for line in r.iter_lines():
                if line.strip():
                    chunk = json.loads(line)
                    if chunk.get("error"):
                        raise RuntimeError(chunk["error"])
                    text += chunk.get("response", "")
                    if chunk.get("done"):
                        break
                if time.monotonic() > deadline:
                    log.warning("Ollama reached the time limit; using the part it finished")
                    break
    except Exception as exc:  # noqa: BLE001
        log.warning("Ollama analysis unavailable: %s", exc)
    return _parse_partial_json(text)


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
    pct = result["score"] / (result["max_score"] or 1) * 100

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
        "summary": (f"You scored {result['score']:g} out of {result['max_score']:g} marks with "
                    f"{result['correct']} correct, {result['wrong']} wrong and {result['unanswered']} "
                    f"unanswered (accuracy {result['accuracy']:g}%). {level}"),
        "overall_assessment": level,
        "improvement_topics": improvement,
        "study_plan": plan,
        "practice_questions": practice,
        "exam_strategy": strategy,
    }


# ------------------------------------------------------------------ main entry

def _build_prompt(candidate: str, result: dict, strong, weak, mistakes, level: str) -> str:
    topics = "; ".join(f"{i}. {m['topic']} ({m['subject']})" for i, m in enumerate(mistakes[:3], start=1))
    return (
        "You are a mentor for Indian competitive written examinations with negative marking.\n"
        f"Candidate: {candidate}. Result: {level}\n"
        f"Strong subjects: {', '.join(s['subject'] for s in strong) or 'none yet'}.\n"
        f"Weak subjects: {', '.join(s['subject'] for s in weak[:5]) or 'none'}.\n"
        f"Topics to improve: {topics or 'none'}.\n"
        "Reply as JSON. summary: 2 short, honest and encouraging sentences to the candidate about what to do next. "
        "topic_tips: one short sentence for each topic above, in the same order, naming what exactly to revise in it.\n"
        "Do not write any numbers, marks or scores. Do not tell the candidate to attempt every question."
    )


def analyse(candidate: str, result: dict, use_ai: bool = True) -> tuple[dict, str]:
    strong, weak, mistakes = _subject_insights(result)
    base = _rule_based(result, strong, weak, mistakes)
    source = "rule-based"

    if use_ai:
        ai = _ollama_json(_build_prompt(
            candidate, result, strong, weak, mistakes, base["overall_assessment"]))
        if isinstance(ai, dict):
            if (advice := _safe_sentences(ai.get("summary"))):
                base["summary"] += " " + advice
                source = f"ollama:{OLLAMA_MODEL}"
            tips = ai.get("topic_tips")
            for item, tip in zip(base["improvement_topics"], tips if isinstance(tips, list) else []):
                if (tip := _safe_sentences(tip)):
                    item["reason"] = f"{item['reason']}. {tip}"
                    source = f"ollama:{OLLAMA_MODEL}"

    base.update({"strong_subjects": strong, "weak_subjects": weak, "top_mistake_topics": mistakes})
    return base, source
