"""Read-only look at the disposable test database, to confirm what the screen claims."""

import os
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def db_path():
    name = os.environ.get("WEALTHFLOW_DB_NAME", "")
    if not name or os.path.basename(name) == "db.sqlite3":
        raise RuntimeError("The human journey writes data: run it through scripts/run_full_e2e.py (disposable copy only).")
    return os.path.join(ROOT, name)


def rows(sql, params=()):
    con = sqlite3.connect(f"file:{db_path()}?mode=ro", uri=True, timeout=20)
    try:
        return con.execute(sql, params).fetchall()
    finally:
        con.close()


def scalar(sql, params=()):
    found = rows(sql, params)
    return found[0][0] if found else None
