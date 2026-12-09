"""Ask the model questions built from your data and keep only the proven answers:   python manage.py ai_training

It builds questions from the live data, asks the configured model, judges every run with code, and writes three files to
ai/training/output/: agent_traces.jsonl (only proven traces), agent_runs.xlsx (every run) and report.txt (kept / dropped and why).
It does not train: `python manage.py ai_next_version` collects the proven answers and trains the next version.
Safe to stop and start again. Optional: --user NAME, --limit N, --seed N, --fresh, --out FOLDER, --category overview,cash_flow,
--stages collect,rejudge (rejudge: judge the saved runs again without asking the model)."""

from __future__ import annotations

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from ai.training.services import pipeline, runner
from ai.training.services.taxonomy import TITLES

STAGES = ("collect", "rejudge")


class Command(BaseCommand):
    help = "Ask, judge and export Agent-mode training traces."

    def add_arguments(self, parser):
        parser.add_argument("--user", default="", help="whose data the questions use (default: the first sysadmin)")
        parser.add_argument("--limit", type=int, default=0, help="ask only this many questions (default: all)")
        parser.add_argument("--category", default="", help="ask only these categories, e.g. overview,cash_flow")
        parser.add_argument("--seed", type=int, default=None, help="repeatable sample when --limit is used")
        parser.add_argument("--fresh", action="store_true", help="ask everything again, even questions already proven")
        parser.add_argument("--attempts", type=int, default=runner.ATTEMPTS, help="times each question is asked (the repeat check needs 2)")
        parser.add_argument("--out", default=pipeline.OUTPUT_DIR, help="folder for the output files")
        parser.add_argument("--stages", default="collect", help="any of: " + ",".join(STAGES))

    def handle(self, *args, **options):
        stages = tuple(name.strip() for name in options["stages"].split(",") if name.strip())
        if unknown := sorted(set(stages) - set(STAGES)):
            raise CommandError(f"unknown stage(s): {', '.join(unknown)} (training is: python manage.py ai_next_version)")
        try:
            user = pipeline.pick_user(options["user"])
        except (LookupError, get_user_model().DoesNotExist) as exc:   # no admin at all / unknown username
            raise CommandError(str(exc) or "unknown user") from None
        categories = tuple(name.strip() for name in options["category"].split(",") if name.strip())
        if unknown := sorted(set(categories) - set(TITLES)):
            raise CommandError(f"unknown category: {', '.join(unknown)} (known: {', '.join(TITLES)})")
        self.stdout.write(f"Using the data of: {user.username}")
        result = pipeline.run_all(user, limit=options["limit"], seed=options["seed"], fresh=options["fresh"], attempts=options["attempts"],
                                  out_dir=options["out"], log=self.stdout.write, stages=stages, categories=categories)
        self.stdout.write("\n" + result["report"])
        self.stdout.write("Files: " + ", ".join(result["paths"].values()))
