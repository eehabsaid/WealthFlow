"""Shared fakes for the Aqarmap diagnostics tests (no network: every backend is faked)."""

import types
from unittest import mock

from core.services.fixed_assets.aqarmap_scraper import fetchers
from core.services.fixed_assets.aqarmap_scraper.district_scraper import _scrape_districts


def _fake(status, text=""):
    """A backend factory whose every page answers `status`; .calls counts the requests."""
    calls = []

    def get(url, timeout):
        calls.append(url)
        return types.SimpleNamespace(status_code=status, text=text)

    factory = lambda: types.SimpleNamespace(get=get, close=lambda: None)  # noqa: E731
    factory.calls = calls
    return factory


def _refuses_then_serves(fail_first, price=61000):
    """Refuses the first `fail_first` requests with 403, then serves a page whose slug matches whatever was asked."""
    calls = []

    def get(url, timeout):
        calls.append(url)
        if len(calls) <= fail_first:
            return types.SimpleNamespace(status_code=403, text="")
        slug = url.split("/cairo/", 1)[1].rstrip("/")
        return types.SimpleNamespace(status_code=200, text=_page(slug, price))

    factory = lambda: types.SimpleNamespace(get=get, close=lambda: None)  # noqa: E731
    factory.calls = calls
    return factory


def _missing():
    raise ImportError("not installed")


def _page(slug, price):
    import json
    payload = ('"averagePriceData":{"location":{"slug":"%s"},'
               '"data":{"1":{"data":{"average_price":[{"value":"%s"}]}}}}' % (slug, price))
    return "self.__next_f.push([1," + json.dumps(payload) + "])"


class ScrapeRunMixin:
    def _run(self, *backends):
        diag = {}
        with mock.patch.object(fetchers, "BACKENDS", backends), mock.patch("time.sleep"):
            out = _scrape_districts(timeout=1, diag=diag)
        return out, diag
