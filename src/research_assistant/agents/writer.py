"""Writer agent: creates a readable, audience-aware research report."""

from research_assistant.models import ResearchRequest
from research_assistant.providers import GeminiProvider


class WriterAgent:
    def __init__(self, provider: GeminiProvider) -> None:
        self.provider = provider

    def run(self, request: ResearchRequest, research_notes: str, analysis: str) -> str:
        prompt = f"""
You are the WRITER in a multi-agent research team.
Write a clear, useful research report about: {request.topic}
Audience: {request.audience}
Depth: {request.depth}

Use only information in the supplied research notes and analysis. Do not make up facts,
statistics, sources or quotations. Keep uncertainty visible. Retain references and source
URLs from the research notes. Use this structure:
# {request.topic}
## Executive summary
## Background
## Key findings
## Analysis and implications
## Limitations and open questions
## Practical takeaways

Write in accessible language. Explain technical terms on first use. Use tables only when
they genuinely improve comparison. Return Markdown only.

RESEARCH NOTES:
{research_notes}

ANALYST NOTES:
{analysis}
""".strip()
        text, _ = self.provider.generate(prompt)
        return text
