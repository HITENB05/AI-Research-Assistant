"""AI provider implementations: offline mock mode and optional Gemini integration."""

from __future__ import annotations

import re
from typing import Any


class MockProvider:
    """Return clearly labelled demonstration content without network/API access.

    This provider is intended for learning the application flow. It does not browse
    the web, call an LLM, or verify factual claims.
    """

    is_mock = True

    def generate(
        self, prompt: str, *, use_google_search: bool = False
    ) -> tuple[str, list[dict[str, str]]]:
        role = self._detect_role(prompt)
        topic = self._extract_topic(prompt)

        if role == "researcher":
            text = (
                f"# Demonstration research notes: {topic}\n\n"
                "This is sample content from MockProvider. No web search or live AI model "
                "was used. Replace these demonstration notes with verified research before "
                "using the report for decisions.\n\n"
                "## Illustrative areas to investigate\n"
                "- Core definitions and terminology relevant to the topic.\n"
                "- Recent developments and primary-source documentation.\n"
                "- Practical applications, benefits and limitations.\n"
                "- Open questions and disagreements between credible sources.\n\n"
                "## Research gaps\n"
                "- Current sources and publication dates have not been checked.\n"
                "- Quantitative claims and examples must be verified independently.\n"
            )
        elif role == "analyst":
            text = (
                "## Key findings (illustrative)\n"
                "1. Define the problem before comparing possible solutions.\n"
                "2. Separate evidence-backed claims from assumptions.\n"
                "3. Compare benefits, costs, risks and limitations.\n\n"
                "## Connections\n"
                "The topic should be considered from technical, practical and social perspectives.\n\n"
                "## Limitations and uncertainty\n"
                "These are analysis prompts, not findings from live research.\n\n"
                "## What to verify\n"
                "Find current primary sources, check dates and validate any numerical claims.\n\n"
                "## Central thesis\n"
                f"A useful explanation of {topic} should connect its core ideas with evidence, "
                "real-world applications and limitations.\n"
            )
        elif role == "writer":
            text = (
                f"# {topic}\n\n"
                "> **Demonstration report:** This report was generated in offline mock mode. "
                "It is a template showing the report structure, not verified research.\n\n"
                "## Executive summary\n"
                f"This report introduces {topic}, outlines questions worth investigating, "
                "and identifies evidence that should be collected.\n\n"
                "## Background\n"
                "Start with definitions, context and the problem the topic addresses.\n\n"
                "## Key findings to investigate\n"
                "- Identify the most important concepts.\n"
                "- Find credible primary sources.\n"
                "- Compare different approaches and viewpoints.\n\n"
                "## Analysis and implications\n"
                "Evaluate practical usefulness alongside technical, ethical and operational limits.\n\n"
                "## Limitations and open questions\n"
                "No live sources were consulted in this demonstration.\n\n"
                "## Practical takeaways\n"
                "Use this outline as a checklist for a real research run.\n"
            )
        elif role == "reviewer":
            draft = prompt.split("DRAFT REPORT:", maxsplit=1)
            text = draft[1].strip() if len(draft) == 2 else (
                "# Demonstration report\n\nNo draft report was provided."
            )
        else:
            text = (
                f"Demonstration response for {topic}. Configure the relevant agent prompt "
                "or use an eligible live provider for model-generated content."
            )

        return text, []

    @staticmethod
    def _detect_role(prompt: str) -> str:
        match = re.search(
            r"You are the (RESEARCHER|ANALYST|WRITER|REVIEWER)\b",
            prompt,
            flags=re.IGNORECASE,
        )
        return match.group(1).lower() if match else "unknown"

    @staticmethod
    def _extract_topic(prompt: str) -> str:
        patterns = (
            r"Research topic:\s*(.+)",
            r"Topic:\s*(.+)",
            r"about:\s*(.+)",
        )
        for pattern in patterns:
            match = re.search(pattern, prompt)
            if match:
                return match.group(1).splitlines()[0].strip()
        return "your research topic"


class GeminiProvider:
    """Send one prompt to Gemini and optionally enable Google Search grounding."""

    is_mock = False

    def __init__(self, api_key: str, model: str) -> None:
        if not api_key:
            raise ValueError("GEMINI_API_KEY is not set. Add it to your .env file.")
        try:
            from google import genai
        except ImportError as exc:  # pragma: no cover - depends on local installation
            raise RuntimeError(
                "The Google Gen AI SDK is missing. Install the optional Gemini dependency."
            ) from exc

        self._client = genai.Client(api_key=api_key)
        self.model = model

    def generate(
        self, prompt: str, *, use_google_search: bool = False
    ) -> tuple[str, list[dict[str, str]]]:
        """Return generated text and any source citations supplied by Gemini."""
        options: dict[str, Any] = {
            "model": self.model,
            "input": prompt,
        }
        if use_google_search:
            options["tools"] = [{"type": "google_search"}]

        try:
            interaction = self._client.interactions.create(**options)
        except Exception as exc:  # SDK exceptions vary by API/version
            raise RuntimeError(f"Gemini request failed: {exc}") from exc

        output_text = getattr(interaction, "output_text", None)
        if not output_text:
            raise RuntimeError("Gemini returned no text. Try again or use a shorter topic.")

        citations = self._extract_citations(interaction)
        return output_text.strip(), citations

    @staticmethod
    def _to_dict(value: Any) -> dict[str, Any]:
        if isinstance(value, dict):
            return value
        if hasattr(value, "model_dump"):
            try:
                return value.model_dump(mode="json", by_alias=False)
            except TypeError:
                return value.model_dump()
        if hasattr(value, "to_dict"):
            return value.to_dict()
        return {}

    @classmethod
    def _extract_citations(cls, interaction: Any) -> list[dict[str, str]]:
        """Read URL citation annotations from model-output blocks, if present."""
        raw = cls._to_dict(interaction)
        citations: list[dict[str, str]] = []
        seen: set[str] = set()

        for step in raw.get("steps", []) or []:
            step_data = cls._to_dict(step)
            if step_data.get("type") not in {"model_output", "modelOutput"}:
                continue
            for block in step_data.get("content", []) or []:
                block_data = cls._to_dict(block)
                annotations = block_data.get("annotations", []) or []
                for annotation in annotations:
                    item = cls._to_dict(annotation)
                    annotation_type = item.get("type", "")
                    url = item.get("url") or item.get("uri")
                    title = item.get("title") or item.get("display_name") or url
                    if annotation_type in {"url_citation", "urlCitation"} and url and url not in seen:
                        seen.add(url)
                        citations.append({"title": str(title), "url": str(url)})
        return citations
