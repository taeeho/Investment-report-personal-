from datetime import UTC, datetime, timedelta

import numpy as np
from sqlalchemy import func, or_, select

from database.db import get_engine
from database.tables import news_articles
from utils.config import get_embedding_model

MAX_AGE = timedelta(days=30)


def _cosine_similarity(vec_a, vec_b):
    a = np.array(vec_a, dtype=np.float32)
    b = np.array(vec_b, dtype=np.float32)
    denom = (np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def search_similar(query_embedding, company, limit=5, now=None):
    newest = (now or datetime.now(UTC)).astimezone(UTC).replace(tzinfo=None)
    oldest = newest - MAX_AGE
    columns = news_articles.c
    query = select(columns.title, columns.source, columns.link, columns.published_at, columns.embedding).where(
        columns.company == company.strip(),
        columns.model == get_embedding_model(),
        func.coalesce(columns.published_at, columns.fetched_at) >= oldest,
        # 수집 시각은 MySQL DATETIME 이 초 단위로 반올림해 저장하므로 상한은 발행일에만 건다.
        or_(columns.published_at.is_(None), columns.published_at <= newest),
    )
    with get_engine().connect() as connection:
        rows = connection.execute(query).all()
    rows.sort(key=lambda row: _cosine_similarity(query_embedding, row.embedding), reverse=True)
    return [
        {
            "title": row.title,
            "source": row.source,
            "link": row.link,
            "published_at": row.published_at.replace(tzinfo=UTC) if row.published_at else None,
        }
        for row in rows[:limit]
    ]
