import math
import re
from collections import Counter

POSITIVE_WORDS = ("상승", "급등", "호조", "확대", "증가", "계약", "성장", "최대", "흑자")
NEGATIVE_WORDS = (
    "하락", "급락", "부진", "리콜", "소송", "경고", "위기", "감소", "둔화", "적자", "손실", "낙폭", "리스크", "우려",
)

# "적자 확대"와 "적자 축소"처럼 앞말에 따라 뜻이 뒤집히는 표현은 낱말보다 먼저 본다.
_BAD = r"(?:적자|손실|부채|낙폭|리스크|소송|우려)"
_LINK = rf"(?:\s|폭|규모|사상|역대|이|가|은|는|을|를|{_BAD})*"
_PHRASES = (
    (re.compile(rf"{_BAD}{_LINK}(?:확대|최대|증가|급증|심화)"), "부정"),
    (re.compile(rf"최대\s*(?:하락|급락|감소|{_BAD})"), "부정"),
    (re.compile(r"성장(?:세|률)?\s*(?:둔화|정체|감소|하락)"), "부정"),
    (re.compile(r"계약\s*(?:해지|취소|파기)"), "부정"),
    (re.compile(rf"{_BAD}{_LINK}(?:축소|감소|해소|완화)"), "긍정"),
)


def summarize_news(news_list, max_items=5):
    lines = []
    for item in news_list[:max_items]:
        title = item.get("title", "")
        link = item.get("link", "")
        lines.append(f"- {title} ({link})")
    return "\n".join(lines) if lines else "- 관련 뉴스가 없습니다."


def classify_headline(title):
    found = set()
    for pattern, label in _PHRASES:
        title, count = pattern.subn(" ", title)
        if count:
            found.add(label)
    if any(word in title for word in POSITIVE_WORDS):
        found.add("긍정")
    if any(word in title for word in NEGATIVE_WORDS):
        found.add("부정")
    return found.pop() if len(found) == 1 else "중립"


def estimate_sentiment(news_list):
    counts = Counter(classify_headline(item["title"]) for item in news_list)
    return (
        f"긍정 {counts['긍정']} · 부정 {counts['부정']} · 중립 {counts['중립']}\n\n"
        "제목에 나온 키워드로 센 값이며 기사 내용은 반영하지 않습니다."
    )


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
