import re
from datetime import UTC, datetime

from moe.agent import run_experts
from utils.markdown import article_line, escape_markdown

ARTICLE = {
    "title": "[특징주] A~B $5 <b>x</b>",
    "source": "예시_경제",
    "link": "https://news.example.com/a_(1)?oc=5",
    "published_at": datetime(2026, 12, 24, 23, 30, tzinfo=UTC),
}


def unescape(text):
    return re.sub(r"\\([!-/:-@\[-`{-~])", r"\1", text)


def test_escape_keeps_text_and_neutralises_syntax():
    text = r"[a](b) *c* _d_ ~e~ $f$ `g` <h> \ #1"
    escaped = escape_markdown(text)
    assert unescape(escaped) == text
    assert not re.search(r"(?<!\\)[\[\]*_~$`<]", escaped)


def test_article_line_is_one_link_with_source_and_korean_date():
    line = article_line(ARTICLE)
    title, rest = line.split("](https://", 1)
    assert unescape(title) == "[" + ARTICLE["title"]
    assert rest == "news.example.com/a_%281%29?oc=5) · 예시\\_경제 · 2026-12-25"


def test_article_line_without_source_or_date():
    line = article_line({**ARTICLE, "title": "제목", "source": "", "published_at": None})
    assert line == "[제목](https://news.example.com/a_%281%29?oc=5)"


def test_report_has_headings_and_no_html():
    report = run_experts(["summary", "sentiment", "fundamental"], [ARTICLE], {"shortName": "A*B"}, [])
    assert re.findall(r"^#### (.+)$", report, re.M) == ["핵심 뉴스 요약", "시장 심리(헤드라인 기반)", "재무 요약"]
    assert "<div" not in report
    assert "- 기업명: A\\*B" in report
