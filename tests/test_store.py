from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import func, select

from database.create_tables import create_tables
from database.db import get_engine
from database.tables import news_articles
from rag.search import search_similar
from rag.store import store_articles

NOW = datetime(2026, 12, 25, tzinfo=UTC)


@pytest.fixture(autouse=True)
def tables(sqlite_database):
    create_tables()


def article(number, published_at=NOW):
    return {
        "title": f"기사 {number}",
        "source": "예시경제",
        "link": f"https://news.example.com/{number}",
        "published_at": published_at,
    }


def embed(texts):
    return [[1.0, float(len(text)), 0.5] for text in texts]


def search(company="가나전자"):
    return search_similar([1.0, 4.0, 0.5], company, now=NOW)


def row_count():
    with get_engine().connect() as connection:
        return connection.scalar(select(func.count()).select_from(news_articles))


def test_repeated_analysis_stores_each_article_once():
    embedded = []

    def counting_embed(texts):
        embedded.extend(texts)
        return embed(texts)

    articles = [article(number) for number in range(10)]
    saved = [store_articles("가나전자", articles, counting_embed) for _ in range(3)]
    assert saved == [10, 0, 0]
    assert row_count() == len(embedded) == 10
    results = search()
    assert len({item["link"] for item in results}) == len(results) == 5


def test_duplicate_links_in_one_batch():
    assert store_articles("가나전자", [article(1), article(1)], embed) == 1


def test_company_is_trimmed_and_separated():
    store_articles(" 가나전자 ", [article(1)], embed)
    store_articles("다라전자", [article(1)], embed)
    assert row_count() == 2
    assert len(search()) == 1


def test_articles_older_than_30_days_are_skipped():
    store_articles("가나전자", [article(1, NOW - timedelta(days=31)), article(2)], embed)
    assert [item["title"] for item in search()] == ["기사 2"]


def test_articles_published_after_search_time_are_skipped():
    articles = [article(1, NOW + timedelta(days=7)), article(2, NOW + timedelta(seconds=1)), article(3, NOW)]
    store_articles("가나전자", articles, embed)
    assert [item["title"] for item in search()] == ["기사 3"]


def test_undated_article_uses_fetch_time():
    store_articles("가나전자", [article(1, None)], embed, now=NOW)
    assert search()[0]["published_at"] is None
    assert search_similar([1.0, 4.0, 0.5], "가나전자", now=NOW + timedelta(days=31)) == []


def test_undated_article_is_kept_when_fetch_time_is_rounded_up():
    store_articles("가나전자", [article(1, None)], embed, now=NOW + timedelta(milliseconds=500))
    assert len(search()) == 1


def test_models_do_not_mix(monkeypatch):
    monkeypatch.setenv("EMBEDDING_MODEL", "model-a")
    store_articles("가나전자", [article(1)], embed)
    monkeypatch.setenv("EMBEDDING_MODEL", "model-b")
    assert search() == []
    store_articles("가나전자", [article(1)], embed)
    assert len(search()) == 1


def test_published_at_round_trip():
    store_articles("가나전자", [article(1)], embed)
    assert search()[0] == article(1)
