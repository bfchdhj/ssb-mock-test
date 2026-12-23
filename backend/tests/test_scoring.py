from types import SimpleNamespace

from app.scoring import evaluate


def q(i, correct, subject="Physics", topic="Mechanics"):
    return SimpleNamespace(id=i, number=i, text=f"Q{i}", options=["a", "b", "c", "d"],
                           correct_option=correct, subject=subject, topic=topic)


def test_marking_scheme():
    questions = [q(1, "A"), q(2, "B"), q(3, "C"), q(4, "D", "History", "Modern"), q(5, "A", "History")]
    answers = {"1": "A", "2": "B", "3": "A", "4": "C"}  # 2 correct, 2 wrong, 1 unanswered
    r = evaluate(questions, answers)
    assert (r["correct"], r["wrong"], r["unanswered"]) == (2, 2, 1)
    assert r["score"] == 2 * 1.5 - 2 * 0.5 == 2.0
    assert r["max_score"] == 7.5
    assert r["accuracy"] == 50.0  # correct / attempted
    hist = next(s for s in r["subjects"] if s["subject"] == "History")
    assert (hist["correct"], hist["wrong"], hist["unanswered"], hist["score"]) == (0, 1, 1, -0.5)


def test_all_wrong_gives_negative_score():
    r = evaluate([q(1, "A"), q(2, "A"), q(3, "A")], {"1": "B", "2": "B", "3": "B"})
    assert r["score"] == -1.5


def test_all_unanswered():
    r = evaluate([q(1, "A"), q(2, "A")], {})
    assert r["score"] == 0 and r["unanswered"] == 2 and r["accuracy"] == 0
