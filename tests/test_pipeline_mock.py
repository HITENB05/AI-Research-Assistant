from pathlib import Path

from research_assistant.config import Settings
from research_assistant.models import ResearchRequest
from research_assistant.pipeline import ResearchPipeline


def test_mock_pipeline_creates_markdown_and_sqlite_report(tmp_path: Path) -> None:
    settings = Settings(
        ai_provider="mock",
        gemini_api_key="",
        gemini_model="",
        database_path=tmp_path / "data" / "research.db",
        reports_dir=tmp_path / "reports",
    )

    report = ResearchPipeline(settings).run(
        ResearchRequest(topic="How do AI agents help software developers?", depth="quick")
    )

    assert report.topic == "How do AI agents help software developers?"
    assert "Offline demo mode" in report.report_markdown
    assert "Executive summary" in report.report_markdown
    assert len(list((tmp_path / "reports").glob("*.md"))) == 1
    assert len(ResearchPipeline(settings).store.list_recent()) == 1
