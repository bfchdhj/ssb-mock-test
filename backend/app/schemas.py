import re
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

NAME_RE = re.compile(r"^[A-Za-z][A-Za-z .'\-]{1,59}$")
OPTION_LETTER = re.compile(r"^[A-E]$")


def iso(dt: datetime | None) -> str | None:
    return dt.isoformat(timespec="seconds") + "Z" if dt else None


def ms(dt: datetime) -> int:
    from calendar import timegm
    return timegm(dt.timetuple()) * 1000 + dt.microsecond // 1000


class QuestionIn(BaseModel):
    id: int | None = None
    text: str = Field(min_length=1, max_length=5000)
    options: list[str] = Field(min_length=2, max_length=5)
    correct_option: str | None = None
    subject: str = Field(default="General Knowledge", max_length=80)
    topic: str = Field(default="General", max_length=120)

    @field_validator("options")
    @classmethod
    def _options(cls, v: list[str]) -> list[str]:
        v = [o.strip() for o in v]
        if any(not o for o in v):
            raise ValueError("Options cannot be empty")
        if any(len(o) > 1000 for o in v):
            raise ValueError("Option too long")
        return v

    @field_validator("correct_option")
    @classmethod
    def _correct(cls, v: str | None) -> str | None:
        if v in (None, ""):
            return None
        v = v.strip().upper()
        if not OPTION_LETTER.match(v):
            raise ValueError("Correct option must be A-E")
        return v


class PaperUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    duration_minutes: int = Field(ge=1, le=600)
    questions: list[QuestionIn] = Field(max_length=1000)


class PaperCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    duration_minutes: int = Field(default=60, ge=1, le=600)


class AnswerKeyText(BaseModel):
    text: str = Field(min_length=1, max_length=50000)


class StartAttempt(BaseModel):
    paper_id: int
    candidate_name: str

    @field_validator("candidate_name")
    @classmethod
    def _name(cls, v: str) -> str:
        v = re.sub(r"\s+", " ", v).strip()
        if not NAME_RE.match(v):
            raise ValueError("Enter a valid name (2-60 letters; spaces, dots, apostrophes and hyphens allowed)")
        return v


class AnswersIn(BaseModel):
    answers: dict[str, str | None] = Field(default_factory=dict)
    marked: list[int] = Field(default_factory=list)


class SubmitIn(AnswersIn):
    auto: bool = False
