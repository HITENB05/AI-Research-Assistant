"""Command-line entry point."""

from __future__ import annotations

import argparse
import sys

from research_assistant.config import Settings
from research_assistant.models import ResearchRequest
from research_assistant.pipeline import ResearchPipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Research a topic with a team of AI agents.")
    parser.add_argument("topic", help="What should the agents research?")
    parser.add_argument("--audience", default="a curious university student")
    parser.add_argument("--depth", choices=["quick", "standard", "deep"], default="standard")
    args = parser.parse_args()

    try:
        report = ResearchPipeline(Settings.from_environment()).run(
            ResearchRequest(topic=args.topic, audience=args.audience, depth=args.depth)
        )
    except (ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc

    print("\nResearch finished.\n")
    print(report.report_markdown)
    print(f"\nReport ID: {report.id}")
    print("A Markdown copy is saved in the reports/ folder.")


if __name__ == "__main__":
    main()
