# SSB Mock Test – AI-powered online examination

Upload PDF question papers, turn them into timed online tests, score them with SSB
negative marking, and get a personalised analysis from a **local AI model** (no paid APIs).

| Layer | Technology |
|---|---|
| Frontend | React + TypeScript (Vite), Tailwind CSS, Recharts |
| Backend | Python FastAPI, SQLAlchemy, SQLite |
| PDF / OCR | PyMuPDF, Tesseract (via pytesseract) |
| Local AI | Ollama (default model `llama3.2:3b`, runs on 8 GB RAM, CPU only) |

![Exam screen](docs/screenshots/4-exam-last-page.png)

---

## 1. Install the prerequisites (once)

| Tool | Windows | macOS | Ubuntu/Debian |
|---|---|---|---|
| Python 3.11+ | [python.org](https://www.python.org/downloads/) (tick "Add to PATH") | `brew install python` | `sudo apt install python3 python3-venv` |
| Node.js 20+ | [nodejs.org](https://nodejs.org) | `brew install node` | [nodejs.org](https://nodejs.org) |
| Tesseract OCR *(for scanned PDFs)* | [UB-Mannheim installer](https://github.com/UB-Mannheim/tesseract/wiki) | `brew install tesseract` | `sudo apt install tesseract-ocr` |
| Ollama *(for AI analysis)* | [ollama.com/download](https://ollama.com/download) | same | `curl -fsSL https://ollama.com/install.sh \| sh` |

Then download the AI model (about 2 GB, once):

```bash
ollama pull llama3.2:3b
```

Tesseract and Ollama are optional: without Tesseract only text-based PDFs can be read;
without Ollama the analysis falls back to a built-in rule-based mode.

## 2. Open in VS Code

1. **File → Open Folder…** and choose `ssb-mock-test`.
2. Accept the **recommended extensions** prompt (Python, Tailwind CSS, …).
3. **Terminal → Run Task… → `Setup: all`** – creates `backend/.venv` and runs `npm install`.
4. **Ctrl+Shift+P → "Python: Select Interpreter"** → pick `backend/.venv`.
5. Copy `backend/.env.example` to `backend/.env` and set your own `ADMIN_TOKEN`.
   (Windows: also set `TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe` if Tesseract is not on PATH.)

## 3. Run it

* **Ctrl+Shift+B** (task `Run: full app`) starts both servers, **or**
* **F5** with *"Full app (backend + frontend)"* to run with the debugger.

Open **http://localhost:5173**.

Manual alternative (two terminals):

```bash
cd backend
python -m venv .venv
.venv/bin/pip install -r requirements.txt        # Windows: .venv\Scripts\pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --reload --port 8000
```

```bash
cd frontend
npm install
npm run dev
```

## 4. Try it with the sample paper

1. Go to **Admin**, sign in with your `ADMIN_TOKEN` (default `change-me`).
2. Upload `backend/samples/sample_paper.pdf` (or `sample_paper_scanned.pdf` to test OCR).
3. Paste the contents of `backend/samples/answer_key.txt` into **Answer key** → *Apply*.
4. Review/edit the questions → **Save & publish**.
5. Go to **Take Test**, enter your name, click **Start Test**.

Regenerate the samples with the VS Code task *Generate sample PDFs*.

---

## Features

**Candidate**
- Welcome screen: name is required; the timer starts on the server only when **Start Test** is clicked.
- 8 questions per page, **Next / Previous / Preview**, answers kept during navigation.
- Preview grid shows answered / not answered / marked-for-review; click any number to jump there.
- Countdown in `HH:MM:SS`, warning at 5 minutes, automatic submission at `00:00:00`.
- Answers are **auto-saved** to the server (and to the browser as a backup) – a page refresh or
  dropped connection resumes the test with the same deadline.
- **Submit Test** on the last page; confirmation dialog; answers are locked after submission.

**Results** – name, totals, correct / wrong / unanswered, final score, accuracy, time taken,
subject-wise chart and table, full answer review, print / save as PDF.

**AI analysis** – strong and weak subjects, topics with the most mistakes (computed exactly
from your answers), plus AI-written summary, recommended topics, a 7-day study plan, exam strategy
and new practice questions. Runs fully offline through Ollama.

**History** – all past results for a candidate name, score trend chart, side-by-side
comparison of any two tests, and the AI recommendations saved with each test.

**Admin** – PDF upload with automatic question/option extraction (text PDFs and scanned PDFs via
OCR), automatic subject/topic tagging, answer key by paste, file (txt/csv/pdf) or per question,
an "Answer Key" section inside the PDF is detected automatically, full review/edit before
publishing. Published papers that candidates have taken are locked, so results stay consistent.

### Marking scheme

| Answer | Marks |
|---|---|
| Correct | +1 |
| Wrong | −0.5 |
| Unanswered | 0 |

`Final score = Correct − (Wrong × 0.5)` · `Accuracy = Correct ÷ Attempted × 100`

### Supported PDF question formats

```
1. Question text            Q1. Question text          (1) Question text
(a) opt  (b) opt            A. opt                     (1) opt (2) opt (3) opt (4) opt
(c) opt  (d) opt            B. opt
Answer: B                   Ans: (c)
```

Options may be on one line or several; multi-line questions are joined. Always review the
extracted paper before publishing – OCR results in particular can contain small errors.

---

## Security & reliability

- Admin area protected by `ADMIN_TOKEN` (sent as a header, compared in constant time).
- Uploads: PDF signature check, size limit (`MAX_UPLOAD_MB`), page limit, encrypted PDFs rejected,
  files processed in memory and never written to disk.
- Correct answers are never sent to the exam screen.
- The deadline is enforced by the server; late answers are rejected and an expired test is
  auto-submitted with the last saved answers even if the browser was closed.
- Duplicate submissions are prevented with an atomic status update (double clicks or retries
  return the original result).
- CORS restricted to the dev origin; `nosniff`, `DENY` framing and no-referrer headers.

## Configuration (`backend/.env`)

| Variable | Default | Purpose |
|---|---|---|
| `ADMIN_TOKEN` | `change-me` | Admin password |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama server |
| `OLLAMA_MODEL` | `llama3.2:3b` | Any Ollama model; `qwen2.5:3b` and `phi3:mini` also fit 8 GB |
| `OLLAMA_TIMEOUT` | `240` | Seconds to wait for the AI |
| `TESSERACT_CMD` | *(PATH)* | Full path to `tesseract` if not on PATH |
| `MAX_UPLOAD_MB` | `20` | Upload size limit |
| `SUBMIT_GRACE_SECONDS` | `30` | Network grace period after the deadline |
| `DATABASE_URL` | `sqlite:///backend/data/ssb_mock.db` | Database location |

## Tests

```bash
cd backend
.venv/bin/python -m pytest -q
```

19 tests cover the PDF parser formats, answer-key parsing, the marking scheme, the full exam
flow, duplicate submission, server-side auto-submission, admin locking and the AI merge/fallback logic.

## Deployment (single server)

```bash
cd frontend && npm run build
cd ../backend && .venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

When `frontend/dist` exists, FastAPI serves the app itself at `http://<host>:8000`.
Put it behind HTTPS (e.g. Caddy or Nginx) before exposing it outside your network.

## Project structure

```
backend/
  app/
    main.py          FastAPI app, health check, static hosting
    config.py        settings from .env
    models.py        Paper, Question, Attempt (SQLite)
    pdf_parser.py    PyMuPDF text + Tesseract OCR, MCQ and answer-key parsing
    classifier.py    keyword subject/topic tagging
    scoring.py       +1 / -0.5 / 0 marking, subject & topic stats
    ai_analysis.py   Ollama analysis with offline fallback
    routers/admin.py upload, review, answer key, publish
    routers/exam.py  attempts, autosave, submit, results, history
  scripts/make_sample_pdf.py
  samples/           sample papers + answer key
  tests/
frontend/src/
  pages/             Welcome, Exam, Result, History, AdminPapers, AdminPaperEdit
  components/        charts, AI analysis view, modal, admin sign-in
  api.ts             typed API client
```

## Future enhancements

AI-generated full mock tests, subject-wise tests, difficulty levels, leaderboard, detailed
explanations, per-day study reminders.
