import random
from datetime import datetime, timedelta

import pytest

from app import question_bank as bank
from app.database import SessionLocal
from app.models import Attempt, Paper
from app.routers import daily
from app.syllabus import ZOOLOGY


def _answers(attempt, right=1.0, only_wrong_in=()):
    with SessionLocal() as db:
        paper = db.get(Paper, attempt["paper"]["id"])
        out = {}
        for i, q in enumerate(paper.questions):
            ok = q.subject not in only_wrong_in and i < len(paper.questions) * right
            out[str(q.id)] = q.correct_option if ok else "ABCD"[("ABCD".index(q.correct_option) + 1) % 4]
        return out


def _submit(client, attempt, **kw):
    body = {"answers": _answers(attempt, **kw), "marked": [], "times": {str(q["id"]): 12.5 for q in attempt["questions"]}}
    assert client.post(f"/api/attempts/{attempt['id']}/submit", json=body).status_code == 200
    return client.get(f"/api/attempts/{attempt['id']}/result").json()


def _concepts(attempt):
    with SessionLocal() as db:
        return [q.concept for q in db.get(Paper, attempt["paper"]["id"]).questions]


def test_every_fact_gives_sound_questions():
    concepts = bank.load()
    assert len(concepts) > 1200
    for c in concepts:
        assert c.topic in ZOOLOGY[c.unit][2]
        for level in ("", "E", "M", "H"):
            for seed in range(4):
                q = c.make(random.Random(seed), level)
                assert len({o.lower() for o in q["options"]}) == 4, q
                assert q["correct_option"] in "ABCD" and q["explanation"] and "{" not in q["text"] + q["explanation"], q
                assert q["difficulty"] in "EMH"


def test_matching_questions_have_one_right_answer():
    for f in bank.BANK_DIR.glob("*.txt"):
        for block in f.read_text(encoding="utf-8").split("@")[1:]:
            rows = [line.split("|") for line in block.splitlines()[1:] if line.count("|") == 1 and line[0] not in "#=!+-"]
            true = {f"{a} - {b}".lower() for a, b in rows}
            for c in bank._parse("@" + block.split("\n#")[0].split("\n=")[0]):
                for seed in range(12):
                    q = c.make(random.Random(seed), "H")
                    if "correctly matched" in q["text"]:
                        good = [o for o in q["options"] if o.lower() in true]
                        assert len(good) == (3 if "NOT" in q["text"] else 1), q


def test_blueprint_and_weak_chapters():
    assert sum(bank.BLUEPRINT.values()) == 100 and set(bank.BLUEPRINT) == set(ZOOLOGY)
    counts = bank.plan_counts({"Genetics": (10, 20.0), "Leech": (9, 1.0), "Physiology": (30, 90.0)})
    assert sum(counts.values()) == 100 and counts["Genetics"] == 6 and min(counts.values()) >= 2


def test_daily_test_flow(client):
    who = {"candidate_name": "Daily Tester"}
    board = client.get("/api/daily", params={"name": "Daily Tester"}).json()
    assert board["today"]["status"] == "new" and len(board["plan"]) == 7 and not board["weak"]

    first = client.post("/api/daily/start", json=who).json()
    assert len(first["questions"]) == 100 and "correct_option" not in first["questions"][0]
    assert {q["subject"] for q in first["questions"]} == set(ZOOLOGY)
    # closing the page and coming back gives the same test
    assert client.post("/api/daily/start", json=who).json()["id"] == first["id"]

    result = _submit(client, first, only_wrong_in=("Genetics", "Embryology"))
    row = next(r for r in result["review"] if r["outcome"] == "wrong")
    assert row["explanation"] and row["seconds"] == 12.5 and result["previous"] is None
    assert result["paper"]["kind"] == "daily" and result["syllabus"]["matched"] == 100

    # one a day, unless another set is asked for
    assert client.post("/api/daily/start", json=who).status_code == 409
    second = client.post("/api/daily/start", json={**who, "another": True}).json()
    assert second["id"] != first["id"]
    a, b = _concepts(first), _concepts(second)
    assert len(set(a)) == 100 and not set(a) & set(b)
    count = lambda t, unit: sum(q["subject"] == unit for q in t["questions"])  # noqa: E731
    assert count(second, "Embryology") > count(first, "Embryology")
    assert _submit(client, second)["previous"]["id"] == first["id"]

    board = client.get("/api/daily", params={"name": "daily  tester"}).json()
    assert board["today"]["status"] == "submitted" and len(board["tests"]) == 2 and board["streak"] == 1
    assert set(board["weak"]) == {"Genetics", "Embryology"} and board["bank"]["seen"] == 200
    assert board["plan"][0]["units"][0] == "Embryology"

    # mistakes come back later in a new form
    third = client.post("/api/daily/start", json={**who, "another": True}).json()
    wrong = {c for c, q in zip(a, first["questions"]) if q["subject"] in ("Genetics", "Embryology")}
    assert wrong & set(_concepts(third))
    # generated tests are private: not in the list of tests, not in the admin list
    assert all("Daily Test" not in t["title"] for t in client.get("/api/tests").json())
    papers = client.get("/api/admin/papers", headers={"X-Admin-Token": "test-token"}).json()
    assert all("Daily Test" not in p["title"] for p in papers)
    assert client.post("/api/attempts", json={**who, "paper_id": first["paper"]["id"]}).status_code == 404


