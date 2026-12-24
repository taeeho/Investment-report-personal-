from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest
import requests

from data import fetch_news as module
from data.fetch_news import NewsFetchError, fetch_news

FEED = (Path(__file__).parent / "fixtures" / "news.xml").read_bytes()
EMPTY_FEED = b'<?xml version="1.0"?><rss version="2.0"><channel><title>x</title></channel></rss>'


@pytest.fixture
def respond(monkeypatch):
    calls = []

    def install(body=FEED, status=200, error=None):
        def fake_get(url, **kwargs):
            calls.append((requests.Request("GET", url, params=kwargs.get("params")).prepare().url, kwargs))
            if error:
                raise error
            response = requests.Response()
            response.status_code = status
            response._content = body
            return response

        monkeypatch.setattr(module.requests, "get", fake_get)
        return calls

    return install


@pytest.mark.parametrize("query", ["삼성전자 실적", "S&P 500", "AT&T", "C#"])
def test_query_is_sent_unchanged(respond, query):
    calls = respond()
    fetch_news(query)
    url, kwargs = calls[0]
    assert parse_qs(urlsplit(url).query)["q"] == [query]
    assert kwargs["timeout"] == 10


def test_article_fields(respond):
    respond()
    first, second, third = fetch_news("가나전자")
    assert first == {
        "title": "가나전자, 4분기 매출 증가",
        "source": "예시경제",
        "link": "https://news.example.com/articles/1?oc=5",
        "published_at": datetime(2026, 12, 24, 23, 30, tzinfo=UTC),
    }
    assert second["title"] == "[특징주] 가나전자 A~B $5 강세 마감"
    assert third["title"] == "<속보> 가나전자 R&D 센터 착공"
    assert (third["source"], third["published_at"]) == ("", None)


def test_unsafe_links_are_dropped(respond):
    respond()
    assert all(item["link"].startswith("https://") for item in fetch_news("가나전자"))


@pytest.mark.parametrize(
    "response",
    [
        {"status": 500},
        {"error": requests.Timeout("slow")},
        {"error": requests.ConnectionError("offline")},
        {"body": b"<rss><channel><item"},
        {"body": b""},
        {"body": b"<html><body>consent</body></html>"},
    ],
)
def test_failures_raise(respond, response):
    respond(**response)
    with pytest.raises(NewsFetchError):
        fetch_news("가나전자")


def test_empty_feed_is_not_a_failure(respond):
    respond(body=EMPTY_FEED)
    assert fetch_news("가나전자") == []


def test_blank_query_sends_nothing(respond):
    calls = respond()
    assert fetch_news("  ") == []
    assert calls == []
