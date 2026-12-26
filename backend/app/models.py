import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .config import EXAMS
from .database import Base


def utcnow() -> datetime:
    """Naive UTC timestamp (SQLite does not keep time zones)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Paper(Base):
    __tablename__ = "papers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    exam: Mapped[str] = mapped_column(String(60), default=EXAMS[0], server_default=EXAMS[0])
    duration_minutes: Mapped[int] = mapped_column(Integer, default=60)
    status: Mapped[str] = mapped_column(String(20), default="draft")  # draft | published
    source_filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    extraction_notes: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    # "paper" = uploaded or typed by the admin; "daily" / "practice" = made for one candidate from the question bank
    kind: Mapped[str] = mapped_column(String(20), default="paper", server_default="paper")
    owner_key: Mapped[str | None] = mapped_column(String(80), nullable=True, index=True)
    day: Mapped[str | None] = mapped_column(String(10), nullable=True)  # local date, 2026-12-24

    questions: Mapped[list["Question"]] = relationship(
        back_populates="paper",
        cascade="all, delete-orphan",
        order_by="Question.number",
    )
    attempts: Mapped[list["Attempt"]] = relationship(back_populates="paper")


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    paper_id: Mapped[int] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"), index=True)
    number: Mapped[int] = mapped_column(Integer)
    text: Mapped[str] = mapped_column(Text)
    options: Mapped[list] = mapped_column(JSON, default=list)  # ["Delhi", "Mumbai", ...]
    correct_option: Mapped[str | None] = mapped_column(String(1), nullable=True)  # "A".."E"
    subject: Mapped[str] = mapped_column(String(80), default="General Knowledge")
    topic: Mapped[str] = mapped_column(String(120), default="General")
    explanation: Mapped[str] = mapped_column(Text, default="", server_default="")
    explained_by: Mapped[str] = mapped_column(String(10), default="", server_default="")  # "ai" = local model
    difficulty: Mapped[str] = mapped_column(String(1), default="", server_default="")  # E, M, H or unknown
    concept: Mapped[str | None] = mapped_column(String(300), nullable=True)  # fact in the question bank

    paper: Mapped[Paper] = relationship(back_populates="questions")


class Attempt(Base):
    __tablename__ = "attempts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    paper_id: Mapped[int] = mapped_column(ForeignKey("papers.id"), index=True)
    candidate_name: Mapped[str] = mapped_column(String(80))
    candidate_key: Mapped[str] = mapped_column(String(80), index=True)  # normalised name

    started_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    deadline: Mapped[datetime] = mapped_column(DateTime)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="in_progress")  # in_progress | submitted
    auto_submitted: Mapped[bool] = mapped_column(Boolean, default=False)

    answers: Mapped[dict] = mapped_column(JSON, default=dict)  # {"<question_id>": "A"}
    marked: Mapped[list] = mapped_column(JSON, default=list)  # [question_id, ...]
    question_times: Mapped[dict | None] = mapped_column(JSON, nullable=True)  # {"<question_id>": seconds}
    last_saved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    total_questions: Mapped[int] = mapped_column(Integer, default=0)
    correct: Mapped[int] = mapped_column(Integer, default=0)
    wrong: Mapped[int] = mapped_column(Integer, default=0)
    unanswered: Mapped[int] = mapped_column(Integer, default=0)
    score: Mapped[float] = mapped_column(Float, default=0.0)
    accuracy: Mapped[float] = mapped_column(Float, default=0.0)
    time_taken_seconds: Mapped[int] = mapped_column(Integer, default=0)
    breakdown: Mapped[dict] = mapped_column(JSON, default=dict)  # subject / topic stats

    analysis: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    analysis_source: Mapped[str | None] = mapped_column(String(40), nullable=True)
    analysis_created_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    paper: Mapped[Paper] = relationship(back_populates="attempts")
