"""Read-only look at the disposable test database, to confirm what the screen claims."""

import os
import sqlite3

from wealthflow.db_guard import disposable_database_path

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def db_path():
    return disposable_database_path("The human journey (it writes data: run it through scripts/run_full_e2e.py)")


def rows(sql, params=()):
    con = sqlite3.connect(f"file:{db_path()}?mode=ro", uri=True, timeout=20)
    try:
        return con.execute(sql, params).fetchall()
    finally:
        con.close()


def scalar(sql, params=()):
    found = rows(sql, params)
    return found[0][0] if found else None
