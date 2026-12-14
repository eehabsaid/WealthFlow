"""Aqarmap diagnostics: the WAF challenge answers and the real Settings endpoint (every backend is faked)."""

import types
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase

from core.services.fixed_assets.aqarmap_scraper import fetchers
from core.tests.fixed_assets.aqarmap_diag_support import ScrapeRunMixin, _fake, _page


class WafChallengeTest(ScrapeRunMixin, SimpleTestCase):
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
