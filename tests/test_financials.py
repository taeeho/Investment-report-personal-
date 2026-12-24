import sys
from types import SimpleNamespace

import pytest

from data.fetch_financials import FinancialsFetchError, fetch_financials
from moe.experts import summarize_financials


class HTTPError(Exception):
    def __init__(self, status):
        super().__init__(f"HTTP {status}")
        self.response = SimpleNamespace(status_code=status)


@pytest.fixture
def yahoo(monkeypatch):
    calls = []

    def install(info=None, error=None):
        class Ticker:
            def __init__(self, symbol):
                calls.append(symbol)

            @property
            def info(self):
                if error:
                    raise error
                return info

        config = SimpleNamespace(debug=SimpleNamespace(hide_exceptions=True))
        fake = SimpleNamespace(Ticker=Ticker, config=config)
        monkeypatch.setitem(sys.modules, "yfinance", fake)
        return calls

    return install


def test_blank_ticker_makes_no_request(yahoo):
    calls = yahoo({"marketCap": 1})
    assert fetch_financials("  ") == {}
    assert calls == []


def test_known_ticker(yahoo):
    calls = yahoo({"shortName": "Stub", "marketCap": 10, "trailingPE": None, "city": "서울"})
    assert fetch_financials(" 005930.KS ") == {"shortName": "Stub", "marketCap": 10}
    assert calls == ["005930.KS"]


@pytest.mark.parametrize("response", [{"info": {"trailingPegRatio": None}}, {"error": HTTPError(404)}])
def test_unknown_ticker_is_empty(yahoo, response):
    yahoo(**response)
    assert fetch_financials("NOPE") == {}


@pytest.mark.parametrize("error", [HTTPError(500), RuntimeError("429")])
def test_failures_raise(yahoo, error):
    yahoo(error=error)
    with pytest.raises(FinancialsFetchError):
        fetch_financials("AAPL")


@pytest.mark.parametrize(
    ("info", "line"),
    [
        ({"marketCap": 3456789012345, "currency": "USD"}, "- 시가총액: 3조 4,567억 달러"),
        ({"marketCap": 580_000_000_000_000, "currency": "KRW"}, "- 시가총액: 580조원"),
        ({"marketCap": 98_700_000_000, "currency": "KRW"}, "- 시가총액: 987억원"),
        ({"marketCap": 12_345_678}, "- 시가총액: 12,345,678"),
        ({"trailingPE": 34.56789}, "- PER(최근 12개월): 34.57배"),
        ({"profitMargins": 0.24301}, "- 순이익률: 24.3%"),
        ({"earningsGrowth": -0.012}, "- 이익 성장률: -1.2%"),
        ({"trailingAnnualDividendYield": 0.0044}, "- 배당 수익률(최근 12개월): 0.44%"),
    ],
)
def test_number_format(info, line):
    assert summarize_financials(info) == line


@pytest.mark.parametrize("info", [{}, {"marketCap": None}, {"trailingPE": "Infinity"}, {"trailingPE": float("nan")}])
def test_unusable_values_are_omitted(info):
    assert summarize_financials(info) == "- 재무 데이터가 없습니다."
