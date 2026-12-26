"""Application settings, read from environment variables (or a .env file)."""
import os
import shutil
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = Path(os.getenv("SSB_DATA_DIR", BASE_DIR / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'ssb_mock.db'}")

# Token required for the admin area (uploading / editing / publishing papers).
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "change-me")

# Local AI (Ollama). A 3B model runs comfortably on 8 GB RAM without a GPU.
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
OLLAMA_TIMEOUT = float(os.getenv("OLLAMA_TIMEOUT", "480"))

def _find_tesseract() -> str:
    """Path of tesseract.exe in its usual Windows install folders ('' = rely on PATH)."""
    if shutil.which("tesseract"):
        return ""
    for var, sub in (("ProgramFiles", ""), ("ProgramFiles(x86)", ""), ("LOCALAPPDATA", "Programs")):
        root = os.getenv(var)
        exe = Path(root, sub, "Tesseract-OCR", "tesseract.exe") if root else None
        if exe and exe.is_file():
            return str(exe)
    return ""


# Optional explicit path to the tesseract binary; found automatically when left empty.
TESSERACT_CMD = os.getenv("TESSERACT_CMD", "").strip() or _find_tesseract()

MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "20"))
MAX_PDF_PAGES = int(os.getenv("MAX_PDF_PAGES", "200"))

# Seconds after the deadline during which a final submit is still accepted
# (covers network latency when the browser auto-submits at 00:00:00).
SUBMIT_GRACE_SECONDS = int(os.getenv("SUBMIT_GRACE_SECONDS", "30"))

CORS_ORIGINS = [
    o.strip()
    for o in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if o.strip()
]

# Exams that papers are grouped by. To add one, add its name to this list.
# Papers uploaded before exams existed belong to the first one.
LAB_ASSISTANT_ZOOLOGY = "SSB-Lab Assistant Zoology"
EXAMS = [LAB_ASSISTANT_ZOOLOGY, "SSB-TGT", "Sample Test"]
# Old name -> new name; papers saved under an old name are moved when the app starts.
RENAMED_EXAMS = {"SSB-Lab Assistant": LAB_ASSISTANT_ZOOLOGY}

MARK_CORRECT = 1.5
MARK_WRONG = -0.5
