"""FastAPI application with a small browser UI and JSON endpoints."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from research_assistant.config import Settings
from research_assistant.models import ResearchReport, ResearchRequest
from research_assistant.pipeline import ResearchPipeline
from research_assistant.storage import ReportStore

app = FastAPI(
    title="AI Research Assistant",
    description="A multi-agent research assistant powered by Gemini and Google Search.",
    version="0.1.0",
)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
STATIC_DIR = PROJECT_ROOT / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ai-research-assistant"}


@app.post("/api/research", response_model=ResearchReport)
def create_research(request: ResearchRequest) -> ResearchReport:
    try:
        return ResearchPipeline(Settings.from_environment()).run(request)
    except ValueError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.get("/api/reports", response_model=list[ResearchReport])
def list_reports() -> list[ResearchReport]:
    settings = Settings.from_environment()
    return ReportStore(settings.database_path).list_recent()


@app.get("/api/reports/{report_id}", response_model=ResearchReport)
def get_report(report_id: str) -> ResearchReport:
    settings = Settings.from_environment()
    report = ReportStore(settings.database_path).get(report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    return report
