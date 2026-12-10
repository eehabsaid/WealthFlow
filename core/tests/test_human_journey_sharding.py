"""How the human journey splits screen sizes between parallel browsers."""

import os
from unittest import mock

from django.test import SimpleTestCase

from tests.human.journey import _shards, _workers


class HumanJourneyShardingTests(SimpleTestCase):
    def test_every_screen_size_lands_in_exactly_one_shard(self):
        names = ["a", "b", "c", "d", "e", "f", "g"]
        for count in range(1, 9):
            shards = _shards(names, count)
            self.assertEqual(sorted(sum(shards, [])), sorted(names))
            self.assertTrue(all(shards))

    def test_no_more_browsers_than_screen_sizes(self):
        with mock.patch.dict(os.environ, {"WEALTHFLOW_HUMAN_WORKERS": "9"}):
            self.assertEqual(_workers(3), 3)

    def test_explicit_worker_count_is_respected(self):
        with mock.patch.dict(os.environ, {"WEALTHFLOW_HUMAN_WORKERS": "2"}):
            self.assertEqual(_workers(7), 2)

    def test_default_follows_the_cores_between_two_and_four(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("WEALTHFLOW_HUMAN_WORKERS", None)
            with mock.patch("os.cpu_count", return_value=24):
                self.assertEqual(_workers(7), 4)
            with mock.patch("os.cpu_count", return_value=2):
                self.assertEqual(_workers(7), 2)
            with mock.patch("os.cpu_count", return_value=1):
                self.assertEqual(_workers(7), 2)

    def test_journey_part_selects_what_runs(self):
        from tests.human import journey
        calls = []
        with mock.patch.object(journey, "create_tester", return_value=("u", "p")), \
                mock.patch.object(journey, "_deep_walk_and_crud", side_effect=lambda *a: calls.append("main")), \
                mock.patch.object(journey, "_run_workers", side_effect=lambda *a: calls.append("viewports")):
            for part, expected in (("main", ["main"]), ("viewports", ["viewports"]), ("all", ["main", "viewports"])):
                calls.clear()
                with mock.patch.dict(os.environ, {"WEALTHFLOW_HUMAN_PART": part}):
                    journey.test_human_journey(None, None, None)
                self.assertEqual(calls, expected)
