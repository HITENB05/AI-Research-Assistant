from research_assistant.providers import MockProvider


def test_mock_provider_returns_demo_research_without_sources() -> None:
    provider = MockProvider()
    text, sources = provider.generate(
        "You are the RESEARCHER in a multi-agent research team.\n"
        "Research topic: How do AI agents work?",
        use_google_search=True,
    )

    assert "Demonstration research notes" in text
    assert "No web search" in text
    assert sources == []


def test_mock_provider_reviewer_returns_the_draft() -> None:
    provider = MockProvider()
    draft = "# Example report\n\nThis is a test draft."
    text, _ = provider.generate(
        "You are the REVIEWER and final editor.\nDRAFT REPORT:\n" + draft
    )

    assert text == draft
