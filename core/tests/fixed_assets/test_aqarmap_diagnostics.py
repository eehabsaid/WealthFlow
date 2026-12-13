"""When the Aqarmap scrape returns nothing, the Settings toast says why (no network: every backend is faked)."""

import types
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase

from core.services.fixed_assets.aqarmap_scraper import build_rate_map, fetchers
from core.services.fixed_assets.aqarmap_scraper.constants import DISTRICT_PATHS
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


class ScrapeReasonTest(SimpleTestCase):
    def _run(self, *backends):
        diag = {}
        with mock.patch.object(fetchers, "BACKENDS", backends), mock.patch("time.sleep"):
            out = _scrape_districts(timeout=1, diag=diag)
        return out, diag

    def test_site_refusal_is_reported_as_blocked(self):
        out, diag = self._run(("a", _fake(403)))
        self.assertEqual((out, diag["reason"]), ({}, "blocked"))

    def test_page_without_price_data_is_reported_as_no_data(self):
        out, diag = self._run(("a", _fake(200, "<html>nothing here</html>")))
        self.assertEqual((out, diag["reason"]), ({}, "no_data"))

    def test_missing_packages_are_reported(self):
        out, diag = self._run(("a", _missing), ("b", _missing))
        self.assertEqual((out, diag["reason"]), ({}, "not_installed"))

    def test_build_rate_map_passes_the_reason_and_still_returns_the_baseline(self):
        diag = {}
        with mock.patch.object(fetchers, "BACKENDS", (("a", _fake(429)),)), mock.patch("time.sleep"):
            rate_map = build_rate_map(timeout_ms=10_000, diag=diag)
        self.assertEqual(rate_map["source"], "baseline_only")
        self.assertEqual(diag["reason"], "blocked")
        self.assertTrue(rate_map["by_city"])


class BackendFallbackTest(ScrapeReasonTest):
    def test_a_refused_backend_hands_over_to_the_next_one(self):
        out, diag = self._run(("curl_cffi", _fake(403)), ("browser", _fake(200, _page("el-maadi", 61000))))
        self.assertEqual(out["Maadi"], 61000.0)
        self.assertEqual(diag["backend"], "browser")
        self.assertEqual(diag["backends_tried"], ["curl_cffi", "browser"])

    def test_a_missing_backend_is_skipped(self):
        out, diag = self._run(("curl_cffi", _missing), ("cloudscraper", _fake(200, _page("el-maadi", 61000))))
        self.assertEqual((out["Maadi"], diag["backends_tried"]), (61000.0, ["cloudscraper"]))

    def test_a_backend_error_hands_over_to_the_next_one(self):
        def boom():
            return types.SimpleNamespace(get=lambda url, timeout: (_ for _ in ()).throw(OSError("tls")), close=lambda: None)
        out, diag = self._run(("curl_cffi", boom), ("browser", _fake(200, _page("el-maadi", 61000))))
        self.assertEqual(out["Maadi"], 61000.0)

    def test_when_every_backend_refuses_the_run_finishes_on_the_baseline(self):
        # No truncation: every district is attempted, each re-arming the exhausted chain.
        last = _fake(403)
        out, diag = self._run(("a", _fake(403)), ("b", last))
        self.assertEqual((out, diag["reason"]), ({}, "blocked"))
        self.assertEqual(len(last.calls), len(DISTRICT_PATHS))

    def test_a_refused_first_district_does_not_truncate_the_run(self):
        # Zamalek is district #1; when the WAF refuses it the chain is re-armed and the other 27 still scrape.
        out, diag = self._run(("a", _refuses_then_serves(fail_first=1)))
        self.assertEqual(len(out), len(DISTRICT_PATHS) - 1)
        self.assertNotIn("Zamalek", out)

    def test_all_network_errors_are_reported_as_network(self):
        def boom():
            return types.SimpleNamespace(get=lambda url, timeout: (_ for _ in ()).throw(OSError("down")), close=lambda: None)
        out, diag = self._run(("a", boom))
        self.assertEqual((out, diag["reason"]), ({}, "network"))

    def test_real_backend_list_is_strongest_first(self):
        self.assertEqual([n for n, _ in fetchers.BACKENDS], ["curl_cffi", "cloudscraper", "browser"])


