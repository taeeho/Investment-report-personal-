FIELDS = (
    "shortName",
    "currency",
    "marketCap",
    "trailingPE",
    "forwardPE",
    "priceToBook",
    "profitMargins",
    "revenueGrowth",
    "earningsGrowth",
    "trailingAnnualDividendYield",
)


class FinancialsFetchError(Exception):
    pass


def fetch_financials(ticker):
    symbol = ticker.strip()
    if not symbol:
        return {}

    import yfinance as yf

    # 기본값(True)이면 yfinance 가 HTTP 오류를 숨기고 빈 결과를 돌려준다.
    yf.config.debug.hide_exceptions = False
    try:
        info = yf.Ticker(symbol).info or {}
    except Exception as error:
        if getattr(getattr(error, "response", None), "status_code", None) == 404:
            return {}
        raise FinancialsFetchError("Yahoo Finance 에서 재무 데이터를 받지 못했습니다.") from error
    return {key: info[key] for key in FIELDS if info.get(key) is not None}
