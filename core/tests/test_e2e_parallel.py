"""The parallel E2E scheduler (scripts/e2e_parallel.py): every module runs, nothing is lost when reports merge."""

import json
import os
import sys
import tempfile
from unittest import mock

from django.test import SimpleTestCase

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))

import e2e_merge  # noqa: E402
import e2e_parallel  # noqa: E402
from e2e_modules import FULL_RUN_ORDER, HUMAN_VIEWPORTS  # noqa: E402
from tests.core.download_verifier import download_path  # noqa: E402
from tests.human.journey import VIEWPORTS  # noqa: E402


class JobPlanTests(SimpleTestCase):
    def test_every_module_becomes_a_job_and_human_is_split_by_screen_size(self):
        names = [job.name for job in e2e_parallel.build_jobs("all")]
        for module in FULL_RUN_ORDER:
            if module != "human":
                self.assertIn(module, names)
        self.assertIn("human-main", names)
        self.assertEqual(sorted(n for n in names if n.startswith("human-") and n != "human-main"),
                         sorted(f"human-{v}" for v in HUMAN_VIEWPORTS))
        self.assertEqual(len(names), len(set(names)))

    def test_human_screen_sizes_match_the_journey(self):
        self.assertEqual(sorted(HUMAN_VIEWPORTS), sorted(VIEWPORTS))

    def test_one_module_is_one_job(self):
        self.assertEqual([j.name for j in e2e_parallel.build_jobs("budgets")], ["budgets"])

    def test_module_list_and_dispatch_table_agree(self):
        from e2e_module_dispatch import MODULE_DISPATCH
        self.assertEqual(sorted(FULL_RUN_ORDER), sorted(MODULE_DISPATCH))

    def test_longest_first_and_untimed_jobs_go_early(self):
        jobs = [e2e_parallel.Job(n, []) for n in ("short", "long", "brand-new")]
        with mock.patch.object(e2e_parallel, "_load_json", return_value={"short": 5, "long": 500}):
            self.assertEqual([j.name for j in e2e_parallel.order_longest_first(jobs)], ["long", "brand-new", "short"])

    def test_ports_are_distinct(self):
        ports = e2e_parallel._free_ports("127.0.0.1", 6, 20000)
        self.assertEqual(len(set(ports)), 6)


class RunnerModeTests(SimpleTestCase):
    def _plan(self, *argv):
        import run_full_e2e
        captured = {}
        with mock.patch.object(sys, "argv", ["run_full_e2e.py", *argv]), \
                mock.patch.object(run_full_e2e, "_prepare_base_database", return_value=0), \
                mock.patch.object(run_full_e2e, "run_jobs", side_effect=lambda jobs, lanes, *a: captured.update(jobs=jobs, lanes=lanes)), \
                mock.patch.object(run_full_e2e, "merge_reports", return_value=mock.Mock(failed_count=0)), \
                mock.patch.object(run_full_e2e, "print_summary"), \
                mock.patch.object(run_full_e2e, "save_history") as history:
            run_full_e2e.main()
        return captured, history

    def test_default_is_parallel(self):
        plan, history = self._plan("--headless", "--lanes=3")
        self.assertGreater(len(plan["jobs"]), 20)
        self.assertEqual(plan["lanes"], 3)
        history.assert_called_once()

    def test_parallel_flag_is_the_same_as_the_default(self):
        plan, _ = self._plan("--headless", "--parallel", "--lanes=3")
        self.assertGreater(len(plan["jobs"]), 20)

    def test_serial_is_one_job_in_one_lane_running_every_module(self):
        plan, history = self._plan("--headless", "--serial")
        self.assertEqual([j.suite_args for j in plan["jobs"]], [["--module=all", "--headless"]])
        self.assertEqual(plan["lanes"], 1)
        history.assert_not_called()


class MergeTests(SimpleTestCase):
    def _job(self, root, name, steps, code=0):
        folder = os.path.join(root, "_jobs", name)
        os.makedirs(folder)
        with open(os.path.join(folder, "report.json"), "w", encoding="utf-8") as fh:
            json.dump({"steps": steps, "pages_visited": [name], "tabs_visited": [], "modals_opened": [],
                       "cruds_executed": [], "exports_tested": []}, fh)
        return e2e_parallel.Job(name, [], exit_code=code, report_dir=folder)

    def test_steps_and_coverage_from_every_job_are_kept(self):
        step = {"name": "s", "page": "P", "status": "PASS", "details": "", "screenshot": None}
        with tempfile.TemporaryDirectory() as root:
            jobs = [self._job(root, "a", [step, step]), self._job(root, "b", [step])]
            reporter = e2e_merge.merge_reports(jobs, root, 0)
        self.assertEqual((reporter.passed_count, reporter.failed_count), (3, 0))
        self.assertEqual(reporter.pages_visited, {"a", "b"})

    def test_a_job_without_a_report_is_a_failure(self):
        with tempfile.TemporaryDirectory() as root:
            missing = e2e_parallel.Job("gone", [], exit_code=1, report_dir=os.path.join(root, "_jobs", "gone"))
            reporter = e2e_merge.merge_reports([missing], root, 0)
        self.assertEqual(reporter.failed_count, 1)

    def test_a_non_zero_exit_without_a_failed_step_is_still_a_failure(self):
        step = {"name": "s", "page": "P", "status": "PASS", "details": "", "screenshot": None}
        with tempfile.TemporaryDirectory() as root:
            reporter = e2e_merge.merge_reports([self._job(root, "x", [step], code=1)], root, 0)
        self.assertEqual(reporter.failed_count, 1)


class DownloadFolderTests(SimpleTestCase):
    def test_each_job_can_have_its_own_download_folder(self):
        with tempfile.TemporaryDirectory() as root, mock.patch.dict(os.environ, {"WEALTHFLOW_E2E_DOWNLOADS": os.path.join(root, "job")}):
            path = download_path("report.pdf")
            self.assertEqual(os.path.dirname(path), os.path.join(root, "job"))
            self.assertTrue(os.path.isdir(os.path.dirname(path)))
