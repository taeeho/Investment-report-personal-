import os
from urllib.parse import unquote

from dotenv import load_dotenv
from sqlalchemy.engine import URL

load_dotenv()

DEFAULT_EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def get_env(key, default=None):
    value = os.getenv(key)
    return value if value not in (None, "") else default


def get_database_url():
    return URL.create(
        "mysql+pymysql",
        username=unquote(get_env("DB_USER", "root")),
        password=unquote(get_env("DB_PASSWORD", "")),
        host=get_env("DB_HOST", "127.0.0.1"),
        port=int(get_env("DB_PORT", "3306")),
        database=get_env("DB_NAME", "personal"),
    )


def get_embedding_model():
    return get_env("EMBEDDING_MODEL", DEFAULT_EMBEDDING_MODEL)
