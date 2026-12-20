"""Admin: upload PDFs, review/edit extracted questions, answer keys, publishing."""
import os

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..classifier import SUBJECTS, classify
from ..config import MAX_UPLOAD_MB
from ..database import get_db
from ..models import Attempt, Paper, Question
from ..pdf_parser import PDFError, extract_text, parse_answer_key, parse_questions, tesseract_available
from ..schemas import AnswerKeyText, PaperCreate, PaperUpdate, iso
from ..security import require_admin

router = APIRouter(prefix="/api/admin", tags=["admin"], dependencies=[Depends(require_admin)])

LETTERS = "ABCDE"


async def _read_upload(file: UploadFile, allowed_ext: tuple[str, ...]) -> bytes:
    name = os.path.basename(file.filename or "")
    if not name.lower().endswith(allowed_ext):
        raise HTTPException(400, f"Only {', '.join(allowed_ext)} files are allowed")
    limit = MAX_UPLOAD_MB * 1024 * 1024
    data = await file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(413, f"File is larger than {MAX_UPLOAD_MB} MB")
    if not data:
        raise HTTPException(400, "Uploaded file is empty")
    return data


def _get_paper(db: Session, paper_id: int) -> Paper:
    paper = db.get(Paper, paper_id)
    if not paper:
        raise HTTPException(404, "Paper not found")
    return paper


def _attempt_count(db: Session, paper_id: int) -> int:
    return db.scalar(select(func.count()).select_from(Attempt).where(Attempt.paper_id == paper_id)) or 0


def paper_summary(db: Session, p: Paper) -> dict:
    return {
        "id": p.id, "title": p.title, "duration_minutes": p.duration_minutes, "status": p.status,
        "source_filename": p.source_filename, "created_at": iso(p.created_at),
        "question_count": len(p.questions),
        "missing_answers": sum(1 for q in p.questions if not q.correct_option),
        "attempt_count": _attempt_count(db, p.id),
    }


def paper_detail(db: Session, p: Paper) -> dict:
    return {
        **paper_summary(db, p),
        "extraction_notes": p.extraction_notes or [],
        "subjects": SUBJECTS,
        "questions": [
            {"id": q.id, "number": q.number, "text": q.text, "options": q.options,
             "correct_option": q.correct_option, "subject": q.subject, "topic": q.topic}
            for q in p.questions
        ],
    }


def _apply_key(paper: Paper, key: dict[int, str]) -> dict:
    applied, invalid = 0, []
    numbers = {q.number for q in paper.questions}
    for q in paper.questions:
        letter = key.get(q.number)
        if not letter:
            continue
        if LETTERS.index(letter) >= len(q.options):
            invalid.append(q.number)
            continue
        q.correct_option = letter
        applied += 1
    return {"applied": applied, "invalid": invalid, "unmatched": sorted(set(key) - numbers)}


def _ensure_editable(paper: Paper) -> None:
    if paper.status == "published":
        raise HTTPException(409, "Unpublish the paper before editing it")


@router.post("/login")
def login():
    return {"ok": True}


@router.get("/papers")
def list_papers(db: Session = Depends(get_db)):
    papers = db.scalars(select(Paper).order_by(Paper.created_at.desc())).all()
    return [paper_summary(db, p) for p in papers]


@router.post("/papers")
def create_paper(body: PaperCreate, db: Session = Depends(get_db)):
    paper = Paper(title=body.title.strip(), duration_minutes=body.duration_minutes, extraction_notes=[])
    db.add(paper)
    db.commit()
    return paper_detail(db, paper)


@router.post("/papers/upload")
async def upload_paper(
    file: UploadFile = File(...),
    title: str = Form(default=""),
    duration_minutes: int = Form(default=60),
    force_ocr: bool = Form(default=False),
    answer_key_text: str = Form(default=""),
    db: Session = Depends(get_db),
):
    if not 1 <= duration_minutes <= 600:
        raise HTTPException(422, "Duration must be between 1 and 600 minutes")
    data = await _read_upload(file, (".pdf",))
    try:
        extracted = extract_text(data, force_ocr=force_ocr)
    except PDFError as exc:
        raise HTTPException(400, str(exc)) from exc

    questions, doc_key = parse_questions(extracted.text)
    notes = list(extracted.notes)
    if not questions:
        notes.append("No questions could be detected automatically. Add them manually below.")
    no_opts = [q["number"] for q in questions if len(q["options"]) < 2]
    if no_opts:
        notes.append(f"Options were not detected for question(s): {', '.join(map(str, no_opts[:30]))}.")
    if doc_key:
        notes.append(f"An answer key with {len(doc_key)} entries was found inside the PDF.")

    filename = os.path.basename(file.filename or "paper.pdf")[:255]
    paper = Paper(
        title=(title.strip() or os.path.splitext(filename)[0])[:200],
        duration_minutes=duration_minutes, source_filename=filename, extraction_notes=notes,
    )
    for q in questions:
        subject, topic = classify(q["text"], q["options"])
        paper.questions.append(Question(
            number=q["number"], text=q["text"] or f"Question {q['number']}", options=q["options"],
            correct_option=q["correct_option"], subject=subject, topic=topic,
        ))
    db.add(paper)
    db.flush()
    if answer_key_text.strip():
        _apply_key(paper, parse_answer_key(answer_key_text))
    db.commit()
    return paper_detail(db, paper)


