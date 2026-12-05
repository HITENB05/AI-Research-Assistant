from pydantic import ValidationError
import pytest

from research_assistant.models import ResearchRequest


def test_research_request_normalizes_whitespace() -> None:
    request = ResearchRequest(topic="  How   do AI agents work?  ")
    assert request.topic == "How do AI agents work?"
    assert request.depth == "standard"


def test_research_request_rejects_short_topic() -> None:
    with pytest.raises(ValidationError):
        ResearchRequest(topic="AI")


def test_research_request_rejects_invalid_depth() -> None:
    with pytest.raises(ValidationError):
        ResearchRequest(topic="How do AI agents work?", depth="massive")
