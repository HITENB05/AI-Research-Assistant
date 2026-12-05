from pathlib import Path

from research_assistant.models import ResearchReport, Source
from research_assistant.storage import ReportStore


def test_store_saves_and_loads_report(tmp_path: Path) -> None:
    store = ReportStore(tmp_path / "research.db")
    report = ResearchReport(
        topic="How do AI agents work?",
        audience="students",
        depth="quick",
        report_markdown="# AI agents\n\nA report.",
        sources=[Source(title="Example source", url="https://example.com")],
    )

    store.save(report)
    loaded = store.get(report.id)

    assert loaded is not None
    assert loaded.topic == report.topic
    assert loaded.sources[0].url == "https://example.com"
    assert len(store.list_recent()) == 1
