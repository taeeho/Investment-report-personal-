import re
from datetime import UTC, datetime
from html import unescape

import feedparser
import requests

from utils.text_cleaner import clean_text

RSS_URL = "https://news.google.com/rss/search"
TIMEOUT_SECONDS = 10

# "<속보>" 같은 제목 표기는 남기고 HTML 태그만 지운다.
_HTML_TAG = re.compile(r"</?[a-zA-Z][^>]*>")


class NewsFetchError(Exception):
    pass


def fetch_news(company, max_items=10):
    query = company.strip()
    if not query:
        return []
    params = {"q": query, "hl": "ko", "gl": "KR", "ceid": "KR:ko"}
    try:
        response = requests.get(RSS_URL, params=params, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
    except requests.RequestException as error:
        raise NewsFetchError("Google News 에 접속하지 못했습니다.") from error

    feed = feedparser.parse(response.content)
    if not feed.entries and (feed.bozo or not feed.get("version")):
        raise NewsFetchError("Google News 응답을 읽지 못했습니다.")
    articles = [_to_article(entry) for entry in feed.entries]
    return [item for item in articles if item["link"].startswith(("https://", "http://"))][:max_items]


def _to_article(entry):
    source = clean_text(entry.get("source", {}).get("title", ""))
    title = clean_text(unescape(_HTML_TAG.sub("", entry.get("title", ""))))
    if source:
        title = title.removesuffix(f" - {source}")
    published = entry.get("published_parsed")
    return {
        "title": title,
        "source": source,
        "link": entry.get("link", ""),
        "published_at": datetime(*published[:6], tzinfo=UTC) if published else None,
    }
