import pytest

from utils.config import get_database_url


@pytest.fixture(autouse=True)
def db_env(monkeypatch):
    for key, value in {
        "DB_USER": "tester",
        "DB_HOST": "db.local",
        "DB_PORT": "3307",
        "DB_NAME": "reports",
    }.items():
        monkeypatch.setenv(key, value)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("p%40ss%2Fw", "p@ss/w"),
        ("p@ss/w", "p@ss/w"),
        ("a%25b", "a%b"),
        ("", ""),
    ],
)
def test_password_keeps_host_intact(monkeypatch, raw, expected):
    monkeypatch.setenv("DB_PASSWORD", raw)
    url = get_database_url()
    assert (url.password or "") == expected
    assert (url.host, url.port, url.database) == ("db.local", 3307, "reports")


def test_password_is_hidden_when_printed(monkeypatch):
    monkeypatch.setenv("DB_PASSWORD", "p@ss/w")
    assert "p@ss/w" not in str(get_database_url())
