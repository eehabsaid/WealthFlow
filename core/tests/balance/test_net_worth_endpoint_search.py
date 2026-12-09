"""The assistant finds the net worth figures by searching the app's screens for "net worth"."""

from django.test import SimpleTestCase

from ai.services.screen_data import catalog

PATH = "/api/financial-advisor/wealth-growth-forecast/"


class NetWorthEndpointSearchTest(SimpleTestCase):
    def test_searching_net_worth_finds_the_endpoint_that_holds_it(self):
        found = {match["path"]: match for match in catalog.search("net worth")["matches"]}
        self.assertIn(PATH, found)
        self.assertIn("Net worth today (current_net_worth)", found[PATH]["what"])
