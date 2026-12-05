"""Pydantic models shared by the API, agents and storage layer."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator


class ResearchRequest(BaseModel):
    topic: str = Field(min_length=8, max_length=400, description="Topic to research")
    audience: str = Field(default="a curious university student", max_length=160)
    depth: Literal["quick", "standard", "deep"] = "standard"

    @field_validator("topic")
    @classmethod
    def clean_topic(cls, value: str) -> str:
        cleaned = " ".join(value.split())
        if len(cleaned) < 8:
            raise ValueError("Please enter a topic with at least 8 characters.")
        return cleaned


class Source(BaseModel):
    title: str
    url: str


class ResearchReport(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    topic: str
    audience: str
    depth: str
    report_markdown: str
    sources: list[Source] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
