"""Small SQLite persistence layer using Python's standard library."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from research_assistant.models import ResearchReport, Source


class ReportStore:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS reports (
                    id TEXT PRIMARY KEY,
                    topic TEXT NOT NULL,
                    audience TEXT NOT NULL,
                    depth TEXT NOT NULL,
                    report_markdown TEXT NOT NULL,
                    sources_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )"""
            )

    def save(self, report: ResearchReport) -> None:
        with self._connect() as connection:
            connection.execute(
                """INSERT INTO reports
                (id, topic, audience, depth, report_markdown, sources_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    report.id,
                    report.topic,
                    report.audience,
                    report.depth,
                    report.report_markdown,
                    json.dumps([source.model_dump() for source in report.sources]),
                    report.created_at.isoformat(),
                ),
            )

    def get(self, report_id: str) -> ResearchReport | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM reports WHERE id = ?", (report_id,)
            ).fetchone()
        if row is None:
            return None
        return self._row_to_report(row)

    def list_recent(self, limit: int = 20) -> list[ResearchReport]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM reports ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [self._row_to_report(row) for row in rows]

    @staticmethod
    def _row_to_report(row: sqlite3.Row) -> ResearchReport:
        return ResearchReport(
            id=row["id"],
            topic=row["topic"],
            audience=row["audience"],
            depth=row["depth"],
            report_markdown=row["report_markdown"],
            sources=[Source(**source) for source in json.loads(row["sources_json"])],
            created_at=row["created_at"],
        )
