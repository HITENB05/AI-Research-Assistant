from research_assistant.providers import GeminiProvider


class FakeInteraction:
    def model_dump(self, **kwargs):
        return {
            "steps": [
                {
                    "type": "model_output",
                    "content": [
                        {
                            "type": "text",
                            "annotations": [
                                {
                                    "type": "url_citation",
                                    "title": "Example documentation",
                                    "url": "https://example.com/docs",
                                }
                            ],
                        }
                    ],
                }
            ]
        }


def test_extracts_unique_url_citations() -> None:
    sources = GeminiProvider._extract_citations(FakeInteraction())
    assert sources == [
        {"title": "Example documentation", "url": "https://example.com/docs"}
    ]
