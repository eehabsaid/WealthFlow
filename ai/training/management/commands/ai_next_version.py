"""Train the next WealthFlow model version:   python manage.py ai_next_version

collect (save judged runs, chats and dev-agent task logs) -> review (you approve) -> train (continues from the model in Settings,
registers qwen3.8:27b-wealthflow-vN; nothing is overwritten or switched). Test it with --stages evaluate (takes hours).
approve-checked approves the dev-agent code changes whose checks passed. --redo 3 trains version 3 again (the earlier one is kept as -previous).
Settings of the training itself: ai/training/profiles/next.json."""

from __future__ import annotations

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from ai.training.services import pipeline, versions

STAGES = ("collect", "approve-checked", "review", "train", "evaluate")


class Command(BaseCommand):
    help = "Train the next WealthFlow model version from your approved examples."

    def add_arguments(self, parser):
        parser.add_argument("--stages", default="collect,review,train", help="any of: " + ",".join(STAGES))
        parser.add_argument("--redo", dest="again", type=int, default=0, help="train stage: train this version again")
        parser.add_argument("--user", default="", help="whose chats are collected (default: the first sysadmin)")
        parser.add_argument("--dry-run", action="store_true", help="train stage: checks only, no training")
        parser.add_argument("--fresh", action="store_true", help="train again even if a finished run is waiting")

    def handle(self, *args, **options):
        stages = [name.strip() for name in options["stages"].split(",") if name.strip()]
        if unknown := sorted(set(stages) - set(STAGES)):
            raise CommandError(f"unknown stage(s): {', '.join(unknown)}")
        settings = versions.load_settings()
        folder, log = versions.version_dir(settings), self.stdout.write
        try:
            user = pipeline.pick_user(options["user"])
            if "collect" in stages:
                versions.collect(user, folder, log)
            if "approve-checked" in stages:
                versions.approve_checked(folder, log)
            if "review" in stages:
                versions.review(folder, log=log)
            if "train" in stages and options["again"]:
                versions.train_again(settings, options["again"], dry_run=options["dry_run"], fresh=options["fresh"], log=log)
            elif "train" in stages:
                versions.train_next(settings, dry_run=options["dry_run"], fresh=options["fresh"], log=log)
            if "evaluate" in stages:
                versions.evaluate_newest(settings, user, log=log)
        except get_user_model().DoesNotExist:
            raise CommandError("unknown user") from None
        except (LookupError, ValueError, FileNotFoundError, RuntimeError) as exc:
            raise CommandError(str(exc)) from None
