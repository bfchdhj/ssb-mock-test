"""PDF text extraction (with OCR fallback) and MCQ / answer-key parsing."""
from __future__ import annotations

import re
import shutil
from dataclasses import dataclass, field

import pymupdf as fitz

from .config import MAX_PDF_PAGES, TESSERACT_CMD

LETTERS = "ABCDE"
MIN_TEXT_CHARS_PER_PAGE = 40  # fewer extracted characters than this => treat page as scanned
OCR_WHITE_LEVEL = 165  # greys lighter than this are treated as blank paper before OCR


class PDFError(ValueError):
    pass


@dataclass
class ExtractionResult:
    text: str
    page_count: int
    ocr_pages: list[int] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


# --------------------------------------------------------------------------- OCR

def tesseract_available() -> bool:
    if TESSERACT_CMD:
        return shutil.which(TESSERACT_CMD) is not None or __import__("os").path.exists(TESSERACT_CMD)
    return shutil.which("tesseract") is not None


def _ocr_page(page: "fitz.Page") -> str:
    import pytesseract
    from PIL import Image

    if TESSERACT_CMD:
        pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD
    pix = page.get_pixmap(dpi=300, alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L")
    # Turn faint show-through from the back of the sheet into white paper.
    img = img.point(lambda v: 255 if v > OCR_WHITE_LEVEL else v)
    # psm 6 = one uniform block: keeps question numbers on the same line as their text.
    return pytesseract.image_to_string(img, config="--psm 6")


def extract_text(pdf_bytes: bytes, force_ocr: bool = False) -> ExtractionResult:
    if not pdf_bytes.startswith(b"%PDF-"):
        raise PDFError("The uploaded file is not a valid PDF.")
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:  # noqa: BLE001
        raise PDFError("The PDF could not be opened (it may be corrupted).") from exc

    with doc:
        if doc.needs_pass:
            raise PDFError("Password-protected PDFs are not supported.")
        if doc.page_count > MAX_PDF_PAGES:
            raise PDFError(f"PDF has {doc.page_count} pages; the limit is {MAX_PDF_PAGES}.")

        result = ExtractionResult(text="", page_count=doc.page_count)
        has_ocr = tesseract_available()
        parts: list[str] = []
        for index, page in enumerate(doc):
            text = page.get_text("text", sort=True) or ""
            if force_ocr or len(text.strip()) < MIN_TEXT_CHARS_PER_PAGE:
                if has_ocr:
                    try:
                        text = _ocr_page(page)
                        result.ocr_pages.append(index + 1)
                    except Exception as exc:  # noqa: BLE001
                        result.notes.append(f"OCR failed on page {index + 1}: {exc}")
                elif text.strip() == "":
                    result.notes.append(
                        f"Page {index + 1} looks scanned but Tesseract OCR is not installed."
                    )
            parts.append(text)
        result.text = "\n".join(parts)
        if result.ocr_pages:
            result.notes.append(
                "OCR was used on page(s) " + ", ".join(map(str, result.ocr_pages))
                + ". Please review the extracted text carefully."
            )
        return result


# ------------------------------------------------------------------- normalising

_REPLACEMENTS = {
    "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u00a0": " ", "\uf0b7": " ", "\u2022": " ",
}


def normalise(text: str) -> str:
    for src, dst in _REPLACEMENTS.items():
        text = text.replace(src, dst)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"[ \t]+", " ", text)


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip(" \n\t;,")


# ----------------------------------------------------------------- answer keys

ANSWER_KEY_HEADING = re.compile(
    r"^\s*(?:answer\s*key|answers?\s*keys?|key\s*answers?|answers|solutions?)\s*[:\-]?\s*$",
    re.I | re.M,
)
ANSWER_PAIR = re.compile(
    r"(?<!\d)(\d{1,3})\s*[.):\-=]?\s*\(?\s*([A-Ea-e])\s*\)?(?![A-Za-z])"
)


def parse_answer_key(text: str) -> dict[int, str]:
    """Parse '1-A 2-C', '1. (b)', 'Q3: D', one-per-line tables, etc."""
    key: dict[int, str] = {}
    for num, letter in ANSWER_PAIR.findall(normalise(text)):
        n = int(num)
        if n > 0 and n not in key:
            key[n] = letter.upper()
    return key


# --------------------------------------------------------------- question parse

Q_PREFIXED = re.compile(r"^\s*Q(?:ues(?:tion)?)?\s*\.?\s*(?:No\.?\s*)?(\d{1,3})\s*[.):\-]?\s*(.*)$", re.I)
Q_PLAIN = re.compile(r"^\s*(\d{1,3})\s*[.)]\s*(.*)$")
Q_PAREN = re.compile(r"^\s*\((\d{1,3})\)\s*(.*)$")

INLINE_ANSWER = re.compile(
    r"(?:^|\n)\s*(?:Ans(?:wer)?|Correct\s+(?:Answer|Option))\s*[:.\-]?\s*\(?\s*([A-Ea-e])\s*\)?[^\n]*",
    re.I,
)

