"""Why the correct answer is correct.

1. Questions made from the question bank carry their own explanation.
2. For the past papers the explanations are in bank/past_papers.json. They are found by the text of the
   question and of its correct answer, so they also work for papers uploaded earlier or again,
   and are never shown for a question whose answer key says something else.
3. For any other question the local model can write one when the candidate asks for it. It is told the
   correct answer, and its text is marked as written by AI because a small model can be wrong.
"""
import json
import re
from functools import lru_cache

from .ai_analysis import _ollama_json
from .question_bank import BANK_DIR

SCHEMA = {"type": "object", "properties": {"explanation": {"type": "string"}}, "required": ["explanation"]}


def _key(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


@lru_cache(maxsize=1)
def _past() -> dict[str, str]:
    return json.loads((BANK_DIR / "past_papers.json").read_text(encoding="utf-8"))


def known(text: str, options: list[str], correct: str | None) -> str:
    i = "ABCDE".find(correct) if correct else -1
    return _past().get(f"{_key(text)}|{_key(options[i])}", "") if 0 <= i < len(options) else ""


def ask_ai(text: str, options: list[str], correct: str) -> str:
    listed = "\n".join(f"{letter}. {o}" for letter, o in zip("ABCDE", options))
    answer = options["ABCDE".index(correct)]
    reply = _ollama_json(
        "You are a teacher helping a student after an exam.\n"
        f"Question: {text[:1500]}\n{listed}\n"
        f"The correct answer is {correct}. {answer}\n"
        "Reply as JSON. explanation: two short, simple sentences that say why this answer is correct. "
        "Use only facts you are sure of. Do not say that another option is correct.", SCHEMA)
    written = (reply or {}).get("explanation")
    return re.sub(r"\s+", " ", written).strip()[:600] if isinstance(written, str) else ""