class BrowserStatusTest(SimpleTestCase):
    """The Chromium backend turns the page it sees into a status: data → 200, WAF challenge → 403."""

    def _get(self, html):
        f = fetchers._BrowserFetcher.__new__(fetchers._BrowserFetcher)
        page = mock.Mock()
        page.goto.return_value = types.SimpleNamespace(status=403)
        page.content.return_value = html
        f._page = page
        return f.get("https://x", timeout=2).status_code

    def test_statuses(self):
        self.assertEqual(self._get("<script>self.__next_f.push([1,\"x\"])</script>"), 200)
        self.assertEqual(self._get("<title>Just a moment...</title>"), 403)

    def test_aws_waf_challenge_is_reported_as_a_block(self):
        self.assertEqual(self._get("<script>window.awsWafCookieDomainList=[];var gokuProps={};</script>"), 403)

    def test_the_browser_waits_out_a_challenge_that_clears(self):
        f = fetchers._BrowserFetcher.__new__(fetchers._BrowserFetcher)
        page = mock.Mock()
        page.goto.return_value = types.SimpleNamespace(status=202)
        page.content.side_effect = ["<script src='/awsWafCookieDomainList/challenge.js'></script>", _page("el-maadi", 61000)]
        f._page = page
        self.assertEqual(f.get("https://x", timeout=2).status_code, 200)
        self.assertGreaterEqual(page.wait_for_timeout.call_count, 1)

    def test_an_empty_content_race_never_ends_the_wait(self):
        # content() raising mid-navigation yields ""; settling on it would leak the challenge's 202 as success.
        f = fetchers._BrowserFetcher.__new__(fetchers._BrowserFetcher)
        page = mock.Mock()
        page.goto.return_value = types.SimpleNamespace(status=202)
        page.content.side_effect = [Exception("navigation interrupted"), "<script>window.awsWafCookieDomainList=[]</script>", _page("al-zamalek", 95000)]
        f._page = page
        self.assertEqual(f.get("https://x", timeout=3).status_code, 200)
        self.assertGreaterEqual(page.wait_for_timeout.call_count, 2)


class WafChallengeTest(ScrapeReasonTest):
    """Aqarmap's AWS WAF answers the challenge with HTTP 202 + x-amzn-waf-action and the CAPTCHA with 405."""

    def _session(self, status, headers):
        session = mock.Mock()
        session.get.return_value = types.SimpleNamespace(status_code=status, text="", headers=headers)
        return fetchers._SessionFetcher(session, {})

    def test_waf_202_with_the_action_header_is_reported_as_a_block(self):
        resp = self._session(202, {"x-amzn-waf-action": "challenge"}).get("https://x", 10)
        self.assertEqual(resp.status_code, 403)

    def test_a_plain_202_without_the_header_is_left_alone(self):
        self.assertEqual(self._session(202, {}).get("https://x", 10).status_code, 202)

    def test_a_bare_202_is_blocked_just_like_a_marked_one(self):
        # A district page is always HTTP 200, so the WAF's bare 202 (no header, no markers) is a block too.
        out, diag = self._run(("a", _fake(202)))
        self.assertEqual((out, diag["reason"]), ({}, "blocked"))

    def test_a_bare_202_hands_over_to_the_next_backend(self):
        out, diag = self._run(("curl_cffi", _fake(202)), ("browser", _fake(200, _page("el-maadi", 61000))))
        self.assertEqual(out["Maadi"], 61000.0)

    def test_waf_202_with_page_markers_hands_over_to_the_next_backend(self):
        aws = "<script>window.awsWafCookieDomainList=[];var gokuProps={};</script>"
        out, diag = self._run(("curl_cffi", _fake(202, aws)), ("browser", _fake(200, _page("el-maadi", 61000))))
        self.assertEqual(out["Maadi"], 61000.0)
        self.assertEqual(diag["backends_tried"], ["curl_cffi", "browser"])

    def test_405_captcha_is_reported_as_blocked(self):
        out, diag = self._run(("a", _fake(405)))
        self.assertEqual((out, diag["reason"]), ({}, "blocked"))


class ScrapeEndpointTest(TestCase):
    """The real Settings endpoint (logged-in admin, real POST) reports which way the scrape went."""

    def setUp(self):
        from core.authentication.services import AuthWorkflowService
        admin = get_user_model().objects.create_user("scrape-admin", "a@example.com", "x-Pass-123")
        profile = AuthWorkflowService.get_profile(admin)
        profile.is_sysadmin = True
        profile.save(update_fields=["is_sysadmin"])
        self.client.force_login(admin)

    def _post(self, *backends):
        with mock.patch.object(fetchers, "BACKENDS", backends), mock.patch("time.sleep"):
            r = self.client.post("/api/settings/scrape-property-rates/", data="{}", content_type="application/json")
        self.assertEqual(r.status_code, 200)
        return r.json()

    def test_refused_everywhere_answers_blocked_with_the_baseline(self):
        body = self._post(("a", _fake(403)), ("b", _fake(503)))
        self.assertEqual((body["ok"], body["source"], body["reason"]), (True, "baseline_only", "blocked"))

    def test_the_browser_fallback_brings_live_rates(self):
        body = self._post(("curl_cffi", _fake(403)), ("browser", _fake(200, _page("el-maadi", 61000))))
        self.assertEqual((body["source"], body["reason"]), ("aqarmap_live+baseline", ""))
        self.assertIn('"Maadi": 61000.0', body["rate_map_json"])
