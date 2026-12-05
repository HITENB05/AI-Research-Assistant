"""Application configuration loaded from environment variables and .env."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    ai_provider: str
    gemini_api_key: str
    gemini_model: str
    database_path: Path
    reports_dir: Path

    @classmethod
    def from_environment(cls) -> "Settings":
        """Build settings and resolve local paths relative to the project folder."""
        ai_provider = os.getenv("AI_PROVIDER", "mock").strip().lower()
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        model = os.getenv("GEMINI_MODEL", "").strip()
        database_path = Path(os.getenv("DATABASE_PATH", "data/research.db"))
        reports_dir = Path(os.getenv("REPORTS_DIR", "reports"))

        if not database_path.is_absolute():
            database_path = PROJECT_ROOT / database_path
        if not reports_dir.is_absolute():
            reports_dir = PROJECT_ROOT / reports_dir

        return cls(
            ai_provider=ai_provider,
            gemini_api_key=api_key,
            gemini_model=model,
            database_path=database_path,
            reports_dir=reports_dir,
        )

    def validate_api_key(self) -> None:
        """Validate credentials only when the hosted Gemini provider is selected."""
        if not self.gemini_api_key or self.gemini_api_key == "paste_your_key_here":
            raise ValueError(
                "Gemini API key is missing. Use AI_PROVIDER=mock for offline learning mode."
            )
        if not self.gemini_model:
            raise ValueError(
                "GEMINI_MODEL is missing. Set it to a model available to your AI Studio project."
            )
