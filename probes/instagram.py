from __future__ import annotations

import logging
import re
from typing import Any

from playwright.sync_api import Page, TimeoutError as PlaywrightTimeout
from playwright.sync_api._generated import BrowserContext

from probes.base import PlatformProbe, ProbeConfig
from session.manager import SessionManager
from state.models import CheckResult, Handle, HandleStatus, Confidence

logger = logging.getLogger(__name__)

# Patterns that suggest a profile page exists for the handle.
_EXISTS_SIGNALS = (
    "/accounts/login/",
    "action=report",
)

# Signals that the handle does not exist (or is not reachable as a profile).
_GONE_SIGNALS = (
    "this account is unavailable",
    "followers i follow",
    "no posts yet",
    "s a private account",
    "this profile is unavailable",
    "page not found",
)

# Signals that strongly indicate the handle IS taken and visible.
_TAKEN_STRONG = (
    "<span>followers</span>",
    'data-testid="user-cell"',
)


class InstagramProbe(PlatformProbe):
    """Checks Instagram handle availability using a logged-in session.

    Classification logic (conservative):
    - Navigate to https://www.instagram.com/<handle>/
    - If we land on a login wall -> LOGIN_REQUIRED
    - If page content indicates the account is gone/unavailable -> AVAILABLE (with caveats)
    - If page looks like a real profile (has followers/following/interaction UI) -> TAKEN
    - Otherwise -> UNVERIFIED with the page text captured as evidence

    This deliberately does NOT attempt to sign up or claim handles. It only
    observes and records.
    """

    def __init__(self, config: ProbeConfig, session: SessionManager) -> None:
        super().__init__(config)
        self.session = session

    @property
    def platform(self) -> str:
        return "instagram"

    def check(self, handle: Handle) -> CheckResult:
        page = self.session.page()
        url = f"https://www.instagram.com/{handle.value}/"
        logger.info("probing %s -> %s", handle, url)

        try:
            page.goto(url, wait_until="domcontentloaded", timeout=self.config.timeout_ms)
        except PlaywrightTimeout:
            logger.warning("timeout loading %s", url)
            return CheckResult(
                handle=handle,
                status=HandleStatus.RATE_LIMITED,
                confidence=Confidence.LOW,
                error="page load timed out",
                evidence={"url": url},
            )
        except Exception as e:
            logger.exception("unexpected error loading %s", url)
            return CheckResult(
                handle=handle,
                status=HandleStatus.ERROR,
                confidence=Confidence.LOW,
                error=str(e),
                evidence={"url": url},
            )

        # Extra wait for SPA to settle a bit.
        try:
            page.wait_for_timeout(2500)
        except Exception:
            pass

        content = ""
        try:
            content = page.content() or ""
        except Exception:
            pass

        status, confidence, evidence = self._classify(page, handle, content=content, url=page.url)
        if self.config.delay_between_requests_s > 0:
            try:
                page.wait_for_timeout(int(self.config.delay_between_requests_s * 1000))
            except Exception:
                pass

        return CheckResult(
            handle=handle,
            status=status,
            confidence=confidence,
            evidence=evidence,
            session_id=self.session.session_id,
        )

    def _classify(
        self,
        page: Page,
        handle: Handle,
        *,
        content: str,
        url: str,
    ) -> tuple[HandleStatus, Confidence, dict[str, Any]]:
        text = content.lower()

        # Login wall is the highest-priority signal: we can't say anything else.
        if "accounts/login" in url or ("log in" in text and "instagram" in text):
            return (
                HandleStatus.LOGIN_REQUIRED,
                Confidence.HIGH,
                {"url": url, "reason": "login wall"},
            )

        # "Unavailable" phrasing often means the account existed but is now gone,
        # OR it never existed. Treat as AVAILABLE-ish with LOW confidence and
        # capture text as evidence so a human can confirm later.
        if any(s in text for s in _GONE_SIGNALS):
            return (
                HandleStatus.AVAILABLE,
                Confidence.LOW,
                {"url": url, "reason": "unavailable phrasing", "snippet": text[:600]},
            )

        # Strong existence signals.
        if any(s in text for s in _TAKEN_STRONG):
            return (
                HandleStatus.TAKEN,
                Confidence.HIGH,
                {"url": url, "reason": "profile UI detected"},
            )

        # Heuristic: count profile-like elements. This is a fallback.
        score = 0
        for token in ("followers", "following", "posts", "quadrifolium", "avatar", "username"):
            if token in text:
                score += 1

        if score >= 2:
            return (
                HandleStatus.TAKEN,
                Confidence.MEDIUM,
                {"url": url, "reason": "profile tokens detected", "score": score, "snippet": text[:400]},
            )

        return (
            HandleStatus.UNVERIFIED,
            Confidence.LOW,
            {"url": url, "reason": "uncertain", "snippet": text[:500]},
        )
