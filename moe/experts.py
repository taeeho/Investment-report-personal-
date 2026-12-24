import math

NEGATIVE_KEYWORDS = ["하락", "급락", "부진", "리콜", "소송", "경고", "위기", "감소"]
POSITIVE_KEYWORDS = ["상승", "급등", "호조", "확대", "계약", "성장", "최대"]


def summarize_news(news_list, max_items=5):
    lines = []
    for item in news_list[:max_items]:
        title = item.get("title", "")
        link = item.get("link", "")
        lines.append(f"- {title} ({link})")
    return "\n".join(lines) if lines else "- 관련 뉴스가 없습니다."


def estimate_sentiment(news_list):
    score = 0
    for item in news_list:
        title = item.get("title", "")
        if any(word in title for word in POSITIVE_KEYWORDS):
            score += 1
        if any(word in title for word in NEGATIVE_KEYWORDS):
            score -= 1
    if score > 0:
        return "뉴스 헤드라인 기준으로는 긍정 신호가 더 많습니다."
    if score < 0:
        return "뉴스 헤드라인 기준으로는 부정 신호가 더 많습니다."
    return "뉴스 헤드라인 기준으로는 중립에 가깝습니다."


def _format_amount(value, currency):
    unit = {"KRW": "원", "USD": " 달러"}.get(currency, f" {currency}" if currency else "")
    if value < 10**8:
        return f"{value:,.0f}{unit}"
    trillions, hundred_millions = divmod(int(value) // 10**8, 10**4)
    parts = []
    if trillions:
        parts.append(f"{trillions:,}조")
    if hundred_millions:
        parts.append(f"{hundred_millions:,}억")
    return " ".join(parts) + unit


def _is_number(value):
    return isinstance(value, (int, float)) and math.isfinite(value)


FINANCIAL_LINES = (
    ("trailingPE", "PER(최근 12개월)", "{:,.2f}배"),
    ("forwardPE", "PER(예상)", "{:,.2f}배"),
    ("priceToBook", "PBR", "{:,.2f}배"),
    ("profitMargins", "순이익률", "{:.1%}"),
    ("revenueGrowth", "매출 성장률", "{:.1%}"),
    ("earningsGrowth", "이익 성장률", "{:.1%}"),
    ("trailingAnnualDividendYield", "배당 수익률(최근 12개월)", "{:.2%}"),
)


def summarize_financials(financials):
    lines = []
    if financials.get("shortName"):
        lines.append(f"- 기업명: {financials['shortName']}")
    if _is_number(financials.get("marketCap")):
        amount = _format_amount(financials["marketCap"], financials.get("currency"))
        lines.append(f"- 시가총액: {amount}")
    for key, label, template in FINANCIAL_LINES:
        if _is_number(financials.get(key)):
            lines.append(f"- {label}: {template.format(financials[key])}")
    return "\n".join(lines) if lines else "- 재무 데이터가 없습니다."
