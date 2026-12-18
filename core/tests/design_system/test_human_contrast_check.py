"""The human E2E contrast check must read colours that the browser reports as color(srgb ...) (from color-mix)."""

import json
import re
import shutil
import subprocess

from django.test import SimpleTestCase

from tests.human.checks import _SCREEN_JS


def _run_node(expression):
    match = re.search(r"const rgb = .*?;\s*return c\.startsWith\('color\(srgb'\).*?: n; \};", _SCREEN_JS.replace("\n", " "))
    assert match, "rgb parser not found in the screen check"
    source = match.group(0).replace("\\\\", "\\")
    done = subprocess.run(["node", "-e", f"{source}\nconsole.log(JSON.stringify({expression}));"], capture_output=True, text=True, check=True)
    return json.loads(done.stdout)


class HumanContrastCheckColourParsingTests(SimpleTestCase):
    def setUp(self):
        if not shutil.which("node"):
            self.skipTest("node is not installed")

    def test_srgb_colour_function_is_scaled_to_0_255(self):
        red, green, blue = _run_node("rgb('color(srgb 1 0.819608 0.4)')")
        self.assertEqual(round(red), 255)
        self.assertEqual(round(green), 209)
        self.assertEqual(round(blue), 102)

    def test_plain_rgb_and_rgba_are_unchanged(self):
        self.assertEqual(_run_node("rgb('rgb(48, 38, 61)')"), [48, 38, 61])
        self.assertEqual(_run_node("rgb('rgba(13, 21, 48, 0.78)')"), [13, 21, 48, 0.78])
