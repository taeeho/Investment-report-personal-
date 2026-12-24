from dataclasses import dataclass, field
from datetime import UTC, datetime

from sqlalchemy.exc import SQLAlchemyError

from data.fetch_financials import FinancialsFetchError, fetch_financials
from data.fetch_news import NewsFetchError, fetch_news
from database.create_tables import create_tables
from moe.agent import run_experts
from moe.router import route_experts
from rag.embedder import EmbeddingError, embed_text
from rag.search import search_similar
from rag.store import store_articles
from utils.markdown import format_date

DONE = "완료"
EMPTY = "결과 없음"
FAILED = "실패"
SKIPPED = "건너뜀"

NEWS = "뉴스 수집"
FINANCIALS = "재무 데이터"
RELATED = "관련 기사 검색"

DATABASE_ERROR = "MySQL에 연결하지 못했습니다. 서버가 켜져 있는지와 .env 설정을 확인하세요."


@dataclass(frozen=True)
class Step:
    name: str
    state: str
    detail: str = ""


@dataclass
class Analysis:
    company: str
    analyzed_at: datetime
    news: list = field(default_factory=list)
    related: list = field(default_factory=list)
    financials: dict = field(default_factory=dict)
    steps: list = field(default_factory=list)
    report: str = ""
    stale_note: str = ""

    @property
    def failed_steps(self):
        return [step for step in self.steps if step.state == FAILED]


def run_analysis(company, ticker="", on_progress=lambda message: None):
    company = company.strip()
    result = Analysis(company, datetime.now(UTC))

    on_progress("뉴스 수집")
    result.news, step = _collect_news(company)
    result.steps.append(step)

    on_progress("재무 데이터 수집")
    result.financials, step = _collect_financials(ticker)
    result.steps.append(step)

    on_progress("관련 기사 검색 (첫 분석은 모델을 내려받아 몇 분 걸릴 수 있습니다)")
    result.related, step = _find_related(company, result.news)
    result.steps.append(step)

    if result.steps[0].state == FAILED and result.related:
        dates = [item["published_at"] for item in result.related if item["published_at"]]
        latest = f"(가장 최근 {format_date(max(dates))})" if dates else ""
        result.stale_note = f"뉴스를 새로 받지 못해 저장된 기사{latest}로 만든 리포트입니다."

    articles = result.related or result.news
    if articles or result.financials:
        experts = route_experts(company, bool(result.financials), bool(articles))
        result.report = run_experts(experts, result.news, result.financials, result.related)
    return result


def _collect_news(company):
    try:
        news = fetch_news(company)
    except NewsFetchError as error:
        return [], Step(NEWS, FAILED, str(error))
    return news, Step(NEWS, DONE if news else EMPTY)


def _collect_financials(ticker):
    if not ticker.strip():
        return {}, Step(FINANCIALS, SKIPPED, "종목 코드를 입력하지 않았습니다.")
    try:
        financials = fetch_financials(ticker)
    except FinancialsFetchError as error:
        return {}, Step(FINANCIALS, FAILED, str(error))
    if not financials:
        return {}, Step(FINANCIALS, EMPTY, "종목 코드를 확인하세요.")
    return financials, Step(FINANCIALS, DONE)


def _find_related(company, news):
    try:
        create_tables()
    except (SQLAlchemyError, RuntimeError):  # 드라이버의 인증 오류는 RuntimeError 로 온다
        return [], Step(RELATED, FAILED, DATABASE_ERROR)
    try:
        store_articles(company, news, embed_text)
        # 회사명으로 이미 거른 기사라서 회사명만으로는 순위가 갈리지 않는다.
        related = search_similar(embed_text(f"{company} 실적 매출 영업이익 전망 위험"), company)
    except EmbeddingError as error:
        return [], Step(RELATED, FAILED, str(error))
    except SQLAlchemyError:
        return [], Step(RELATED, FAILED, "기사를 저장하거나 불러오지 못했습니다.")
    return related, Step(RELATED, DONE if related else EMPTY)
