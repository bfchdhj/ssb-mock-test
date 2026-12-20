"""Generate sample SSB question papers for trying the app.

    python scripts/make_sample_pdf.py          -> samples/sample_paper.pdf (text PDF)
                                                  samples/sample_paper_scanned.pdf (image-only, needs OCR)
                                                  samples/answer_key.txt
"""
from pathlib import Path

import pymupdf

OUT = Path(__file__).resolve().parent.parent / "samples"

QUESTIONS = [
    ("Who was the first Chief of Defence Staff of India?",
     ["Gen Bipin Rawat", "Gen Manoj Naravane", "Adm Karambir Singh", "ACM R.K.S. Bhadauria"], "A"),
    ("The Battle of Plassey was fought in which year?", ["1757", "1764", "1857", "1761"], "A"),
    ("Which Article of the Constitution abolishes untouchability?",
     ["Article 14", "Article 17", "Article 21", "Article 32"], "B"),
    ("If the simple interest on Rs 5000 at 8 percent per annum is Rs 1200, find the time.",
     ["2 years", "3 years", "4 years", "5 years"], "B"),
    ("Choose the synonym of the word 'BRAVE'.", ["Timid", "Courageous", "Weak", "Fearful"], "B"),
    ("The SI unit of force is", ["Joule", "Watt", "Newton", "Pascal"], "C"),
    ("Deficiency of Vitamin C causes which disease?", ["Rickets", "Scurvy", "Beriberi", "Night blindness"], "B"),
    ("Which is the longest river of India?", ["Godavari", "Yamuna", "Ganga", "Brahmaputra"], "C"),
    ("Find the next number in the series 2, 6, 12, 20, 30, ?", ["40", "42", "44", "36"], "B"),
    ("The pH value of pure water at 25 degrees C is", ["5", "6", "7", "8"], "C"),
    ("Exercise 'Yudh Abhyas' is conducted between India and", ["Russia", "USA", "France", "Japan"], "B"),
    ("Which planet is known as the Red Planet?", ["Venus", "Jupiter", "Mars", "Saturn"], "C"),
    ("The value of sin 30 + cos 60 is", ["0", "1", "1/2", "2"], "B"),
    ("Which body presents the Union Budget in India? The responsibility lies with the", 
     ["RBI", "Ministry of Finance", "NITI Aayog", "SEBI"], "B"),
    ("Choose the antonym of 'ANCIENT'.", ["Old", "Modern", "Antique", "Historic"], "B"),
    ("Who founded the Maurya empire?", ["Ashoka", "Bindusara", "Chandragupta Maurya", "Samudragupta"], "C"),
    ("The area of a circle of radius 7 cm is (take pi = 22/7)", ["144 sq cm", "154 sq cm", "164 sq cm", "174 sq cm"], "B"),
    ("Which gas is most abundant in the Earth's atmosphere?", ["Oxygen", "Carbon dioxide", "Nitrogen", "Argon"], "C"),
]


def build_text() -> str:
    lines = ["SSB MOCK TEST - GENERAL ABILITY", "Time: 30 minutes   Marking: +1 / -0.5", ""]
    for i, (q, opts, _) in enumerate(QUESTIONS, start=1):
        lines.append(f"{i}. {q}")
        lines.append(f"(a) {opts[0]}    (b) {opts[1]}")
        lines.append(f"(c) {opts[2]}    (d) {opts[3]}")
        lines.append("")
    return "\n".join(lines)


def answer_key() -> str:
    return ", ".join(f"{i}-{a}" for i, (_, _, a) in enumerate(QUESTIONS, start=1))


def write_text_pdf(path: Path, text: str) -> None:
    doc = pymupdf.open()
    chunks = text.split("\n")
    per_page = 48
    for start in range(0, len(chunks), per_page):
        page = doc.new_page()
        page.insert_textbox(pymupdf.Rect(50, 50, 560, 800), "\n".join(chunks[start:start + per_page]),
                            fontsize=10.5, fontname="helv")
    doc.save(path)


def write_scanned_pdf(src: Path, path: Path) -> None:
    """Rasterise every page so the PDF has no text layer (simulates a scan)."""
    src_doc, out = pymupdf.open(src), pymupdf.open()
    for page in src_doc:
        pix = page.get_pixmap(dpi=200, colorspace=pymupdf.csGRAY)
        new = out.new_page(width=page.rect.width, height=page.rect.height)
        new.insert_image(new.rect, stream=pix.tobytes("jpeg", jpg_quality=60))
    out.save(path, garbage=4, deflate=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    text_pdf = OUT / "sample_paper.pdf"
    write_text_pdf(text_pdf, build_text())
    write_scanned_pdf(text_pdf, OUT / "sample_paper_scanned.pdf")
    (OUT / "answer_key.txt").write_text(answer_key() + "\n")
    print("Wrote", text_pdf, OUT / "sample_paper_scanned.pdf", OUT / "answer_key.txt")
