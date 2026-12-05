"""Reviewer agent: checks clarity, unsupported claims and overconfident wording."""

from research_assistant.models import ResearchRequest
from research_assistant.providers import GeminiProvider


class ReviewerAgent:
    def __init__(self, provider: GeminiProvider) -> None:
        self.provider = provider

    def run(self, request: ResearchRequest, draft: str, research_notes: str) -> str:
        prompt = f"""
You are the REVIEWER and final editor in a multi-agent research team.
Review this report about: {request.topic}

Check for unsupported claims, invented numbers, missing caveats, misleading certainty,
repetition and unclear explanations. Compare claims against the research notes. Remove or
qualify any claim the notes do not support. Do not add new facts. Preserve valid source URLs
and citations. Improve the structure and readability without making the report longer than
necessary. Return the complete corrected report in Markdown, with no review commentary.

RESEARCH NOTES:
{research_notes}

DRAFT REPORT:
{draft}
""".strip()
        text, _ = self.provider.generate(prompt)
        return text
