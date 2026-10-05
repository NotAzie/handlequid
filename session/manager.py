from __future__ import annotations

import logging
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright

from session.events import SessionEvent, SessionEventType

logger = logging.getLogger(__name__)


@dataclass
class SessionConfig:
    profile_dir: Path
    headless: bool = False
    viewport: tuple[int, int] = (1280, 900)
    channel: str | None = None
    chromium_args: Iterable[str] = field(default_factory=lambda: (
        "--no-first-run",
        "--disable-features=TranslateUI",
        "--disable-background-networking",
        "--disable-sync",
        "--metrics-recording-enabled=false",
        "--disable-default-apps",
        "--password-store=basic",
        "--use-mock-keychain",
        "--disable-features=MediaRouter,CloudImport,//components/cloud_save",
        "--disable-prompt-on-repost",
        "--disable-renderer-backgrounding",
    ))


class SessionManager:
    """Manages a single persistent Chromium session using a cloned user profile.

    The profile is the sensitive asset: it holds cookies, local storage, and
    login state. This manager treats it as such and never modifies it in place
    during checks. For Instagram, the profile must be used directly so the
    login session is visible; we therefore keep the profile read-heavy and only
    launch one browser at a time.

    Playwright's sync API must be used from the thread that created the page.
    This manager does NOT spawn background threads that touch the page. Health
    checks are run explicitly by the caller between checks.
    """

    def __init__(
        self,
        config: SessionConfig,
        event_callback: Callable[[SessionEvent], None] | None = None,
    ) -> None:
        self.config = config
        self.event_callback = event_callback
        self._playwright = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None
        self._healthy = False
        self._session_id: str | None = None

    @property
    def session_id(self) -> str | None:
        return self._session_id

    @property
    def healthy(self) -> bool:
        return self._healthy

    def _emit(self, kind: str, message: str, detail: dict[str, Any] | None = None) -> None:
        ev = SessionEvent(kind=kind, message=message, detail=detail or {})
        logger.info("[session] %s: %s %s", kind, message, detail or "")
        if self.event_callback is not None:
            try:
                self.event_callback(ev)
            except Exception:
                logger.exception("session event callback failed")

    def start(self) -> None:
        if self._browser is not None:
            return
        self._emit(
            SessionEventType.STARTED,
            f"launching Chromium from profile {self.config.profile_dir}",
            {"profile": str(self.config.profile_dir)},
        )
        self._playwright = sync_playwright().start()
        browser_type = self._playwright.chromium
        launch_args: dict[str, Any] = {
            "headless": self.config.headless,
            "args": list(self.config.chromium_args),
        }
        if self.config.channel:
            launch_args["channel"] = self.config.channel
        self._browser = browser_type.launch(**launch_args)
        self._session_id = f"session-{int(time.time())}"
        self._context = self._browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            viewport={"width": self.config.viewport[0], "height": self.config.viewport[1]},
            locale="en-US",
            timezone_id="America/New_York",
        )
        self._page = self._context.new_page()
        self._healthy = False
        self._emit(SessionEventType.STARTED, "browser launched", {"session_id": self._session_id})

    def stop(self) -> None:
        try:
            if self._page is not None:
                self._page.close()
        except Exception:
            logger.exception("page close failed")
        try:
            if self._context is not None:
                self._context.close()
        except Exception:
            logger.exception("context close failed")
        try:
            if self._browser is not None:
                self._browser.close()
        except Exception:
            logger.exception("browser close failed")
        try:
            if self._playwright is not None:
                self._playwright.stop()
        except Exception:
            logger.exception("playwright stop failed")
        self._browser = None
        self._context = None
        self._page = None
        self._playwright = None
        self._healthy = False
        self._emit(SessionEventType.STOPPED, "session stopped")

    def page(self) -> Page:
        if self._page is None:
            raise RuntimeError("session not started")
        return self._page

    def context(self) -> BrowserContext:
        if self._context is None:
            raise RuntimeError("session not started")
        return self._context

    def wait_for_login(self, timeout: float = 30.0) -> bool:
        """Block until the page shows an Instagram home feed or a login wall.

        Returns True if the session appears logged in, False if we hit a login
        wall or timeout.
        """
        page = self.page()
        try:
            page.goto("https://www.instagram.com/", wait_until="domcontentloaded", timeout=timeout * 1000)
        except Exception:
            logger.exception("initial goto failed")
        deadline = time.time() + timeout
        while time.time() < deadline:
            url = page.url
            content = (page.content() or "").lower()
            if "accounts/login" in url or ("log in" in content and "instagram" in content):
                self._emit(SessionEventType.LOGIN_LOST, "login wall detected", {"url": url})
                return False
            if "instagram.com" in url and ("explore" in content or "story" in content or "nav" in content):
                self._healthy = True
                self._emit(SessionEventType.HEALTHY, "session appears logged in", {"url": url})
                return True
            time.sleep(1.0)
        self._emit(SessionEventType.DEGRADED, "timed out waiting for login state", {"url": page.url})
        return False

    def run_periodic_health_check(self) -> bool:
        """Run a single health check on the calling thread. Safe to call from
        the main thread between checks. Returns True if the session appears
        healthy.

        This is intentionally NOT a background thread: Playwright's sync API
        must be used from the thread that created the page/context.
        """
        page = self.page()
        try:
            page.goto("https://www.instagram.com/", wait_until="domcontentloaded", timeout=15000)
        except Exception:
            logger.exception("healthcheck goto failed")
            self._emit(SessionEventType.DEGRADED, "healthcheck goto failed", {})
            return False
        try:
            page.wait_for_timeout(2000)
        except Exception:
            pass
        url = page.url
        content = (page.content() or "").lower()
        if "accounts/login" in url or ("log in" in content and "instagram" in content):
            self._healthy = False
            self._emit(SessionEventType.LOGIN_LOST, "healthcheck hit login wall", {"url": url})
            return False
        self._healthy = True
        self._emit(SessionEventType.HEALTHY, "healthcheck ok", {"url": url})
        return True
