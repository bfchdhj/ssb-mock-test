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
        "summary": "Revise daily. You scored 13/50. Try to answer all the questions.",
        "topic_tips": ["Read about the freedom struggle."],
    }
    monkeypatch.setattr(ai_analysis, "_ollama_json", lambda prompt: fake)
    analysis, source = ai_analysis.analyse("Test", _result())
    assert source.startswith("ollama:")
    assert analysis["summary"].startswith("You scored 2 out of 7.5 marks")
    # the model's own figures and "answer everything" advice are dropped
    assert analysis["summary"].endswith("Revise daily.")
    assert analysis["improvement_topics"][0]["reason"].endswith("Read about the freedom struggle.")
    # numbers always come from the exact computation, not the model
    assert [s["subject"] for s in analysis["strong_subjects"]] == ["Physics"]
    assert [s["subject"] for s in analysis["weak_subjects"]] == ["History"]


def test_bad_ollama_output_falls_back(monkeypatch):
    monkeypatch.setattr(ai_analysis, "_ollama_json", lambda prompt: {"topic_tips": "nonsense"})
    analysis, source = ai_analysis.analyse("Test", _result())
    assert len(analysis["study_plan"]) == 7
    assert source == "rule-based"


def _fake_ollama(chunks, delay=0.0):
    import json
    import threading
    import time
    from http.server import BaseHTTPRequestHandler, HTTPServer

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            self.send_response(200)
            self.end_headers()
            try:
                for i, c in enumerate(chunks):
                    self.wfile.write((json.dumps({"response": c, "done": i == len(chunks) - 1}) + "\n").encode())
                    self.wfile.flush()
                    time.sleep(delay)
            except OSError:
                pass

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def test_streamed_answer_is_joined(monkeypatch):
    server = _fake_ollama(['{"summary": "Good', ' work", "exam_strategy": ["a", "b"]}'])
    monkeypatch.setattr(ai_analysis, "OLLAMA_URL", f"http://127.0.0.1:{server.server_port}")
    assert ai_analysis._ollama_json("x") == {"summary": "Good work", "exam_strategy": ["a", "b"]}


def test_time_limit_keeps_the_finished_part(monkeypatch):
    server = _fake_ollama(['{"summary": "Done", ', '"exam_strategy": ["a", "b', "c", "d", "e", "f"], delay=0.2)
    monkeypatch.setattr(ai_analysis, "OLLAMA_URL", f"http://127.0.0.1:{server.server_port}")
    monkeypatch.setattr(ai_analysis, "OLLAMA_TIMEOUT", 0.5)
    assert ai_analysis._ollama_json("x") == {"summary": "Done", "exam_strategy": ["a"]}


def test_ollama_not_running_returns_none(monkeypatch):
    monkeypatch.setattr(ai_analysis, "OLLAMA_URL", "http://127.0.0.1:9")
    assert ai_analysis._ollama_json("x") is None
