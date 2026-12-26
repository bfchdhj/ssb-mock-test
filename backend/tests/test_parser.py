from app.classifier import classify
from app.pdf_parser import parse_answer_key, parse_questions


def test_parses_paren_options_on_one_line():
    qs, _ = parse_questions("1. Capital of India?\n(a) Delhi (b) Mumbai (c) Chennai (d) Kolkata\n"
                            "2. 2 + 2 = ?\n(a) 3 (b) 4 (c) 5 (d) 6")
    assert len(qs) == 2
    assert qs[0]["text"] == "Capital of India?"
    assert qs[0]["options"] == ["Delhi", "Mumbai", "Chennai", "Kolkata"]
    assert qs[1]["options"][1] == "4"


def test_parses_q_prefix_letter_dot_options_and_inline_answer():
    text = """Q1. Which is a prime number?
A. 4
B. 6
C. 7
D. 9
Answer: C
Q.2 SI unit of force?
A. Joule
B. Newton
Ans: (b)
"""
    qs, _ = parse_questions(text)
    assert [q["number"] for q in qs] == [1, 2]
    assert qs[0]["options"] == ["4", "6", "7", "9"]
    assert qs[0]["correct_option"] == "C"
    assert qs[1]["options"] == ["Joule", "Newton"]
    assert qs[1]["correct_option"] == "B"


def test_numbered_options_and_multiline_question():
    text = "1) The river that flows\nthrough Delhi is\n(1) Ganga (2) Yamuna (3) Sutlej (4) Beas\n"
    qs, _ = parse_questions(text)
    assert qs[0]["text"] == "The river that flows through Delhi is"
    assert qs[0]["options"] == ["Ganga", "Yamuna", "Sutlej", "Beas"]


def test_ignores_out_of_sequence_numbers_inside_question():
    text = "1. In which year did India win the war?\n1971. was a famous year\n(a) 1965 (b) 1971 (c) 1999 (d) 1962\n"
    qs, _ = parse_questions(text)
    assert len(qs) == 1


def test_answer_key_section_in_document():
    text = ("1. A?\n(a) x (b) y\n2. B?\n(a) p (b) q\n" + "filler\n" * 3 +
            "Answer Key\n1-B 2-A\n")
    qs, key = parse_questions(text)
    assert key == {1: "B", 2: "A"}
    assert [q["correct_option"] for q in qs] == ["B", "A"]
    assert len(qs) == 2


def test_parse_answer_key_formats():
    assert parse_answer_key("1-A, 2-c, 3. (b)\n4) D\nQ5: a") == {1: "A", 2: "C", 3: "B", 4: "D", 5: "A"}


def test_classifier():
    assert classify("The SI unit of force is", ["Joule", "Newton"])[0] == "Physics"
    assert classify("Which Article of the Constitution abolishes untouchability?")[0] == "Polity"
    assert classify("Choose the synonym of BRAVE")[0] == "English"
    assert classify("Lorem ipsum")[0] == "General Knowledge"


def test_ocr_noise_in_option_markers():
    qs, _ = parse_questions("5. Choose the synonym of BRAVE.\n(a) Timid (b) Courageous\n(c) Weak (qd) Fearful\n")
    assert qs[0]["options"] == ["Timid", "Courageous", "Weak", "Fearful"]
    qs, _ = parse_questions("1. Pick one\n(a) x (6b) y (c) z (d) w\n")
    assert qs[0]["options"] == ["x", "y", "z", "w"]


def test_instruction_list_before_questions_is_skipped():
    text = ("1. Do not open this booklet.\n2. Use a black pen.\n3. Mark one answer.\n"
            "1. First?\n(A) x (B) y\n2. Second?\n(A) p (B) q\n")
    qs, _ = parse_questions(text)
    assert [(q["number"], q["text"]) for q in qs] == [(1, "First?"), (2, "Second?")]


def test_unreadable_question_number_does_not_stop_parsing():
    text = "1. A?\n(a) x (b) y\n5 C?\n(a) p (b) q\n3. D?\n(a) p (b) q\n4 The next one is\n(a) m (b) n\n"
    qs, _ = parse_questions(text)
    assert [q["number"] for q in qs] == [1, 3, 4]


def test_tesseract_is_found_in_program_files(monkeypatch, tmp_path):
    from app import config
    exe = tmp_path / "Tesseract-OCR" / "tesseract.exe"
    exe.parent.mkdir()
    exe.touch()
    monkeypatch.setattr(config.shutil, "which", lambda _: None)
    monkeypatch.setenv("ProgramFiles", str(tmp_path))
    assert config._find_tesseract() == str(exe)


def test_solutions_printed_with_each_question():
    text = (
        "Bank with Answers & Explanations\nQUESTION 1      +1.50\nThe vacuole does:\nA. Digestion\nB. Osmoregulation   (Correct answer)\n"
        "C. Synthesis\nD. Division\n  EXPLANATION\n  Water enters\u2014it is pumped out.\n\nQUESTION 2      +1.50\n\nMCQs for LAB ASSISTANT     Page 1 of 2\n"
        "Which order is right?\nA. Meiosis, fusion (Correct\n answer)\nB. Fusion, meiosis\nMCQs for LAB ASSISTANT     Page 2 of 2\nEXPLANATION\nMeiosis is first: 25 x 2 = 50.\n"
    )
    questions, key = parse_questions(text)
    assert not key and [q["correct_option"] for q in questions] == ["B", "A"]
    assert questions[0]["text"] == "The vacuole does:" and questions[0]["options"][1] == "Osmoregulation"
    assert questions[0]["options"][3] == "Division" and questions[0]["explanation"] == "Water enters - it is pumped out."
    assert questions[1]["text"] == "Which order is right?" and questions[1]["options"] == ["Meiosis, fusion", "Fusion, meiosis"]
    assert questions[1]["explanation"] == "Meiosis is first: 25 x 2 = 50."
