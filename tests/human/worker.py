"""One browser process of the human journey. Started by journey.py, one per shard of screen sizes.

Workers only visit and read pages (no records are created here), so several can run at once
against the same disposable database. Results go to a JSON file that the parent merges.
"""

import argparse
import json
import os

from playwright.sync_api import sync_playwright

from tests.human.session import Session
from tests.human.sweep import sweep_pages


class _Recorder:
    """Stands in for the reporter inside a worker: it keeps the steps for the parent to merge."""

    def __init__(self):
        self.steps = []

    def add_step(self, name, page_name, status="PASS", details="", screenshot_path=None, duration_ms=0):
        self.steps.append({"label": name, "status": status, "details": details, "screenshot": screenshot_path})


class _Shots:
    def __init__(self, folder, worker):
        self.folder, self.worker, self.count = folder, worker, 0

    def capture(self, page, page_name="page", tab_name="tab", modal_name="none", action="view", status="ok"):
        self.count += 1
        safe = "".join(c if c.isalnum() else "_" for c in tab_name)[:60]
        path = os.path.join(self.folder, f"human_w{self.worker}_{self.count:04d}_{safe}_{status}.png")
        try:
            page.screenshot(path=path)
            return path
        except Exception:
            return None


def run(args):
    recorder = _Recorder()
    shots = _Shots(args.shots, args.worker)
    credentials = (args.user, os.environ["HUMAN_PASSWORD"])
    viewports = {name: (w, h, touch) for name, w, h, touch in json.loads(args.viewports)}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not args.headed)
        try:
            for name, (width, height, touch) in viewports.items():
                session = Session(browser, args.base, credentials, recorder, shots, (width, height), mobile=touch)
                for lang in args.langs.split(","):
                    session.human.language(lang)
                    session.lang = lang
                    for theme in args.themes.split(","):
                        session.human.theme(theme)
                        print(f"  [HUMAN] {name} {lang} {theme}", flush=True)
                        sweep_pages(session, f"{name} {lang} {theme}", deep=False)
                session.human.language("en")
                session.close()
        finally:
            browser.close()
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump({"steps": recorder.steps}, fh, ensure_ascii=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True)
    parser.add_argument("--user", required=True)
    parser.add_argument("--viewports", required=True, help="JSON list of [name, width, height, touch]")
    parser.add_argument("--langs", required=True)
    parser.add_argument("--themes", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--shots", required=True)
    parser.add_argument("--worker", type=int, default=0)
    parser.add_argument("--headed", action="store_true")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
