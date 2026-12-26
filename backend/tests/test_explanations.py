from app import explanations
from tests.conftest import ADMIN
from tests.test_api import _published_paper


def _attempt(client, paper):
    a = client.post("/api/attempts", json={"paper_id": paper["id"], "candidate_name": "Reader One"}).json()
    return a


def test_past_paper_answers_are_explained(client):
    past = explanations._past()
    assert len(past) > 690 and all(len(v) > 15 for v in past.values())
    text = "How many paramecia are formed from each ex-conjugant?"
    options = ["Two", "Four", "Eight", "Sixteen"]
    assert "four small paramecia" in explanations.known(text, options, "B")
    # not shown when the key says something else, or there is no key
    assert explanations.known(text, options, "A") == "" and explanations.known(text, options, None) == ""

    p = client.post("/api/admin/papers", json={"title": "Old", "duration_minutes": 5}, headers=ADMIN).json()
    client.put(f"/api/admin/papers/{p['id']}", headers=ADMIN, json={"title": "Old", "duration_minutes": 5, "questions": [
        {"text": text, "options": options, "correct_option": "B"}]})
    client.post(f"/api/admin/papers/{p['id']}/publish", headers=ADMIN)
    a = _attempt(client, p)
    client.post(f"/api/attempts/{a['id']}/submit", json={"answers": {}})
    row = client.get(f"/api/attempts/{a['id']}/result").json()["review"][0]
    assert "four small paramecia" in row["explanation"] and row["explained_by"] == ""


def test_ai_explains_other_questions_once(client, monkeypatch):
    from app.routers import exam
    calls = []
    monkeypatch.setattr(explanations, "_ollama_json", lambda prompt, schema: calls.append(prompt) or {"explanation": " Because it\nis so. "})
    paper = _published_paper(client, 2)
    a = _attempt(client, paper)
    q = a["questions"][1]["id"]
    url = f"/api/attempts/{a['id']}/questions/{q}/explain"
    assert client.post(url).status_code == 409  # never before the test is submitted
    client.post(f"/api/attempts/{a['id']}/submit", json={"answers": {}})
    assert client.post(url).json() == {"explanation": "Because it is so.", "explained_by": "ai"}
    assert client.post(url).json()["explanation"] == "Because it is so." and len(calls) == 1
    assert "The correct answer is B. B1" in calls[0]
    row = client.get(f"/api/attempts/{a['id']}/result").json()["review"][1]
    assert row["explained_by"] == "ai"
    assert client.post(f"/api/attempts/{a['id']}/questions/999999/explain").status_code == 404
    monkeypatch.setattr(exam, "ask_ai", lambda *_: "")
    other = a["questions"][0]["id"]
    assert client.post(f"/api/attempts/{a['id']}/questions/{other}/explain").status_code == 503
