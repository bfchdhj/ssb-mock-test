from types import SimpleNamespace

import pytest

from app import ai_analysis
from app.scoring import evaluate
from app.syllabus import coverage, tag, with_syllabus_tags

EXAM = "SSB-Lab Assistant Zoology"


@pytest.mark.parametrize("question,options,unit", [
    ("Locomotion in Asterias takes place by", ["Tube feet", "Cilia"], "Echinodermata"),
    ("The functional unit of the kidney is the", ["Nephron", "Neuron"], "Physiology"),
    ("The dihybrid ratio in the F2 generation is", ["9:3:3:1", "3:1"], "Genetics"),
    ("Which antibody can cross the placenta?", ["IgG", "IgM"], "Immunology"),
    ("The male honey bee is called the", ["Drone", "Worker"], "Economic Zoology"),
    ("The master gland of the body is the", ["Pituitary", "Thyroid"], "Endocrinology"),
])
def test_questions_are_matched_to_syllabus_units(question, options, unit):
    assert tag(EXAM, question, options, "Zoology paper")[0] == unit


def test_title_names_the_unit_and_other_exams_keep_general_subjects():
    assert tag(EXAM, "Which organelle modifies proteins?", [], "Paramecium_Zoology_Practice_Test")[0] == "Protozoa"
    assert tag("SSB-TGT", "The SI unit of force is", ["Joule", "Newton"])[0] == "Physics"
    assert tag(EXAM, "Choose the synonym of BRAVE", [], "Practice")[0] == "English"


def _paper(title="Zoology paper"):
    texts = ["Paramecium moves by"] * 4 + ["The heart has how many chambers?"] * 4 + ["Mendel worked on"] * 4
    qs = [SimpleNamespace(id=i, number=i, text=t, options=["a", "b", "c", "d"], correct_option="A",
                          subject="Biology", topic="Old tag") for i, t in enumerate(texts, 1)]
    return SimpleNamespace(exam=EXAM, title=title, questions=qs)


def _result(paper, answers):
    result = evaluate(with_syllabus_tags(paper), answers)
    result["syllabus"] = coverage(paper.exam, result)
    return result


def test_analysis_follows_the_syllabus():
    paper = _paper()
    # Protozoa 1/4, Physiology 2/4, Genetics 4/4
    answers = {str(i): "A" for i in (1, 5, 6, 9, 10, 11, 12)} | {"2": "B", "3": "B", "4": "B", "7": "B"}
    result = _result(paper, answers)
    status = {u["unit"]: u["status"] for u in result["syllabus"]["units"]}
    assert (status["Protozoa"], status["Physiology"], status["Genetics"]) == ("focus", "improve", "strong")
    assert status["Mollusca"] == "not_tested" and len(status) == 19
    assert paper.questions[0].subject == "Biology"  # the stored paper is not changed

    analysis, _ = ai_analysis.analyse("Test", result, use_ai=False)
    assert "focus first on Protozoa" in analysis["summary"]
    assert [t["topic"] for t in analysis["improvement_topics"]] == ["Protozoa", "Physiology"]
    assert analysis["study_plan"][0]["focus"] == "Protozoa" and len(analysis["study_plan"]) == 7
    prompt = ai_analysis._build_prompt("Test", result, [], [], [], "x")
    assert "1. Protozoa" in prompt and "syllabus" in prompt


def test_general_paper_has_no_syllabus_check():
    paper = _paper()
    for q in paper.questions:
        q.text = "Choose the synonym of BRAVE"
    paper.title = "General practice"
    assert _result(paper, {})["syllabus"] is None
