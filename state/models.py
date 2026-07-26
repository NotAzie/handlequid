from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any


class HandleStatus(str, Enum):
    UNKNOWN = "unknown"
    AVAILABLE = "available"
    TAKEN = "taken"
    ERROR = "error"
    RATE_LIMITED = "rate_limited"
    LOGIN_REQUIRED = "login_required"
    BLOCKED = "blocked"
    UNVERIFIED = "unverified"


class Confidence(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass(frozen=True)
class Handle:
    """A candidate short handle, optionally scoped to a platform."""

    value: str
    platform: str = "instagram"
    length: int = field(init=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "length", len(self.value))

    def __str__(self) -> str:
        return self.value


@dataclass
class CheckResult:
    """Outcome of checking a single handle on a single platform."""

    handle: Handle
    status: HandleStatus
    confidence: Confidence = Confidence.LOW
    checked_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    session_id: str | None = None
    error: str | None = None
    evidence: dict[str, Any] = field(default_factory=dict)
    notes: str = ""

    @property
    def is_positive(self) -> bool:
        """True when the handle appears to be available (to be verified)."""
        return self.status in (HandleStatus.AVAILABLE, HandleStatus.UNVERIFIED)

    @property
    def is_negative(self) -> bool:
        return self.status in (
            HandleStatus.TAKEN,
            HandleStatus.BLOCKED,
            HandleStatus.RATE_LIMITED,
            HandleStatus.LOGIN_REQUIRED,
        )


@dataclass
class CheckRecord(CheckResult):
    """Persisted check with an explicit record id."""

    id: int | None = None
