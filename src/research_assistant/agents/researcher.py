"""Researcher agent: gathers current information with Google Search grounding."""

from research_assistant.models import ResearchRequest
from research_assistant.providers import GeminiProvider


class ResearcherAgent:
    def __init__(self, provider: GeminiProvider) -> None:
        self.provider = provider

    def run(self, request: ResearchRequest) -> tuple[str, list[dict[str, str]]]:
        depth_instructions = {
            "quick": "Give a concise research brief with 4-6 important findings.",
            "standard": "Give a well-rounded research brief with 7-10 important findings.",
            "deep": "Give a detailed research brief with 10-14 findings, differing viewpoints, and open questions.",
        }
        prompt = f"""
You are the RESEARCHER in a multi-agent research team.
Research topic: {request.topic}
Intended audience: {request.audience}
Depth: {request.depth}

{depth_instructions[request.depth]}

Use Google Search grounding to find current, credible information. Prioritize primary
sources, official documentation, research papers and reputable institutions. Clearly
separate established facts from estimates, opinions and uncertainty. Include dates when
relevant. Do not invent statistics, study titles, quotations or URLs. Cite important claims
inline with source titles or URLs where possible. End with a short list of research gaps.
Return readable Markdown, not JSON.
""".strip()
        return self.provider.generate(prompt, use_google_search=True)
