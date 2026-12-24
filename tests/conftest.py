import pytest

from database.db import get_engine


@pytest.fixture
def sqlite_database(monkeypatch, tmp_path):
    monkeypatch.setattr("database.db.get_database_url", lambda: f"sqlite:///{tmp_path}/test.db")
    get_engine.cache_clear()
    yield
    get_engine.cache_clear()
