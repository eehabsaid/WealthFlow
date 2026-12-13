"""Live scraping loop across all known Cairo districts."""

from __future__ import annotations

import logging
import random
import time

from .constants import DISTRICT_PATHS, DISTRICT_ALT_PATHS, BASE_URL
from .fetchers import FetcherChain, NoBackendLeft
from .rsc_parsing import _decode_rsc, _extract_avg_price_data, _latest_apartment_price, _slug_matches

logger = logging.getLogger(__name__)


# 405 is the AWS WAF CAPTCHA refusal. A district page is always HTTP 200, so a 202 is never a
# successful load either — it is the WAF's challenge page (_get_page normalizes it to 403).
BLOCK_CODES = (401, 403, 405, 429, 503)


def _failure_reason(diag: dict) -> str:
    """Why nothing live came back: not_installed | blocked (the site refused us) | network | no_data (page changed)."""
    codes = diag.get("statuses", {})
    if any(c in codes for c in BLOCK_CODES) and not codes.get(200):
        return "blocked"
    if codes.get(200):
        return "no_data"
    return "network"


def _get_page(chain: FetcherChain, url: str, timeout: int, diag: dict):
    """The page from the current backend; a refused or failed request moves on to the next backend and retries."""
    while True:
        try:
            r = chain.get(url, timeout)
        except NoBackendLeft:
            raise
        except Exception as exc:
            logger.warning("%s via %s error: %s", url, chain.name, exc)
            r = None
        if r is not None:
            code = r.status_code
            if code == 202:
                code = 403   # a district page is always 200, so a 202 is never a successful load — it is the WAF challenge
            diag["statuses"][code] = diag["statuses"].get(code, 0) + 1
            if code not in BLOCK_CODES:
                diag["backend"] = chain.name
                return r
            logger.info("Aqarmap refused %s (HTTP %d) — trying the next backend", chain.name, code)
        if not chain.switch():
            raise NoBackendLeft()


def _fetch_price(chain: FetcherChain, path: str, timeout: int, diag: dict) -> float | None:
    """Fetch one district slug; the price, or None when the page is missing, redirected or has no price."""
    r = _get_page(chain, BASE_URL.format(path=path), timeout, diag)
    if r.status_code != 200:
        logger.debug("%-25s HTTP %d — using baseline", path, r.status_code)
        return None

    avg_data = _extract_avg_price_data(_decode_rsc(r.text))
    if not avg_data:
        logger.debug("%-25s no averagePriceData — using baseline", path)
        return None

    if not _slug_matches(avg_data, path):
        returned = avg_data.get("location", {}).get("slug", "?")
        logger.info("%-25s slug mismatch (got '%s') — redirect detected, using baseline", path, returned)
        return None

    price = _latest_apartment_price(avg_data)
    if not price:
        logger.debug("%-25s no valid price entries — using baseline", path)
    return price


def _scrape_districts(timeout: int = 20, diag: dict | None = None) -> dict[str, float]:
    """
    Fetch each district page, validate slug, return {name: price_per_sqm}.
    A district whose slug redirects to the city page is retried with its alternative slugs
    (DISTRICT_ALT_PATHS); if none works, baseline is used. Requests go through FetcherChain
    (curl_cffi → cloudscraper → real Chromium); a refused backend is replaced by the next one.
    A district that exhausts the chain re-arms it and the loop goes on — a transient rate-limit
    costs one baseline district, never the tail of the run.
    `diag`, when given, is filled with `statuses` ({http code: count}) and, if nothing live came back, `reason`.
    """
    diag = diag if diag is not None else {}
    diag["statuses"] = {}
    chain = FetcherChain()
    results: dict[str, float] = {}
    try:
        for path, name in DISTRICT_PATHS.items():
            try:
                for candidate in (path, *DISTRICT_ALT_PATHS.get(name, ())):
                    price = _fetch_price(chain, candidate, timeout, diag)
                    time.sleep(random.uniform(0.5, 1.2))
                    if price:
                        results[name] = price
                        logger.info("%-30s %10s EGP/sqm  [live]", name, f"{price:,.0f}")
                        break
            except NoBackendLeft:
                logger.warning("Aqarmap: every backend was missing or refused for %s (tried: %s) — re-arming for the next district", name, ", ".join(chain.tried) or "none")
                chain.reset()
    finally:
        chain.close()
        diag["backends_tried"] = list(dict.fromkeys(chain.tried))

    if not results:
        diag["reason"] = "not_installed" if not chain.tried else _failure_reason(diag)
    return results
