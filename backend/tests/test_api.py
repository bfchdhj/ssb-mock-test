from datetime import timedelta
from pathlib import Path

from app.database import SessionLocal
from app.models import Attempt
from tests.conftest import ADMIN

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def _published_paper(client, n=10):
    paper = client.post("/api/admin/papers", json={"title": "Unit Test Paper", "duration_minutes": 30},
                        headers=ADMIN).json()
    questions = [{"text": f"The SI unit of force question {i}?", "options": ["A1", "B1", "C1", "D1"],
                  "correct_option": "ABCD"[i % 4], "subject": "Physics", "topic": "Mechanics"} for i in range(n)]
    r = client.put(f"/api/admin/papers/{paper['id']}", headers=ADMIN,
                   json={"title": "Unit Test Paper", "duration_minutes": 30, "questions": questions})
    assert r.status_code == 200, r.text
    assert client.post(f"/api/admin/papers/{paper['id']}/publish", headers=ADMIN).status_code == 200
    return r.json()


def test_admin_requires_token(client):
    assert client.get("/api/admin/papers").status_code == 401
    assert client.get("/api/admin/papers", headers={"X-Admin-Token": "wrong"}).status_code == 401


def test_upload_pdf_and_answer_key(client):
    with open(SAMPLES / "sample_paper.pdf", "rb") as f:
        r = client.post("/api/admin/papers/upload", headers=ADMIN,
                        files={"file": ("sample_paper.pdf", f, "application/pdf")},
                        data={"title": "Sample", "duration_minutes": "20"})
    assert r.status_code == 200, r.text
    paper = r.json()
    assert paper["question_count"] == 18 and paper["missing_answers"] == 18
    assert all(len(q["options"]) == 4 for q in paper["questions"])

    # cannot publish without an answer key
    assert client.post(f"/api/admin/papers/{paper['id']}/publish", headers=ADMIN).status_code == 422
    key = (SAMPLES / "answer_key.txt").read_text()
    r = client.post(f"/api/admin/papers/{paper['id']}/answer-key/text", headers=ADMIN, json={"text": key})
    assert r.json()["applied"] == 18
    assert client.post(f"/api/admin/papers/{paper['id']}/publish", headers=ADMIN).status_code == 200


def test_rejects_non_pdf(client):
    r = client.post("/api/admin/papers/upload", headers=ADMIN,
                    files={"file": ("evil.pdf", b"MZ not a pdf", "application/pdf")})
    assert r.status_code == 400


def test_full_exam_flow(client):
    paper = _published_paper(client)
    qs = paper["questions"]

    assert client.post("/api/attempts", json={"paper_id": paper["id"], "candidate_name": " "}).status_code == 422
    start = client.post("/api/attempts", json={"paper_id": paper["id"], "candidate_name": "Arjun Singh"})
    assert start.status_code == 200
    state = start.json()
    assert "correct_option" not in state["questions"][0]  # answers never leak to the exam screen
    assert state["deadline_ts"] - state["server_time_ts"] > 29 * 60 * 1000

    aid = state["id"]
    answers = {str(qs[0]["id"]): qs[0]["correct_option"], str(qs[1]["id"]): qs[1]["correct_option"],
               str(qs[2]["id"]): "A" if qs[2]["correct_option"] != "A" else "B", "99999": "A"}
    r = client.put(f"/api/attempts/{aid}/answers", json={"answers": answers, "marked": [qs[3]["id"]]})
    assert r.json()["answered"] == 3  # bogus question id dropped

    # resume keeps saved answers
    assert len(client.get(f"/api/attempts/{aid}").json()["answers"]) == 3

    first = client.post(f"/api/attempts/{aid}/submit", json={"answers": answers, "marked": []})
    assert first.json() == {"status": "submitted", "duplicate": False}
    again = client.post(f"/api/attempts/{aid}/submit", json={"answers": {}, "marked": []})
    assert again.json()["duplicate"] is True

    # no modifications after submission
    assert client.put(f"/api/attempts/{aid}/answers", json={"answers": {}}).status_code == 409

    res = client.get(f"/api/attempts/{aid}/result").json()
    assert (res["correct"], res["wrong"], res["unanswered"]) == (2, 1, 7)
    assert res["score"] == 2.5

    ana = client.post(f"/api/attempts/{aid}/analysis").json()
    assert ana["source"] == "rule-based"  # Ollama not reachable in tests
    assert len(ana["analysis"]["study_plan"]) == 7
    assert ana["analysis"]["weak_subjects"][0]["subject"] == "Physics"

    hist = client.get("/api/history", params={"name": "arjun  singh"}).json()
    assert len(hist) == 1 and hist[0]["analysis_summary"]


def test_server_auto_submits_after_deadline(client):
    paper = _published_paper(client, 4)
    aid = client.post("/api/attempts", json={"paper_id": paper["id"], "candidate_name": "Late Larry"}).json()["id"]
    qid = str(paper["questions"][0]["id"])
    client.put(f"/api/attempts/{aid}/answers", json={"answers": {qid: paper["questions"][0]["correct_option"]}})

    with SessionLocal() as db:  # pretend the time ran out long ago
        a = db.get(Attempt, aid)
        a.started_at = a.started_at - timedelta(minutes=31)
        a.deadline = a.started_at + timedelta(minutes=30)  # expired a minute ago
        db.commit()

    # late answers are rejected; last autosave is graded
    assert client.put(f"/api/attempts/{aid}/answers", json={"answers": {}}).status_code == 409
    res = client.get(f"/api/attempts/{aid}/result").json()
    assert res["auto_submitted"] is True and res["correct"] == 1
    assert res["time_taken_seconds"] <= 30 * 60


