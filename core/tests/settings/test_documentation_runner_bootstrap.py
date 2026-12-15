"""The Settings > Documentation runners launch the generator in a subprocess.

Regression test for the 2026-12-15 failure: the runners start the
DocumentationGenerator with `python -c`; without DJANGO_SETTINGS_MODULE +
django.setup() the import chain reaches ai.models and raises
AppRegistryNotReady, so generation died within a second.
"""

import os
import subprocess
import sys
from unittest import mock

from django.test import SimpleTestCase, TestCase

from core.models import DocumentationExecution
from core.views.settings.documentation.documentation_constants import (
    BASE_DIR,
    CANCEL_FILE,
    generator_bootstrap_code,
)
from core.views.settings.documentation.documentation_runner import (
    run_documentation_generation_only,
)
from core.views.settings.documentation.documentation_permutations_runner import (
    run_documentation_permutations,
)


class GeneratorBootstrapTest(SimpleTestCase):
    def test_the_bootstrap_sets_the_settings_module_and_loads_apps(self):
        code = generator_bootstrap_code()
        self.assertIn("DJANGO_SETTINGS_MODULE", code)
        self.assertIn("wealthflow.settings", code)
        self.assertIn("django.setup()", code)

    def test_a_subprocess_with_the_bootstrap_can_import_the_generator(self):
        # The exact failure mode from the logs: importing the generator
        # without Django loaded raises AppRegistryNotReady.
        code = generator_bootstrap_code() + (
            "from ai.doc_engine.document_generator import DocumentationGenerator; "
            "print('IMPORT-OK')"
        )
        result = subprocess.run(
            [sys.executable, "-c", code],
            cwd=BASE_DIR, capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("IMPORT-OK", result.stdout)
        self.assertNotIn("AppRegistryNotReady", result.stderr)


class _FakeProc:
    pid = 4242
    returncode = 0

    def poll(self):
        return 0


class _RunnerTestCase(TestCase):
    def setUp(self):
        self.execution = DocumentationExecution.objects.create(
            language="en", theme="dark",
            device_category="desktop", device_type="current",
        )
        if os.path.exists(CANCEL_FILE):
            os.remove(CANCEL_FILE)


class GenerationOnlyRunnerTest(_RunnerTestCase):
    def _captured_command(self, doc_type="all"):
        captured = []
        fake_run = lambda cmd, **kwargs: captured.append(cmd) or mock.Mock(returncode=0)  # noqa: E731
        with mock.patch(
            "core.views.settings.documentation.documentation_runner.subprocess.run",
            fake_run,
        ), mock.patch(
            "core.views.settings.documentation.documentation_runner.read_json_file",
            return_value={},
        ), mock.patch(
            "core.views.settings.documentation.documentation_runner.write_json_file",
        ):
            run_documentation_generation_only(self.execution.id, doc_type)
        self.assertEqual(len(captured), 1)
        return captured[0]

    def test_the_command_bootstraps_django_before_importing_the_generator(self):
        cmd = self._captured_command("all")
        self.assertEqual(cmd[1], "-c")
        code = cmd[2]
        self.assertIn("DJANGO_SETTINGS_MODULE", code)
        self.assertIn("wealthflow.settings", code)
        self.assertIn("django.setup()", code)
        self.assertIn("DocumentationGenerator().generate_all('all')", code)
        # Bootstrap must come before the ai.* import, in one line of code.
        self.assertLess(code.index("django.setup()"), code.index("from ai.doc_engine"))

    def test_the_log_lines_use_real_newlines_not_literal_backslash_n(self):
        self._captured_command("user")
        execution = DocumentationExecution.objects.get(id=self.execution.id)
        log_path = os.path.join(
            BASE_DIR, "docs", "generated", "logs",
            f"{execution.started_at.strftime('%Y-%m-%d_%H-%M-%S')}_{execution.id}.log",
        )
        with open(log_path, encoding="utf-8") as handle:
            content = handle.read()
        self.assertIn("\n[System] Running Document Generator...\n", content)
        self.assertNotIn("\\n[System]", content)


class PermutationsRunnerTest(_RunnerTestCase):
    def test_the_doc_generator_step_is_bootstrapped(self):
        commands = []
        fake_popen = lambda cmd, **kwargs: commands.append(cmd) or _FakeProc()  # noqa: E731
        with mock.patch(
            "core.views.settings.documentation.documentation_permutations_runner.subprocess.Popen",
            fake_popen,
        ), mock.patch(
            "core.views.settings.documentation.documentation_permutations_runner.subprocess.check_output",
            return_value="deadbeef",
        ), mock.patch(
            "core.views.settings.documentation.documentation_permutations_runner.read_json_file",
            return_value={},
        ), mock.patch(
            "core.views.settings.documentation.documentation_permutations_runner.write_json_file",
        ):
            run_documentation_permutations(
                ["en"], ["dark"], ["current"], self.execution.id, "BOTH",
            )
        self.assertEqual(len(commands), 2)  # screenshot capture + document generator
        doc_cmd = commands[1]
        self.assertEqual(doc_cmd[1], "-c")
        code = doc_cmd[2]
        self.assertIn("DJANGO_SETTINGS_MODULE", code)
        self.assertIn("wealthflow.settings", code)
        self.assertIn("django.setup()", code)
        self.assertIn("DocumentationGenerator().generate_all('all')", code)
        self.assertLess(code.index("django.setup()"), code.index("from ai.doc_engine"))