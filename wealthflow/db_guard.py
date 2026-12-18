"""One safety guard for every entry point that runs tests or generates documentation.

Rule: nothing that tests, seeds or captures may ever read-write the development database
(`db.sqlite3`). The guard never resets, restores or deletes it; it only refuses to continue.

It checks the database a process is REALLY connected to (not only the env var), because Django
may already be initialised with the development database before `WEALTHFLOW_DB_NAME` is set.
No Django import happens at module level, so scripts can use it before `django.setup()`.
"""

import hashlib
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEV_DB_NAME = "db.sqlite3"
ENV_DB = "WEALTHFLOW_DB_NAME"


class UnsafeDatabaseError(RuntimeError):
    """Raised instead of touching the development database."""


def dev_database_path(base_dir=None):
    return Path(base_dir or BASE_DIR) / DEV_DB_NAME


def _resolved(name_or_path, base_dir=None):
    path = Path(os.path.join(str(base_dir or BASE_DIR), str(name_or_path)))  # absolute names win, as in settings.py
    return Path(os.path.normcase(os.path.realpath(path)))


def is_dev_database(name_or_path, base_dir=None):
    """True when the name or path (relative to the project, absolute, or a symlink) is db.sqlite3."""
    text = str(name_or_path or "")
    if not text or text == ":memory:" or text.startswith("file:"):
        return False
    target = dev_database_path(base_dir)
    candidate = _resolved(text, base_dir)
    try:
        if candidate.exists() and target.exists():
            return os.path.samefile(candidate, target)
    except OSError:
        pass
    return candidate == _resolved(target)


def _refuse(what, path):
    raise UnsafeDatabaseError(
        f"{what} refused to run: it is connected to the development database ({path}). "
        f"Point {ENV_DB} at a disposable copy (scripts/run_full_e2e.py does this). "
        "Nothing was changed and the development database was not touched."
    )


def assert_not_dev_database(name_or_path, what, base_dir=None):
    if is_dev_database(name_or_path, base_dir):
        _refuse(what, name_or_path)


def configured_database_name(base_dir=None):
    """The file settings.py will open for the default database."""
    return str(Path(os.path.join(str(base_dir or BASE_DIR), os.environ.get(ENV_DB, DEV_DB_NAME))))


def connected_database_path():
    """The database file the default Django connection really points at."""
    from django.db import connection

    return str(connection.settings_dict["NAME"])


def assert_connected_to_disposable(what, expected=None, base_dir=None):
    """Abort unless the live connection is not the development database (and is `expected`, when given)."""
    connected = connected_database_path()
    assert_not_dev_database(connected, what, base_dir)
    if expected is not None and _resolved(connected, base_dir) != _resolved(expected, base_dir):
        raise UnsafeDatabaseError(
            f"{what} refused to run: Django is connected to {connected}, not the disposable database {expected}. "
            "Django was probably initialised before the database was switched. Nothing was changed."
        )


def disposable_database_path(what, base_dir=None):
    """For scripts that read the database file directly: the disposable file named by the env var."""
    name = os.environ.get(ENV_DB, "")
    if not name:
        raise UnsafeDatabaseError(f"{what} refused to run: {ENV_DB} is not set, so it would use {DEV_DB_NAME}.")
    assert_not_dev_database(name, what, base_dir)
    return str(Path(os.path.join(str(base_dir or BASE_DIR), name)))


def guard_script(what, base_dir=None):
    """First line of a test/E2E script that runs `django.setup()` at import time: aborts on the dev DB."""
    assert_not_dev_database(configured_database_name(base_dir), what, base_dir)
    assert_connected_to_disposable(what, base_dir=base_dir)


def fingerprint(base_dir=None):
    """SHA-256 of the development database file (None when it does not exist)."""
    path = dev_database_path(base_dir)
    if not path.exists():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


class DevDatabaseWatch:
    """Records the development database before a test run and fails loudly if it differs afterwards.

    It only reports: the file is never restored or deleted. A difference means something wrote to it
    during the run (a test, or another process such as a dev server that was open at the same time).
    """

    def __init__(self, base_dir=None):
        self.base_dir = base_dir
        self.before = fingerprint(base_dir)

    def check(self, what):
        after = fingerprint(self.base_dir)
        if after != self.before:
            raise UnsafeDatabaseError(
                f"{what} finished but the development database ({DEV_DB_NAME}) changed during the run. "
                "It was NOT restored or deleted automatically. Check `git diff --stat db.sqlite3`, "
                "close any dev server using it, and find the test that wrote to it."
            )