def test_published_paper_locked(client):
    paper = _published_paper(client, 2)
    r = client.put(f"/api/admin/papers/{paper['id']}", headers=ADMIN,
                   json={"title": "x", "duration_minutes": 5, "questions": []})
    assert r.status_code == 409
    client.post("/api/attempts", json={"paper_id": paper["id"], "candidate_name": "Someone"})
    assert client.delete(f"/api/admin/papers/{paper['id']}", headers=ADMIN).status_code == 409


def _docx(rows):
    import io
    import zipfile
    w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    cell = "<w:tc><w:p><w:r><w:t>{}</w:t></w:r></w:p></w:tc>"
    table = "".join("<w:tr>" + "".join(cell.format(c) for c in row) + "</w:tr>" for row in rows)
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("word/document.xml",
                   f"<w:document {w}><w:body><w:p><w:r><w:t>Answer Key</w:t></w:r></w:p>"
                   f"<w:tbl>{table}</w:tbl></w:body></w:document>")
    return out.getvalue()


def _upload_with_key(client, name, data, text=""):
    with open(SAMPLES / "sample_paper.pdf", "rb") as f:
        return client.post("/api/admin/papers/upload", headers=ADMIN, data={"answer_key_text": text},
                           files={"file": ("p.pdf", f, "application/pdf"), "answer_key_file": (name, data)})


def test_attach_word_answer_key_with_paper(client):
    data = _docx([["No.", "Answer", "No.", "Answer"], ["1", "A", "3", "B"], ["2", "A", "4", "D"]])
    p = _upload_with_key(client, "key.docx", data, text="4-B").json()
    assert [q["correct_option"] for q in p["questions"][:5]] == ["A", "A", "B", "B", None]  # typed answer wins
    assert any("key.docx: 4 of 18" in n for n in p["extraction_notes"])


def test_unusable_answer_key_keeps_the_paper(client):
    r = _upload_with_key(client, "key.docx", b"not a word file")
    assert r.status_code == 200 and len(r.json()["questions"]) == 18
    assert any("could not be used" in n for n in r.json()["extraction_notes"])
    assert _upload_with_key(client, "key.exe", b"x").status_code == 400


def test_attach_word_answer_key_on_review_page(client):
    pid = _upload_with_key(client, "key.txt", b"1-A").json()["id"]
    r = client.post(f"/api/admin/papers/{pid}/answer-key", headers=ADMIN,
                    files={"file": ("key.docx", _docx([["2", "C"]]))})
    assert r.status_code == 200 and r.json()["applied"] == 1


def test_papers_are_grouped_by_exam(client):
    assert client.get("/api/exams").json() == ["SSB-Lab Assistant Zoology", "SSB-TGT", "Sample Test"]
    with open(SAMPLES / "sample_paper.pdf", "rb") as f:
        p = client.post("/api/admin/papers/upload", headers=ADMIN, files={"file": ("p.pdf", f, "application/pdf")},
                        data={"exam": "SSB-TGT", "answer_key_text": (SAMPLES / "answer_key.txt").read_text()}).json()
    assert p["exam"] == "SSB-TGT"
    client.post(f"/api/admin/papers/{p['id']}/publish", headers=ADMIN)

    def listed():
        return next(t["exam"] for t in client.get("/api/tests").json() if t["id"] == p["id"])

    assert listed() == "SSB-TGT"
    url = f"/api/admin/papers/{p['id']}/exam"
    assert client.put(url, headers=ADMIN, json={"exam": "SSB-Lab Assistant Zoology"}).status_code == 200  # while published
    assert listed() == "SSB-Lab Assistant Zoology"
    assert client.put(url, headers=ADMIN, json={"exam": "Other"}).status_code == 422
    assert client.put(url, json={"exam": "SSB-TGT"}).status_code == 401
    r = client.post("/api/admin/papers", headers=ADMIN, json={"title": "Blank", "exam": "SSB-TGT"})
    assert r.json()["exam"] == "SSB-TGT"


def test_old_database_gets_the_exam_column(monkeypatch, tmp_path):
    from sqlalchemy import create_engine, text

    from app import database
    old = create_engine(f"sqlite:///{tmp_path}/old.db")
    with old.begin() as c:
        c.execute(text("CREATE TABLE papers (id INTEGER PRIMARY KEY, title VARCHAR(200))"))
        c.execute(text("INSERT INTO papers (title) VALUES ('Zoology')"))
    monkeypatch.setattr(database, "engine", old)
    database.upgrade_database()
    database.upgrade_database()  # running it again changes nothing
    with old.connect() as c:
        assert c.execute(text("SELECT title, exam FROM papers")).all() == [("Zoology", "SSB-Lab Assistant Zoology")]


def test_papers_follow_a_renamed_exam(client):
    from sqlalchemy import text

    from app import database
    pid = client.post("/api/admin/papers", headers=ADMIN, json={"title": "Old name"}).json()["id"]
    with database.engine.begin() as c:
        c.execute(text("UPDATE papers SET exam = 'SSB-Lab Assistant' WHERE id = :i"), {"i": pid})
    database.upgrade_database()
    assert client.get(f"/api/admin/papers/{pid}", headers=ADMIN).json()["exam"] == "SSB-Lab Assistant Zoology"
