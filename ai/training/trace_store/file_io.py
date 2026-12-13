"""The one file that holds every recorded Agent run (JSONL: one run per line). Reads, appends and rewrites it safely.

Safe across processes (web server writing real chats while a command runs): a lock file guards every change, a rewrite goes
through a temporary file and `os.replace`, and a half-written last line (crash) is skipped instead of breaking the reads."""

from __future__ import annotations

import json
import logging
import os
import time
from contextlib import contextmanager

logger = logging.getLogger("ai.pipeline")

ENV_PATH = "WEALTHFLOW_TRACE_STORE"
FILE_NAME = "agent_trace_store.jsonl"
LOCK_WAIT_S, LOCK_STALE_S = 20.0, 60.0
_CACHE: dict = {}


def store_path() -> str:
    """WEALTHFLOW_TRACE_STORE if set (tests use it), else ai/training/output/agent_trace_store.jsonl."""
    if os.environ.get(ENV_PATH):
        return os.environ[ENV_PATH]
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output", FILE_NAME)


@contextmanager
def locked(path: str):
    """Exclusive lock for one change of the file (works on Windows and Linux; a lock older than a minute is treated as left behind)."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    lock, started = path + ".lock", time.monotonic()
    while True:
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            break
        except (FileExistsError, PermissionError):
            try:
                if time.time() - os.path.getmtime(lock) > LOCK_STALE_S:
                    os.remove(lock)
                    continue
            except OSError:
                continue
            if time.monotonic() - started > LOCK_WAIT_S:
                raise TimeoutError(f"The trace file is locked by another process: {lock}")
            time.sleep(0.05)
    try:
        yield
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass


def read_rows(path: str | None = None) -> list[dict]:
    """Every stored run, oldest first. The parsed file is cached until its size or modified time changes."""
    path = path or store_path()
    try:
        stat = os.stat(path)
    except FileNotFoundError:
        return []
    stamp = (stat.st_mtime_ns, stat.st_size)
    cached = _CACHE.get(path)
    if cached and cached[0] == stamp:
        return cached[1]
    rows = []
    with open(path, encoding="utf-8") as fh:
        for number, line in enumerate(fh, 1):
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except ValueError:
                logger.warning("[AI-TRACE] skipped an unreadable line %s of %s", number, path)
    _CACHE[path] = (stamp, rows)
    return rows


def last_id(path: str) -> int:
    """Highest id in the file, found from the end of the file (ids only grow, so the last line holds it)."""
    try:
        with open(path, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            size, chunk, tail = fh.tell(), 1 << 16, b""
            while size > 0:
                step = min(chunk, size)
                size -= step
                fh.seek(size)
                tail = fh.read(step) + tail
                lines = [x for x in tail.splitlines() if x.strip()]
                if len(lines) > 1 or size == 0:
                    for line in reversed(lines):
                        try:
                            return int(json.loads(line)["id"])
                        except (ValueError, KeyError):
                            continue
                    if size == 0:
                        return 0
    except FileNotFoundError:
        pass
    return 0


def _dump(row: dict) -> str:
    return json.dumps(row, ensure_ascii=False) + "\n"


def append_row(row: dict, path: str | None = None) -> dict:
    """Adds one run; gives it the next id when it has none. Returns the stored row."""
    path = path or store_path()
    with locked(path):
        row = {**row, "id": row.get("id") or last_id(path) + 1}
        with open(path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(_dump(row))
    return row


def rewrite_rows(rows: list[dict], path: str | None = None) -> None:
    path = path or store_path()
    with locked(path):
        _write_all(rows, path)


def _write_all(rows: list[dict], path: str) -> None:
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(_dump(row))
    os.replace(temporary, path)


def change_rows(change, path: str | None = None):
    """Reads the current file under the lock, lets `change(rows)` return the new list, writes it back. Returns what `change` returned."""
    path = path or store_path()
    with locked(path):
        _CACHE.pop(path, None)
        rows = list(read_rows(path))
        new = change(rows)
        _write_all(new, path)
    return new


def merge_rows(incoming: list[dict], path: str | None = None, overwrite: bool = False) -> tuple[int, int]:
    """Adds `incoming` runs whose id is not in the file yet (or replaces them with `overwrite`). Returns (added, skipped). Used by the migration and restore."""
    counts = {"added": 0, "skipped": 0}

    def merge(rows):
        by_id = {r["id"]: i for i, r in enumerate(rows)}
        for row in incoming:
            if row["id"] in by_id:
                if overwrite:
                    rows[by_id[row["id"]]] = row
                    counts["added"] += 1
                else:
                    counts["skipped"] += 1
            else:
                rows.append(row)
                by_id[row["id"]] = len(rows) - 1
                counts["added"] += 1
        return sorted(rows, key=lambda r: r["id"])

    change_rows(merge, path)
    return counts["added"], counts["skipped"]
