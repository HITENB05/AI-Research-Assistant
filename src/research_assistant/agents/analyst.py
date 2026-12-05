"""Analyst agent: turns research notes into structured insights and caveats."""

from research_assistant.models import ResearchRequest
from research_assistant.providers import GeminiProvider


class AnalystAgent:
    def __init__(self, provider: GeminiProvider) -> None:
        self.provider = provider

    def run(self, request: ResearchRequest, research_notes: str) -> str:
        prompt = f"""
You are the ANALYST in a multi-agent research team.
Topic: {request.topic}
Audience: {request.audience}

Analyse the research notes below. Do not add facts from memory. Preserve source references
and distinguish evidence from interpretation. Return these sections:
1. Key findings (ranked by importance)
2. How the findings connect
3. Disagreements, limitations or uncertainty
4. What a reader should verify independently
5. A concise central thesis for the final report

RESEARCH NOTES:
{research_notes}
""".strip()
        text, _ = self.provider.generate(prompt)
        return text
