import pytest

from moe.experts import classify_headline, estimate_sentiment


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        ("가나전자 적자 확대", "부정"),
        ("영업손실 사상 최대", "부정"),
        ("사상 최대 적자 기록", "부정"),
        ("성장 둔화", "부정"),
        ("낙폭 확대", "부정"),
        ("부채 확대 우려", "부정"),
        ("리스크 감소", "긍정"),
        ("소송 리스크 해소", "긍정"),
        ("적자 축소로 급등", "긍정"),
        ("영업이익 사상 최대", "긍정"),
        ("반도체 호조에 주가 상승", "긍정"),
        ("신제품 리콜", "부정"),
        ("주가 급락", "부정"),
        ("공급 계약 해지", "부정"),
        ("리스크에도 매출 증가", "중립"),
        ("장중 급등 후 하락 마감", "중립"),
        ("신임 대표 선임", "중립"),
    ],
)
def test_classify_headline(title, expected):
    assert classify_headline(title) == expected


def test_summary_counts_every_headline():
    titles = ["주가 상승", "주가 급락", "실적 부진", "신임 대표 선임"]
    summary = estimate_sentiment([{"title": title} for title in titles])
    assert "긍정 1 · 부정 2 · 중립 1" in summary
    assert "키워드" in summary
