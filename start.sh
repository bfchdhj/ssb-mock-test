#!/usr/bin/env bash
# One-command local setup and launch for macOS and Linux.
#
#   ./start.sh            set up (first run only) and start on http://localhost:8000
#   PORT=9000 ./start.sh  use another port
#
# Safe to run again: it only reinstalls what changed.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORT="${PORT:-8000}"
URL="http://localhost:${PORT}"

say()  { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[!]\033[0m %s\n' "$*"; }
die()  { printf '\033[1;31m[x]\033[0m %s\n' "$*" >&2; exit 1; }

hint() {
  if [[ "$(uname)" == "Darwin" ]]; then echo "brew install $1"; else echo "sudo apt install $2"; fi
}

# ------------------------------------------------------------------ prerequisites
command -v python3 >/dev/null || die "Python 3 is not installed. Install it with: $(hint python python3-venv)"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' \
  || die "Python 3.10 or newer is required (found $(python3 --version))."
command -v npm >/dev/null || die "Node.js is not installed. Install it with: $(hint node nodejs) (or from https://nodejs.org)"

command -v tesseract >/dev/null \
  || warn "Tesseract not found: scanned PDFs cannot be read. Optional: $(hint tesseract tesseract-ocr)"
command -v ollama >/dev/null \
  || warn "Ollama not found: AI analysis will use the offline rule-based mode. Optional: see https://ollama.com/download"

# ------------------------------------------------------------------------ backend
cd "$ROOT/backend"
if [[ ! -x .venv/bin/python ]]; then
  say "Creating Python virtual environment"
  python3 -m venv .venv
fi
REQ_HASH="$(cksum requirements.txt | cut -d' ' -f1)"
if [[ "$(cat .venv/.req-hash 2>/dev/null)" != "$REQ_HASH" ]]; then
  say "Installing Python packages (first run takes a minute)"
  .venv/bin/python -m pip install --quiet --upgrade pip
  .venv/bin/python -m pip install --quiet -r requirements.txt
  echo "$REQ_HASH" > .venv/.req-hash
fi
if [[ ! -f .env ]]; then
  cp .env.example .env
  warn "Created backend/.env with the default admin password 'change-me'. Edit ADMIN_TOKEN there before sharing the app."
fi

# ----------------------------------------------------------------------- frontend
cd "$ROOT/frontend"
LOCK_HASH="$(cksum package-lock.json | cut -d' ' -f1)"
if [[ ! -d node_modules || "$(cat node_modules/.lock-hash 2>/dev/null)" != "$LOCK_HASH" ]]; then
  say "Installing frontend packages (first run takes a minute)"
  npm install --no-audit --no-fund --loglevel=error
  cksum package-lock.json | cut -d' ' -f1 > node_modules/.lock-hash  # npm may rewrite the lock file
fi
say "Building the web app"
npm run build --silent >/dev/null

# --------------------------------------------------------------------------- run
cd "$ROOT/backend"
open_browser() {
  for _ in $(seq 1 60); do
    if curl -fs "$URL/api/health" >/dev/null 2>&1; then
      if command -v open >/dev/null; then open "$URL"
      elif command -v xdg-open >/dev/null; then xdg-open "$URL" >/dev/null 2>&1 || true
      fi
      return
    fi
    sleep 0.5
  done
}
[[ "${NO_BROWSER:-}" == "1" ]] || open_browser &

say "Starting SSB Mock Test on $URL  (press Ctrl+C to stop)"
exec .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port "$PORT"
