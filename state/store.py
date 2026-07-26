from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Iterator

from state.models import CheckRecord, Confidence, Handle, HandleStatus, CheckResult


class Store:
    """SQLite store for handle check records.

    Schema is small and stable on purpose. The only table is `checks`.
    """

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=5000")
        return conn

    @contextmanager
    def _db(self) -> Iterator[sqlite3.Connection]:
        conn = self._conn()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def migrate(self) -> None:
        with self._db() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS checks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    handle TEXT NOT NULL,
                    platform TEXT NOT NULL,
                    status TEXT NOT NULL,
                    confidence TEXT NOT NULL,
                    checked_at TEXT NOT NULL,
                    session_id TEXT,
                    error TEXT,
                    evidence TEXT,
                    notes TEXT
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_checks_handle ON checks(handle, platform)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_checks_checked_at ON checks(checked_at)"
            )

    def record(self, result: CheckResult) -> CheckRecord:
        with self._db() as conn:
            row = conn.execute(
                """
                INSERT INTO checks
                    (handle, platform, status, confidence, checked_at, session_id, error, evidence, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    result.handle.value,
                    result.handle.platform,
                    result.status.value,
                    result.confidence.value,
                    result.checked_at.isoformat(),
                    result.session_id,
                    result.error,
                    _json(result.evidence),
                    result.notes,
                ),
            )
            return CheckRecord(
                id=row.lastrowid,
                handle=result.handle,
                platform=result.handle.platform,
                status=result.status,
                confidence=result.confidence,
                checked_at=result.checked_at,
                session_id=result.session_id,
                error=result.error,
                evidence=result.evidence,
                notes=result.notes,
            )

    def latest(
        self,
        handle: Handle,
        *,
        platform: str | None = None,
    ) -> CheckRecord | None:
        with self._db() as conn:
            rows = conn.execute(
                """
                SELECT * FROM checks
                WHERE handle = ?
                  AND (platform = ? OR ? IS NULL)
                ORDER BY id DESC
                LIMIT 1
                """,
                (handle.value, platform, platform),
            )
            row = rows.fetchone()
            if row is None:
                return None
            return self._row_to_record(row)

    def list_latest_per_handle(
        self,
        platform: str = "instagram",
        *,
        limit: int = 1000,
    ) -> list[CheckRecord]:
        with self._db() as conn:
            rows = conn.execute(
                """
                SELECT c.* FROM checks c
                JOIN (
                    SELECT handle, MAX(id) AS max_id
                    FROM checks
                    WHERE platform = ?
                    GROUP BY handle
                ) latest ON c.id = latest.max_id
                ORDER BY c.id DESC
                LIMIT ?
                """,
                (platform, limit),
            )
            return [self._row_to_record(row) for row in rows.fetchall()]

    def list_by_status(
        self,
        status: HandleStatus,
        platform: str = "instagram",
        *,
        limit: int = 1000,
    ) -> list[CheckRecord]:
        with self._db() as conn:
            rows = conn.execute(
                """
                SELECT c.* FROM checks c
                JOIN (
                    SELECT handle, MAX(id) AS max_id
                    FROM checks
                    WHERE platform = ? AND status = ?
                    GROUP BY handle
                ) latest ON c.id = latest.max_id
                ORDER BY c.id DESC
                LIMIT ?
                """,
                (platform, status.value, limit),
            )
            return [self._row_to_record(row) for row in rows.fetchall()]

    def count_by_status(self, platform: str = "instagram") -> dict[HandleStatus, int]:
        with self._db() as conn:
            rows = conn.execute(
                """
                SELECT status, COUNT(*) FROM checks
                WHERE platform = ?
                GROUP BY status
                """,
                (platform,),
            )
            out: dict[HandleStatus, int] = {}
            for row in rows.fetchall():
                out[HandleStatus(row["status"])] = row["COUNT(*)"]
            return out

    def _row_to_record(self, row: sqlite3.Row) -> CheckRecord:
        return CheckRecord(
            id=row["id"],
            handle=Handle(value=row["handle"], platform=row["platform"]),
            status=HandleStatus(row["status"]),
            confidence=Confidence(row["confidence"]),
            checked_at=datetime.fromisoformat(row["checked_at"]),
            session_id=row["session_id"],
            error=row["error"],
            evidence=_load_json(row["evidence"]) or {},
            notes=row["notes"] or "",
        )


def _json(value: object) -> str | None:
    if not value:
        return None
    import json

    return json.dumps(value, sort_keys=True, default=str)


def _load_json(value: str | None) -> dict[str, Any] | None:
    if not value:
        return None
    import json

    return json.loads(value)