# Option marker styles, tried in order of reliability. `{L}` is the letter/digit.
_OPTION_STYLES: list[tuple[str, str]] = [
    (r"\(\s*{L}\s*\)", "abcde"),                      # (a)
    (r"(?:(?<=\s)|^)\[?{L}\s*[)\]]", "abcde"),          # a)  a]
    (r"(?:(?<=\s)|^){L}\s*[.:](?=\s)", "abcde"),        # a.  A:
    (r"\(\s*{L}\s*\)", "12345"),                       # (1)
    # OCR-tolerant: allow one stray character, e.g. "(6b)", "(qd)", "(6)" for (b)
    (r"\(\s*\w?{L}\w?\s*\)", "abcde"),
]

# Characters OCR commonly produces instead of an option letter.
_OCR_ALTERNATES = {"b": "[b6]", "c": "[ce]", "d": "[d]", "a": "[a]", "e": "[e]"}


def _find_options(block: str) -> tuple[int, list[str]] | None:
    """Return (start index of first option, [option texts]) or None.

    Every marker style is tried; the one that finds the most options wins
    (ties go to the more reliable, earlier style).
    """
    best: tuple[int, list[str]] | None = None
    for pattern, labels in _OPTION_STYLES:
        spans: list[tuple[int, int]] = []
        pos = 0
        for label in labels:
            token = _OCR_ALTERNATES[label] if pattern.startswith(r"\(\s*\w?") else re.escape(label)
            rx = re.compile(pattern.format(L=token), re.I | re.M)
            m = rx.search(block, pos)
            if not m:
                break
            spans.append((m.start(), m.end()))
            pos = m.end()
        if len(spans) < 2 or (best and len(spans) <= len(best[1])):
            continue
        options = []
        for i, (_, end) in enumerate(spans):
            nxt = spans[i + 1][0] if i + 1 < len(spans) else len(block)
            options.append(_clean(block[end:nxt]))
        if all(options):
            best = (spans[0][0], options)
    return best


# "5 The second ..." - OCR sometimes loses the full stop after a question number.
Q_NO_DOT = re.compile(r"^\W*(\d{1,3})\W+([A-Z].*)$")
MAX_NUMBER_GAP = 3  # unreadable question numbers to skip over before giving up


def _has_options(lines: list[str]) -> bool:
    return _find_options("\n".join(lines).strip()) is not None


def _match_question_start(line: str) -> tuple[int, str] | None:
    for rx in (Q_PREFIXED, Q_PAREN, Q_PLAIN):
        m = rx.match(line)
        if m:
            return int(m.group(1)), m.group(2)
    return None


def parse_questions(text: str) -> tuple[list[dict], dict[int, str]]:
    """Split raw text into MCQs.

    Returns (questions, answer_key_from_document). Each question is a dict with
    number, text, options, correct_option.
    """
    text = normalise(text)

    # A trailing "Answer Key" section is parsed separately.
    doc_key: dict[int, str] = {}
    heading = None
    for heading in ANSWER_KEY_HEADING.finditer(text):
        pass
    if heading and heading.start() > len(text) * 0.4:
        doc_key = parse_answer_key(text[heading.end():])
        text = text[: heading.start()]

    blocks: list[tuple[int, list[str]]] = []
    last_num = 0
    for line in text.split("\n"):
        start = _match_question_start(line)
        if start:
            num, rest = start
            if (not blocks and num > 0) or num == last_num + 1:
                blocks.append((num, [rest]))
                last_num = num
                continue
        # The checks below only apply once the current question has its options,
        # so numbered statements inside a question are never mistaken for questions.
        if not start and blocks and (m := Q_NO_DOT.match(line)):
            start = int(m.group(1)), m.group(2)
            if start[0] != last_num + 1:
                start = None
        if start and blocks:
            num, rest = start
            if num == 1 and last_num >= 2 and not any(_has_options(b) for _, b in blocks):
                blocks, last_num = [(1, [rest])], 1  # what came before was an instructions list
                continue
            if last_num < num <= last_num + 1 + MAX_NUMBER_GAP and _has_options(blocks[-1][1]):
                blocks.append((num, [rest]))
                last_num = num
                continue
        if blocks:
            blocks[-1][1].append(line)

    questions: list[dict] = []
    for num, lines in blocks:
        block = "\n".join(lines).strip()
        correct = None
        m = INLINE_ANSWER.search(block)
        if m:
            correct = m.group(1).upper()
            block = (block[: m.start()] + block[m.end():]).strip()

        found = _find_options(block)
        if found:
            start, options = found
            q_text = _clean(block[:start])
        else:
            q_text, options = _clean(block), []
        if not q_text and not options:
            continue
        if correct and options and LETTERS.index(correct) >= len(options):
            correct = None
        questions.append(
            {
                "number": num,
                "text": q_text,
                "options": options[:5],
                "correct_option": correct or doc_key.get(num),
            }
        )
    return questions, doc_key
