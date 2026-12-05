"""Orchestrates the four specialist agents in a predictable sequence."""

from __future__ import annotations

from research_assistant.agents.analyst import AnalystAgent
from research_assistant.agents.researcher import ResearcherAgent
from research_assistant.agents.reviewer import ReviewerAgent
from research_assistant.agents.writer import WriterAgent
from research_assistant.config import Settings
from research_assistant.models import ResearchReport, ResearchRequest, Source
from research_assistant.providers import GeminiProvider, MockProvider
from research_assistant.storage import ReportStore


class ResearchPipeline:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        if settings.ai_provider == "mock":
            provider = MockProvider()
        elif settings.ai_provider == "gemini":
            settings.validate_api_key()
            provider = GeminiProvider(settings.gemini_api_key, settings.gemini_model)
        else:
            raise ValueError("AI_PROVIDER must be either 'mock' or 'gemini'.")
        self.provider = provider
        self.researcher = ResearcherAgent(provider)
        self.analyst = AnalystAgent(provider)
        self.writer = WriterAgent(provider)
        self.reviewer = ReviewerAgent(provider)
        self.store = ReportStore(settings.database_path)

    def run(self, request: ResearchRequest) -> ResearchReport:
        """Run researcher → analyst → writer → reviewer and save the report."""
        research_notes, raw_sources = self.researcher.run(request)
        analysis = self.analyst.run(request, research_notes)
        draft = self.writer.run(request, research_notes, analysis)
        final_markdown = self.reviewer.run(request, draft, research_notes)

        sources = [Source(**source) for source in raw_sources]
        if sources:
            source_section = "\n\n## Sources found by Google Search\n"
            source_section += "\n".join(
                f"{index}. [{source.title}]({source.url})"
                for index, source in enumerate(sources, start=1)
            )
            final_markdown = final_markdown.rstrip() + source_section
        elif getattr(self.provider, "is_mock", False):
            final_markdown = (
                "> **Offline demo mode:** This report uses predefined mock responses. "
                "It did not access the web or verify factual claims.\n\n"
                + final_markdown
            )
        else:
            final_markdown += (
                "\n\n> **Source note:** Gemini did not return extractable URL citation "
                "metadata for this run. Verify important claims before relying on them.\n"
            )

        report = ResearchReport(
            topic=request.topic,
            audience=request.audience,
            depth=request.depth,
            report_markdown=final_markdown,
            sources=sources,
        )
        self._save_markdown(report)
        self.store.save(report)
        return report

    def _save_markdown(self, report: ResearchReport) -> None:
        self.settings.reports_dir.mkdir(parents=True, exist_ok=True)
        safe_name = "".join(
            character.lower() if character.isalnum() else "-"
            for character in report.topic
        ).strip("-")
        safe_name = "-".join(part for part in safe_name.split("-") if part)[:55]
        filename = f"{safe_name or 'research'}-{report.id[:8]}.md"
        (self.settings.reports_dir / filename).write_text(
            report.report_markdown, encoding="utf-8"
        )
