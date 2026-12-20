from types import SimpleNamespace

from app import ai_analysis
from app.scoring import evaluate


def _result():
    qs = [SimpleNamespace(id=i, number=i, text=f"Q{i}", options=["a", "b", "c", "d"], correct_option="A",
                          subject="Physics" if i < 3 else "History", topic="Mechanics" if i < 3 else "Modern")
          for i in range(1, 6)]
    return evaluate(qs, {"1": "A", "2": "A", "3": "B", "4": "C"})


def test_ollama_output_is_merged(monkeypatch):
    fake = {
        "summary": "AI summary", "overall_assessment": "Good",
        "improvement_topics": [{"topic": "Modern History", "priority": "High"}],
        "study_plan": [{"day": "Day 1", "focus": "History", "tasks": ["Read"]}],
        "practice_questions": [{"question": "Who?", "options": ["x", "y", "z", "w"], "answer": "A"}],
        "exam_strategy": ["Tip"],
    }
    monkeypatch.setattr(ai_analysis, "_ollama_json", lambda prompt: fake)
    analysis, source = ai_analysis.analyse("Test", _result())
    assert source.startswith("ollama:")
    assert analysis["summary"] == "AI summary"
    assert analysis["practice_questions"][0]["source"] == "AI generated"
    # numbers always come from the exact computation, not the model
    assert [s["subject"] for s in analysis["strong_subjects"]] == ["Physics"]
    assert [s["subject"] for s in analysis["weak_subjects"]] == ["History"]


def test_bad_ollama_output_falls_back(monkeypatch):
    monkeypatch.setattr(ai_analysis, "_ollama_json", lambda prompt: {"study_plan": "nonsense"})
    analysis, _ = ai_analysis.analyse("Test", _result())
    assert len(analysis["study_plan"]) == 7
