from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from .ai_analysis import ollama_status
from .config import ADMIN_TOKEN, CORS_ORIGINS
from .database import Base, engine, upgrade_database
from .pdf_parser import tesseract_available
from .routers import admin, daily, exam

Base.metadata.create_all(bind=engine)
upgrade_database()

app = FastAPI(title="SSB Mock Test API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "X-Admin-Token"],
)


@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


app.include_router(admin.router)
app.include_router(exam.router)
app.include_router(daily.router)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "ocr": {"tesseract": tesseract_available()},
        "ai": ollama_status(),
        "default_admin_token": ADMIN_TOKEN == "change-me",
    }


# Production: serve the built React app (frontend/dist) from the same server.
FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if FRONTEND_DIST.is_dir():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(404)
        candidate = (FRONTEND_DIST / full_path).resolve()
        if full_path and candidate.is_file() and FRONTEND_DIST in candidate.parents:
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIST / "index.html")