def test_next_day_is_a_new_test(client, monkeypatch):
    who = {"candidate_name": "Next Day"}
    first = client.post("/api/daily/start", json=who).json()
    _submit(client, first)
    monkeypatch.setattr(daily, "_today", lambda: (datetime.now().date() + timedelta(days=1)).isoformat())
    second = client.post("/api/daily/start", json=who).json()
    assert second["id"] != first["id"] and not set(_concepts(first)) & set(_concepts(second))


def test_practice(client):
    who = {"candidate_name": "Practice Person"}
    assert client.post("/api/practice/start", json=who).status_code == 409  # nothing known yet
    assert client.post("/api/practice/start", json={**who, "unit": "Botany"}).status_code == 404
    one = client.post("/api/practice/start", json={**who, "unit": "Annelida"}).json()
    assert len(one["questions"]) == 50 and len(set(_concepts(one))) == 50 and {q["subject"] for q in one["questions"]} == {"Annelida"}
    _submit(client, one, right=0)
    weak = client.post("/api/practice/start", json=who).json()
    assert {q["subject"] for q in weak["questions"]} == {"Annelida"}


def test_every_chapter_has_a_full_practice_set(client):
    who = {"candidate_name": "Chapter Person"}
    for unit in ZOOLOGY:
        t = client.post("/api/practice/start", json={**who, "unit": unit}).json()
        assert len(t["questions"]) == 50 and {q["subject"] for q in t["questions"]} == {unit}
        assert len(set(_concepts(t))) == 50, unit
    # the same chapter again: nearly every question is a new one
    a, b = (client.post("/api/practice/start", json={**who, "unit": "Porifera"}).json() for _ in range(2))
    texts = [{(q["text"], tuple(sorted(q["options"]))) for q in t["questions"]} for t in (a, b)]
    assert len(texts[0] & texts[1]) <= 10  # a few can come back by chance
    whole = client.post("/api/practice/start", json={**who, "whole_syllabus": True}).json()
    assert len(whole["questions"]) == 50 and {q["subject"] for q in whole["questions"]} == set(ZOOLOGY)


@pytest.mark.parametrize("bad", ["", "1", "x" * 80])
def test_names_are_checked(client, bad):
    assert client.post("/api/daily/start", json={"candidate_name": bad}).status_code == 422


def test_old_database_is_upgraded(tmp_path):
    from sqlalchemy import create_engine, inspect, text
    from app import database
    engine = create_engine(f"sqlite:///{tmp_path}/old.db")
    with engine.begin() as c:
        c.execute(text("CREATE TABLE papers (id INTEGER PRIMARY KEY, title VARCHAR(200), exam VARCHAR(60))"))
        c.execute(text("CREATE TABLE questions (id INTEGER PRIMARY KEY, text TEXT)"))
        c.execute(text("CREATE TABLE attempts (id VARCHAR(36) PRIMARY KEY)"))
        c.execute(text("INSERT INTO papers VALUES (1, 'Old', 'Sample Test')"))
        c.execute(text("INSERT INTO questions VALUES (1, 'Q')"))
    old, database.engine = database.engine, engine
    try:
        database.upgrade_database()
        database.upgrade_database()  # running it again changes nothing
    finally:
        database.engine = old
    with engine.begin() as c:
        assert c.execute(text("SELECT kind, owner_key FROM papers")).one() == ("paper", None)
        assert c.execute(text("SELECT explanation, concept FROM questions")).one() == ("", None)
    assert "question_times" in {c["name"] for c in inspect(engine).get_columns("attempts")}
    assert Attempt.__table__.c.question_times.nullable
