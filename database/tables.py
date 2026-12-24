from sqlalchemy import (
    CHAR,
    JSON,
    BigInteger,
    Column,
    DateTime,
    Integer,
    MetaData,
    String,
    Table,
    Text,
    UniqueConstraint,
)

metadata = MetaData()

# 시각은 모두 UTC. 링크가 유일 키 길이 제한을 넘을 수 있어 해시로 중복을 막는다.
news_articles = Table(
    "news_articles",
    metadata,
    Column("id", BigInteger().with_variant(Integer, "sqlite"), primary_key=True),
    Column("company", String(255), nullable=False),
    Column("model", String(255), nullable=False),
    Column("link_hash", CHAR(64), nullable=False),
    Column("title", Text, nullable=False),
    Column("source", Text, nullable=False),
    Column("link", Text, nullable=False),
    Column("published_at", DateTime),
    Column("fetched_at", DateTime, nullable=False),
    Column("embedding", JSON, nullable=False),
    UniqueConstraint("company", "model", "link_hash", name="uq_news_articles_link"),
    mysql_charset="utf8mb4",
)
