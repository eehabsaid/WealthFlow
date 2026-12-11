from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase

from core.services.financial_advisor import registry


class AdvisorRequestCacheTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("cache_u", password="x")

    def test_without_the_block_nothing_is_cached(self):
        calls = []
        with mock.patch.dict(registry.ADVISOR_SERVICE_PROVIDERS, {"overview": lambda o, t: calls.append(1) or {"n": len(calls)}}):
            self.assertEqual(registry.get_financial_advisor_payload("overview", self.user), {"n": 1})
            self.assertEqual(registry.get_financial_advisor_payload("overview", self.user), {"n": 2})

    def test_inside_the_block_a_payload_is_computed_once_and_returned_as_a_copy(self):
        calls = []
        with mock.patch.dict(registry.ADVISOR_SERVICE_PROVIDERS, {"overview": lambda o, t: calls.append(1) or {"list": [1]}}):
            with registry.advisor_request_cache():
                first = registry.get_financial_advisor_payload("overview", self.user)
                first["list"].append(2)  # a consumer changing its copy must not change what others see
                second = registry.get_financial_advisor_payload("overview", self.user)
            self.assertEqual(len(calls), 1)
            self.assertEqual(second, {"list": [1]})
            registry.get_financial_advisor_payload("overview", self.user)
            self.assertEqual(len(calls), 2)  # the cache ended with the block

    def test_one_net_worth_service_is_shared_inside_the_block_only(self):
        self.assertEqual(registry._shared(self.user), {})
        with registry.advisor_request_cache():
            first = registry._shared(self.user)["net_worth_service"]
            self.assertIs(first, registry._shared(self.user)["net_worth_service"])
