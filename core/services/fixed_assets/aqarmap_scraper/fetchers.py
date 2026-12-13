"""
HTTP backends for the Aqarmap scraper, strongest-first fallback chain.

Aqarmap sits behind an anti-bot WAF (AWS WAF behind CloudFront, earlier Cloudflare) that keeps changing
what it blocks. One library is never enough for long, so the scraper walks this chain and moves to the
next backend as soon as one is refused (401/403/405/429/503; a 202 is never a district page, so it
counts as a challenge):

1. curl_cffi    — a real Chrome TLS/HTTP2 fingerprint (what Cloudflare checks first); fast.
2. cloudscraper — solves the older Cloudflare JS challenge.
3. browser      — a real headless Chromium through Playwright; passes the JS challenge like a person would.

A backend whose package (or Chromium) is missing is skipped. Every backend answers .get(url, timeout) with an
object that has .status_code and .text, and has .close().
"""

from __future__ import annotations

import logging
import types

from .constants import _HEADERS

logger = logging.getLogger(__name__)

_CHALLENGE_MARKERS = ("Just a moment", "cf-chl", "challenge-platform", "awsWafCookieDomainList", "gokuProps", "challenge.js")


class NoBackendLeft(Exception):
    """Every backend was missing or refused."""


class _SessionFetcher:
    def __init__(self, session, headers):
        self._session = session
        self._headers = headers

    def get(self, url, timeout):
        resp = self._session.get(url, headers=self._headers, timeout=timeout)
        # AWS WAF answers the challenge with HTTP 202 + x-amzn-waf-action; report it as a block
        # so the chain advances to the next backend instead of treating 202 as success.
        if resp.status_code == 202 and any(str(k).lower() == "x-amzn-waf-action" for k in resp.headers):
            resp = types.SimpleNamespace(status_code=403, text=resp.text, headers=resp.headers)
        return resp

    def close(self):
        close = getattr(self._session, "close", None)
        if close:
            close()


class _BrowserFetcher:
    """A real Chromium page; waits out the WAF challenge, then returns the rendered HTML."""

    def __init__(self):
        from playwright.sync_api import sync_playwright

        self._pw = sync_playwright().start()
        try:
            self._browser = self._launch()
            ctx = self._browser.new_context(user_agent=_HEADERS["User-Agent"], locale="en-US")
            self._page = ctx.new_page()
        except Exception:
            self._pw.stop()
            raise

    def _launch(self):
        args = ["--disable-blink-features=AutomationControlled"]
        try:   # the full Chromium in new headless mode looks like a normal browser to Cloudflare
            return self._pw.chromium.launch(headless=True, channel="chromium", args=args)
        except Exception:
            return self._pw.chromium.launch(headless=True, args=args)

    def _content(self):
        try:
            return self._page.content()
        except Exception:   # the page is navigating; retry on the next tick
            return ""

    def get(self, url, timeout):
        resp = self._page.goto(url, wait_until="domcontentloaded", timeout=timeout * 1000)
        html = self._content()
        for _ in range(timeout):
            # Empty html means content() raced with the navigation: keep waiting, never settle on it.
            if html and ("__next_f" in html or not any(m in html for m in _CHALLENGE_MARKERS)):
                break
            self._page.wait_for_timeout(1000)
            html = self._content()
        if "__next_f" in html:
            status = 200
        elif any(m in html for m in _CHALLENGE_MARKERS):
            status = 403
        else:
            status = resp.status if resp else 0
        return types.SimpleNamespace(status_code=status, text=html)

    def close(self):
        try:
            self._browser.close()
        finally:
            self._pw.stop()


def _curl_cffi():
    from curl_cffi import requests as cffi_requests

    headers = {k: v for k, v in _HEADERS.items() if k != "User-Agent"}   # keep the impersonated Chrome UA
    return _SessionFetcher(cffi_requests.Session(impersonate="chrome"), headers)


def _cloudscraper():
    import cloudscraper

    session = cloudscraper.create_scraper(browser={"browser": "chrome", "platform": "windows", "mobile": False})
    return _SessionFetcher(session, _HEADERS)


BACKENDS = (("curl_cffi", _curl_cffi), ("cloudscraper", _cloudscraper), ("browser", _BrowserFetcher))


class FetcherChain:
    """Opens backends lazily, in order; switch() drops the current one and opens the next."""

    def __init__(self, backends=None):
        self._pending = list(BACKENDS if backends is None else backends)
        self._current = None
        self.name = ""
        self.tried: list[str] = []

    def _open_next(self) -> bool:
        while self._pending:
            name, factory = self._pending.pop(0)
            try:
                self._current = factory()
            except Exception as exc:   # package or Chromium not installed, or it failed to start
                logger.info("Aqarmap backend %s unavailable: %s", name, exc)
                continue
            self.name = name
            self.tried.append(name)
            logger.info("Aqarmap backend: %s", name)
            return True
        return False

    def get(self, url, timeout):
        if self._current is None and not self._open_next():
            raise NoBackendLeft()
        return self._current.get(url, timeout)

    def switch(self) -> bool:
        self.close()
        return self._open_next()

    def reset(self):
        """Re-arm the backend list after a district has exhausted the chain; the next district starts fresh."""
        self.close()
        self._pending = list(BACKENDS)

    def close(self):
        if self._current is not None:
            try:
                self._current.close()
            except Exception as exc:
                logger.debug("Aqarmap backend %s close failed: %s", self.name, exc)
            self._current = None
