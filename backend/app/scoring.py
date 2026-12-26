"""Exam scoring: +1.5 correct, -0.5 wrong, 0 unanswered."""
from collections import defaultdict

from .config import MARK_CORRECT, MARK_WRONG


def score_for(correct: int, wrong: int) -> float:
    return round(correct * MARK_CORRECT + wrong * MARK_WRONG, 2)


def max_score_for(questions: int) -> float:
    return round(questions * MARK_CORRECT, 2)


def percentage_for(correct: int, wrong: int, questions: int) -> float:
    return round(score_for(correct, wrong) / max_score_for(questions) * 100, 1) if questions else 0


def _stat_bucket():
    return {"total": 0, "correct": 0, "wrong": 0, "unanswered": 0, "score": 0.0}


def _finish(bucket: dict) -> dict:
    attempted = bucket["correct"] + bucket["wrong"]
    bucket["score"] = round(bucket["score"], 2)
    bucket["accuracy"] = round(bucket["correct"] / attempted * 100, 1) if attempted else 0.0
    bucket["mastery"] = round(bucket["correct"] / bucket["total"] * 100, 1) if bucket["total"] else 0.0
    return bucket


def evaluate(questions, answers: dict) -> dict:
    """questions: iterable of Question models; answers: {"<question_id>": "A"}."""
    totals = _stat_bucket()
    by_subject: dict[str, dict] = defaultdict(_stat_bucket)
    by_topic: dict[tuple[str, str], dict] = defaultdict(_stat_bucket)
    review = []

    for q in questions:
        selected = answers.get(str(q.id))
        if not selected:
            outcome, marks = "unanswered", 0.0
        elif q.correct_option and selected == q.correct_option:
            outcome, marks = "correct", MARK_CORRECT
        else:
            outcome, marks = "wrong", MARK_WRONG

        for bucket in (totals, by_subject[q.subject], by_topic[(q.subject, q.topic)]):
            bucket["total"] += 1
            bucket[outcome] += 1
            bucket["score"] += marks

        review.append({
            "question_id": q.id, "number": q.number, "text": q.text, "options": q.options,
            "selected": selected, "correct_option": q.correct_option, "outcome": outcome,
            "marks": marks, "subject": q.subject, "topic": q.topic,
            "explanation": getattr(q, "explanation", "") or "", "explained_by": getattr(q, "explained_by", "") or "", "difficulty": getattr(q, "difficulty", "") or "",
        })

    totals = _finish(totals)
    return {
        "total_questions": totals["total"],
        "correct": totals["correct"],
        "wrong": totals["wrong"],
        "unanswered": totals["unanswered"],
        # Final Score = (Correct × 1.5) − (Wrong × 0.5)
        "score": score_for(totals["correct"], totals["wrong"]),
        "max_score": max_score_for(totals["total"]),
        "accuracy": totals["accuracy"],
        "subjects": [{"subject": s, **_finish(b)} for s, b in sorted(by_subject.items())],
        "topics": [{"subject": s, "topic": t, **_finish(b)} for (s, t), b in sorted(by_topic.items())],
        "review": review,
    }