@router.get("/papers/{paper_id}")
def get_paper(paper_id: int, db: Session = Depends(get_db)):
    return paper_detail(db, _get_paper(db, paper_id))


@router.put("/papers/{paper_id}")
def update_paper(paper_id: int, body: PaperUpdate, db: Session = Depends(get_db)):
    paper = _get_paper(db, paper_id)
    _ensure_editable(paper)
    for q in body.questions:
        if q.correct_option and LETTERS.index(q.correct_option) >= len(q.options):
            raise HTTPException(422, f"Correct option {q.correct_option} does not exist for a question")
    paper.title = body.title.strip()
    paper.duration_minutes = body.duration_minutes

    existing = {q.id: q for q in paper.questions}
    keep = []
    for number, qin in enumerate(body.questions, start=1):
        q = existing.get(qin.id) if qin.id else None
        if q is None:
            q = Question()
        q.number, q.text, q.options = number, qin.text.strip(), qin.options
        q.correct_option, q.subject, q.topic = qin.correct_option, qin.subject.strip(), qin.topic.strip()
        keep.append(q)
    paper.questions = keep
    db.commit()
    db.refresh(paper)
    return paper_detail(db, paper)


@router.post("/papers/{paper_id}/answer-key")
async def upload_answer_key(
    paper_id: int, file: UploadFile | None = File(default=None), text: str = Form(default=""),
    db: Session = Depends(get_db),
):
    paper = _get_paper(db, paper_id)
    _ensure_editable(paper)
    if file is not None and file.filename:
        data = await _read_upload(file, (".pdf", ".txt", ".csv"))
        if data.startswith(b"%PDF-"):
            try:
                raw = extract_text(data).text
            except PDFError as exc:
                raise HTTPException(400, str(exc)) from exc
        else:
            raw = data.decode("utf-8", errors="ignore")
    else:
        raw = text
    key = parse_answer_key(raw)
    if not key:
        raise HTTPException(422, "No answers found. Use a format like '1-A, 2-C, 3-B'.")
    report = _apply_key(paper, key)
    db.commit()
    return {**report, "paper": paper_detail(db, paper)}


@router.post("/papers/{paper_id}/answer-key/text")
def answer_key_text(paper_id: int, body: AnswerKeyText, db: Session = Depends(get_db)):
    paper = _get_paper(db, paper_id)
    _ensure_editable(paper)
    key = parse_answer_key(body.text)
    if not key:
        raise HTTPException(422, "No answers found. Use a format like '1-A, 2-C, 3-B'.")
    report = _apply_key(paper, key)
    db.commit()
    return {**report, "paper": paper_detail(db, paper)}


@router.post("/papers/{paper_id}/retag")
def retag(paper_id: int, db: Session = Depends(get_db)):
    paper = _get_paper(db, paper_id)
    _ensure_editable(paper)
    for q in paper.questions:
        q.subject, q.topic = classify(q.text, q.options)
    db.commit()
    return paper_detail(db, paper)


@router.post("/papers/{paper_id}/publish")
def publish(paper_id: int, db: Session = Depends(get_db)):
    paper = _get_paper(db, paper_id)
    if not paper.questions:
        raise HTTPException(422, "Add at least one question before publishing")
    problems = [q.number for q in paper.questions if not q.correct_option or len(q.options) < 2]
    if problems:
        raise HTTPException(
            422, f"Questions missing options or a correct answer: {', '.join(map(str, problems[:40]))}"
        )
    paper.status = "published"
    db.commit()
    return paper_detail(db, paper)


@router.post("/papers/{paper_id}/unpublish")
def unpublish(paper_id: int, db: Session = Depends(get_db)):
    paper = _get_paper(db, paper_id)
    if _attempt_count(db, paper_id):
        raise HTTPException(409, "Candidates have already taken this paper; it can no longer be edited")
    paper.status = "draft"
    db.commit()
    return paper_detail(db, paper)


@router.delete("/papers/{paper_id}")
def delete_paper(paper_id: int, db: Session = Depends(get_db)):
    paper = _get_paper(db, paper_id)
    if _attempt_count(db, paper_id):
        raise HTTPException(409, "This paper has candidate results and cannot be deleted")
    db.delete(paper)
    db.commit()
    return {"ok": True}


@router.get("/ocr-status")
def ocr_status():
    return {"tesseract": tesseract_available()}
