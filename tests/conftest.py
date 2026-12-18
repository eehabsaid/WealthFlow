"""Browser/E2E test sessions never start on the development database (db.sqlite3)."""

import pytest

from wealthflow.db_guard import UnsafeDatabaseError, configured_database_name, assert_not_dev_database


def pytest_sessionstart(session):
    try:
        assert_not_dev_database(configured_database_name(), "The pytest E2E session")
    except UnsafeDatabaseError as error:
        raise pytest.UsageError(str(error)) from error
