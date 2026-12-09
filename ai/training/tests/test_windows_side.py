"""WSL helpers, pre-run checks and the Ollama registration, with subprocess faked (this sandbox is Linux without WSL/Ollama)."""


import os
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase

from ai.training.services import config, preflight, wsl
from ai.training.services.versions.runs import SETTINGS_PATH


def cfg(**over):
    return config.load(SETTINGS_PATH, **over)


class WslHelpersTest(SimpleTestCase):
    def test_paths_both_ways(self):
        self.assertEqual(wsl.to_wsl_path(r"D:\AI-Models\training\Qwen3.8-27B"), "/mnt/d/AI-Models/training/Qwen3.8-27B")
        self.assertEqual(wsl.to_wsl_path("/home/x"), "/home/x")
        self.assertEqual(wsl.from_wsl_path("/mnt/d/AI-Models/work/out/m.gguf"), r"D:\AI-Models\work\out\m.gguf")

    def test_utf16_output_of_wsl_is_decoded(self):
        self.assertEqual(wsl.decode("Ubuntu\r\n".encode("utf-16-le")).strip(), "Ubuntu")
        self.assertEqual(wsl.decode(b"plain"), "plain")

    def test_distros_and_command_line(self):
        raw = SimpleNamespace(stdout="Ubuntu\r\ndocker-desktop\r\n".encode("utf-16-le"), stderr=b"", returncode=0)
        with patch("ai.training.services.wsl.subprocess.run", return_value=raw) as run:
            self.assertEqual(wsl.distros(), ["Ubuntu", "docker-desktop"])
            wsl.capture(cfg(wsl_distro="Ubuntu"), "echo hi")
        self.assertEqual(run.call_args.args[0], ["wsl.exe", "-d", "Ubuntu", "--", "bash", "-ls"])
        self.assertEqual(run.call_args.kwargs["input"], b"echo hi\n")

    def test_dollar_variables_reach_bash_untouched_because_the_script_goes_through_stdin(self):
        script = "awk '/MemTotal/ {print int($2/1048576)}' /proc/meminfo; for t in gcc; do command -v $t; done"
        done = SimpleNamespace(stdout=b"", stderr=b"", returncode=0)
        with patch("ai.training.services.wsl.subprocess.run", return_value=done) as run:
            wsl.capture(cfg(), script)
        self.assertNotIn("$2", " ".join(run.call_args.args[0]))
        self.assertIn(b"$2/1048576", run.call_args.kwargs["input"])
        self.assertIn(b"command -v $t", run.call_args.kwargs["input"])


class WslNoAnswerTest(SimpleTestCase):
    def test_a_hanging_wsl_is_not_a_crash(self):
        import subprocess
        hang = subprocess.TimeoutExpired(["wsl.exe"], 20)
        with patch("ai.training.services.wsl.subprocess.run", side_effect=hang):
            self.assertEqual(wsl.distros(), [])
            self.assertEqual(wsl.capture(cfg(), "x", 5)[0], 124)

    def test_wsl_that_cannot_start_is_not_a_crash(self):
        with patch("ai.training.services.wsl.subprocess.run", side_effect=OSError("no such file")):
            self.assertEqual(wsl.distros(), [])

    def test_the_preflight_then_says_what_to_install_and_never_waits_for_a_key(self):
        with patch.object(wsl, "available", return_value=True), patch.object(wsl, "distros", return_value=[]):
            (check,) = preflight.wsl_checks(cfg())
        self.assertFalse(check.ok)
        self.assertIn("wsl --install -d Ubuntu", check.fix)
        done = SimpleNamespace(stdout=b"", stderr=b"", returncode=0)
        with patch("ai.training.services.wsl.subprocess.run", return_value=done) as run:
            wsl.distros()
        self.assertEqual(run.call_args.kwargs["input"], b"")   # nothing can wait for the keyboard


class WslConfigTest(SimpleTestCase):
    def run_fix(self, existing):
        path = os.path.join(tempfile.mkdtemp(), ".wslconfig")
        if existing is not None:
            open(path, "w").write(existing)
        with patch.object(preflight, "wslconfig_path", return_value=path):
            changed = preflight.set_wsl_memory(cfg(wsl_memory_gb=52))
        return changed, open(path).read() if os.path.exists(path) else None

    def test_creates_the_file_when_missing(self):
        self.assertEqual(self.run_fix(None), (True, "[wsl2]\nmemory=52GB\n"))

    def test_inserts_into_an_existing_wsl2_section_and_keeps_other_lines(self):
        changed, text = self.run_fix("[wsl2]\nprocessors=8\n")
        self.assertTrue(changed)
        self.assertEqual(text, "[wsl2]\nmemory=52GB\nprocessors=8\n")

    def test_a_memory_value_you_set_yourself_is_never_touched(self):
        self.assertEqual(self.run_fix("[wsl2]\nmemory = 40GB\n"), (False, "[wsl2]\nmemory = 40GB\n"))


class ConfigTest(SimpleTestCase):
    def test_shipped_config_loads_and_overrides_win(self):
        self.assertEqual(cfg().base_model_dir, r"D:\AI-Models\training\Qwen3.8-27B")
        self.assertEqual(cfg(min_traces=3).min_traces, 3)

    def test_a_missing_key_is_named(self):
        path = os.path.join(tempfile.mkdtemp(), "c.json")
        open(path, "w").write("{}")
        with self.assertRaisesRegex(ValueError, "missing: .*base_model_dir"):
            config.load(path)


class PreflightTest(SimpleTestCase):
    def folder(self, shards=True):
        d = tempfile.mkdtemp()
        open(os.path.join(d, "config.json"), "w").write("{}")
        if shards:
            open(os.path.join(d, "model-00001.safetensors"), "w").write("x")
        return d

    def test_base_checks_name_each_problem(self):
        c = cfg(base_model_dir=self.folder(False), work_dir=tempfile.mkdtemp(), min_free_gb=10 ** 9)
        with patch.object(preflight, "_ollama_has", return_value=False):
            bad = {x.name for x in preflight.failed(preflight.base_checks(c, 2, "m"))}
        self.assertEqual(bad, {"validated examples", "base model files", "free disk", "Ollama model"})

    def test_base_checks_pass_when_ready(self):
        c = cfg(base_model_dir=self.folder(), work_dir=tempfile.mkdtemp(), min_free_gb=0, min_traces=1)
        with patch.object(preflight, "_ollama_has", return_value=True):
            self.assertEqual(preflight.failed(preflight.base_checks(c, 5, "m")), [])

    def test_no_wsl_gives_the_install_command(self):
        with patch.object(wsl, "available", return_value=False):
            checks = preflight.wsl_checks(cfg())
        self.assertIn("wsl --install", checks[0].fix)

    def test_wsl_checks_gpu_tools_memory(self):
        answers = iter([(0, "GPU 0: NVIDIA GeForce RTX 5090 Laptop GPU"), (0, "cmake"), (0, "32")])
        with patch.object(wsl, "available", return_value=True), patch.object(wsl, "distros", return_value=["Ubuntu"]), \
                patch.object(wsl, "capture", side_effect=lambda *a, **k: next(answers)):
            gpu, tools, memory = preflight.wsl_checks(cfg(wsl_memory_gb=52))
        self.assertTrue(gpu.ok)
        self.assertFalse(tools.ok)
        self.assertIn("apt-get install", tools.fix)
        self.assertFalse(memory.ok)
        self.assertIn("memory=52GB", memory.fix)
