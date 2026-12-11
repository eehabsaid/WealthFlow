from django.test import SimpleTestCase

from ai.services.context_builder_service.advisor_semantic import ADVISOR_SERVICE_DESCRIPTIONS
from ai.services.context_builder_service.constants import TOPIC_KEYWORD_MAP
from core.services.financial_advisor.registry import get_available_advisor_services


class AdvisorRoutingTests(SimpleTestCase):
    def test_every_advisor_service_is_described_for_semantic_routing(self):
        for key in get_available_advisor_services():
            self.assertIn(key, ADVISOR_SERVICE_DESCRIPTIONS, key)

    def test_commitments_calendar_is_reachable_in_all_four_languages(self):
        words = TOPIC_KEYWORD_MAP["commitments_calendar"]
        for word in ("bills", "renewals", "فواتير", "factures", "rechnungen"):
            self.assertIn(word, words)

    def test_stress_test_routes_to_risk_analysis_only(self):
        owners = [k for k, words in TOPIC_KEYWORD_MAP.items() if "stress test" in words]
        self.assertEqual(owners, ["risk_analysis"])

    def test_scenario_planner_is_described_as_life_events_not_recession(self):
        text = ADVISOR_SERVICE_DESCRIPTIONS["scenario_planner"].lower()
        self.assertIn("life event", text)
        self.assertNotIn("recession", text)
        self.assertNotIn("inflation", text)
        self.assertNotIn("recession", TOPIC_KEYWORD_MAP["scenario_planner"])

    def test_no_keyword_is_shared_between_two_services(self):
        seen = {}
        for service, words in TOPIC_KEYWORD_MAP.items():
            for word in words:
                self.assertNotIn(word, seen, f"'{word}' is in both {seen.get(word)} and {service}")
                seen[word] = service

    def test_goal_planning_has_its_own_keywords(self):
        self.assertIn("goal", TOPIC_KEYWORD_MAP["goal_planning"])
        self.assertIn("retirement", TOPIC_KEYWORD_MAP["goal_planning"])
