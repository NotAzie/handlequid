from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any, Protocol

from state.models import CheckResult, Handle, HandleStatus, Confidence


class PageClassifier(Protocol):
    """Classify a Playwright page into a handle status."""

    def classify(self, page: Any, handle: Handle) -> CheckResult: ...


@dataclass
class ProbeConfig:
    platform: str = "instagram"
    session_profile_dir: str = ""
    headless: bool = False
    max_concurrent: int = 1
    delay_between_requests_s: float = 1.0
    timeout_ms: int = 25000
    retries: int = 1
    verify_ssl: bool = True


class PlatformProbe(ABC):
    """A probe that checks whether a handle is available on a platform.

    Implementations are expected to be stateful only in the sense that they
    hold a SessionManager reference. Check logic should be reentrant across
    handles.
    """

    def __init__(self, config: ProbeConfig) -> None:
        self.config = config

    @property
    @abstractmethod
    def platform(self) -> str:
        ...

    @abstractmethod
    def check(self, handle: Handle) -> CheckResult:
        """Check availability of a single handle. Must be safe to retry."""
        ...

    def _now(self) -> datetime:
        return datetime.now(UTC)

    def _sleep(self, s: float) -> None:
        import time
        time.sleep(s)

    def _classify_common(
        self,
        page: Any,
        handle: Handle,
        *,
        url: str | None = None,
        content: str | None = None,
        error: Exception | None = None,
    ) -> CheckResult:
        """Fallback classifier used when a platform probe doesn't override."""
        from session.events import SessionEventType
        from session.manager import SessionManager

        if error is not None:
            msg = str(error)
            if "timeout" in msg.lower():
                return CheckResult(
                    handle=handle,
                    status=HandleStatus.RATE_LIMITED,
                    confidence=Confidence.LOW,
                    error=msg,
                    evidence={"error_type": type(error).__name__},
                )
            return CheckResult(
                handle=handle,
                status=HandleStatus.ERROR,
                confidence=Confidence.LOW,
                error=msg,
            )

        text = (content or "").lower()
        current_url = url or (getattr(page, "url", None) or "")

        if "accounts/login" in current_url or ("log in" in text and "instagram" in text):
            return CheckResult(
                handle=handle,
                status=HandleStatus.LOGIN_REQUIRED,
                confidence=Confidence.HIGH,
                evidence={"url": current_url},
            )

        return CheckResult(
            handle=handle,
            status=HandleStatus.UNVERIFIED,
            confidence=Confidence.LOW,
            evidence={"url": current_url, "snippet": (text[:500] if text else None)},
        )
