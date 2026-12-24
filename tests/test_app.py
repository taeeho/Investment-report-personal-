from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import analysis
from data.fetch_financials import FinancialsFetchError
from data.fetch_news import NewsFetchError
from rag.embedder import EmbeddingError
from utils.markdown import format_date

APP = str(Path(__file__).parents[1] / "app.py")


def article(number):
    return {
        "title": f"가나전자 기사 {number}",
        "source": "예시경제",
        "link": f"https://news.example.com/{number}",
        "published_at": datetime.now(UTC) - timedelta(days=number),
    }


def fail_with(error):
    def fail(*args):
        raise error

    return fail


@pytest.fixture(autouse=True)
def fakes(monkeypatch, sqlite_database):
    monkeypatch.setattr(analysis, "fetch_news", lambda company: [article(n) for n in range(1, 4)])
    monkeypatch.setattr(analysis, "fetch_financials", lambda ticker: {"trailingPE": 12.3})
    monkeypatch.setattr(
        analysis,
        "embed_text",
        lambda texts: [1.0, 0.5] if isinstance(texts, str) else [[1.0, 0.5] for _ in texts],
    )


def analyze(at=None, company="가나전자", ticker="000000.KS"):
    at = at or AppTest.from_file(APP, default_timeout=30).run()
    at.text_input[0].set_value(company)
    at.text_input[1].set_value(ticker)
    at.button[0].click().run()
    assert not at.exception
    return at


def page_text(at):
    elements = [*at.markdown, *at.caption, *at.warning, *at.info, *at.subheader]
    return "\n".join(element.value for element in elements)


def test_initial_screen():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert not at.tabs


def test_success():
    at = analyze()
    text = page_text(at)
    assert "분석 완료" in text
    assert "일부 단계 실패" not in text
    assert "PER(최근 12개월): 12.30배" in text
    assert [tab.label for tab in at.tabs] == ["최신 뉴스", "관련 기사", "리포트"]


@pytest.mark.parametrize(
    ("target", "error", "message"),
    [
        ("fetch_news", NewsFetchError("뉴스 접속 실패"), "뉴스 접속 실패"),
        ("fetch_financials", FinancialsFetchError("재무 접속 실패"), "재무 접속 실패"),
        ("embed_text", EmbeddingError("모델 없음"), "모델 없음"),
        ("create_tables", RuntimeError("'cryptography' package is required"), "MySQL에 연결하지 못했습니다"),
    ],
)
def test_one_failed_step_is_reported(monkeypatch, target, error, message):
    monkeypatch.setattr(analysis, target, fail_with(error))
    text = page_text(analyze())
    assert "일부 단계 실패" in text
    assert message in text
    assert "분석 완료" not in text


def test_database_down(monkeypatch, tmp_path):
    monkeypatch.setattr("database.db.get_database_url", lambda: f"sqlite:///{tmp_path}/missing/test.db")
    at = analyze()
    assert "MySQL에 연결하지 못했습니다" in page_text(at)
    assert at.tabs[1].info[0].value == "관련 기사를 검색하지 못했습니다."
    assert "가나전자 기사 1" in at.tabs[2].markdown[0].value


def test_stored_articles_are_labelled_when_news_fails(monkeypatch):
    at = analyze()
    monkeypatch.setattr(analysis, "fetch_news", fail_with(NewsFetchError("뉴스 접속 실패")))
    analyze(at)
    latest = format_date(article(1)["published_at"])
    assert f"저장된 기사(가장 최근 {latest})" in at.tabs[2].info[0].value


def test_everything_failed_shows_no_report(monkeypatch):
    monkeypatch.setattr(analysis, "fetch_news", fail_with(NewsFetchError("뉴스 접속 실패")))
    at = analyze(ticker="")
    assert at.tabs[0].info[0].value == "뉴스를 가져오지 못했습니다."
    assert at.tabs[1].info[0].value == "최근 30일 안에 저장된 기사가 없습니다."
    assert at.tabs[2].info[0].value == "리포트를 만들 뉴스와 재무 데이터가 없습니다."
    assert "재무 데이터: 건너뜀" in page_text(at)


def test_result_survives_input_change():
    at = analyze()
    at.text_input[0].set_value("다라전자").run()
    assert len(at.tabs) == 3
    assert at.subheader[0].value == "가나전자"


def test_blank_company_keeps_previous_result():
    at = analyze()
    analyze(at, company="  ")
    assert "회사명을 입력하세요." in page_text(at)
    assert len(at.tabs) == 3
