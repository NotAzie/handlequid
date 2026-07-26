from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime


@dataclass
class SessionEvent:
    kind: str
    message: str
    timestamp: datetime = datetime.now(UTC)
    detail: dict = None

    def __post_init__(self) -> None:
        if self.detail is None:
            object.__setattr__(self, "detail", {})


class SessionEventType:
    STARTED = "session_started"
    HEALTHY = "session_healthy"
    DEGRADED = "session_degraded"
    LOGIN_LOST = "session_login_lost"
    RATE_LIMITED = "session_rate_limited"
    ERROR = "session_error"
    STOPPED = "session_stopped"
