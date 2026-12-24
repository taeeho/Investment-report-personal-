from datetime import UTC, datetime
from hashlib import sha256

from sqlalchemy import insert, select

from database.db import get_engine
from database.tables import news_articles
from utils.config import get_embedding_model


def store_articles(company, articles, embed, now=None):
    """아직 저장되지 않은 기사만 임베딩해 저장하고, 저장한 건수를 돌려준다."""
    key = {"company": company.strip(), "model": get_embedding_model()}
    by_hash = {sha256(item["link"].encode()).hexdigest(): item for item in articles}
    engine = get_engine()
    with engine.connect() as connection:
        known = set(
            connection.scalars(
                select(news_articles.c.link_hash).filter_by(**key).where(news_articles.c.link_hash.in_(by_hash))
            )
        )
    new = {link_hash: item for link_hash, item in by_hash.items() if link_hash not in known}
    if not new:
        return 0

    embeddings = embed([item["title"] for item in new.values()])
    fetched_at = _to_utc_naive(now or datetime.now(UTC))
    rows = [
        {
            **key,
            "link_hash": link_hash,
            "title": item["title"],
            "source": item["source"],
            "link": item["link"],
            "published_at": _to_utc_naive(item["published_at"]),
            "fetched_at": fetched_at,
            "embedding": embedding,
        }
        for (link_hash, item), embedding in zip(new.items(), embeddings, strict=True)
    ]
    with engine.begin() as connection:
        connection.execute(insert(news_articles), rows)
    return len(rows)


def _to_utc_naive(value):
    return value.astimezone(UTC).replace(tzinfo=None) if value else None
