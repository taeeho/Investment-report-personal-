import streamlit as st

from analysis import DONE, run_analysis
from utils.markdown import KST, article_line

st.set_page_config(
    page_title="개인 투자 리포트 AI",
    page_icon="📈",
    layout="wide",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;700&family=Space+Grotesk:wght@400;500;600&display=swap');

:root {
  --bg-1: #0f1b2b;
  --bg-2: #0c3a4a;
  --bg-3: #102035;
  --accent: #f4b860;
  --accent-2: #7fd6c2;
  --card: rgba(255, 255, 255, 0.08);
  --border: rgba(255, 255, 255, 0.12);
  --text: #eef3f7;
  --muted: #b9c3ce;
}

html, body, [data-testid="stAppViewContainer"] {
  background: radial-gradient(1200px 500px at 10% 0%, #1b3553 0%, transparent 60%),
              radial-gradient(900px 400px at 90% 10%, #0f4f5c 0%, transparent 55%),
              linear-gradient(160deg, var(--bg-1) 0%, var(--bg-2) 45%, var(--bg-3) 100%);
  color: var(--text);
  font-family: "Space Grotesk", sans-serif;
}

[data-testid="stSidebar"] {
  background: rgba(7, 16, 28, 0.8);
  border-right: 1px solid var(--border);
}

.hero {
  padding: 20px 24px 12px 24px;
  border: 1px solid var(--border);
  background: var(--card);
  border-radius: 16px;
  backdrop-filter: blur(8px);
}
.hero h1 {
  font-family: "Playfair Display", serif;
  font-size: 34px;
  margin: 0 0 6px 0;
}
.hero p {
  color: var(--muted);
  margin: 0;
}

.card {
  border: 1px solid var(--border);
  background: var(--card);
  border-radius: 14px;
  padding: 16px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.18);
}

.chip {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 999px;
  background: rgba(255,255,255,0.12);
  border: 1px solid var(--border);
  color: var(--muted);
  font-size: 12px;
  margin-right: 6px;
}

.news-card {
  border: 1px solid var(--border);
  background: rgba(255,255,255,0.06);
  border-radius: 12px;
  padding: 12px 14px;
  margin-bottom: 10px;
}
.news-title {
  font-weight: 600;
  margin: 0 0 6px 0;
}
.news-summary {
  color: var(--muted);
  margin: 0;
  font-size: 14px;
}

.stButton > button {
  background: linear-gradient(90deg, var(--accent) 0%, #f6d28b 100%);
  color: #1a140a;
  border: none;
  padding: 10px 18px;
  border-radius: 10px;
  font-weight: 600;
}

[data-testid="stMetricLabel"] {
  color: #b0121b !important;
}

[data-testid="stTextInput"] input,
[data-testid="stTextInput"] [data-baseweb="input"] input,
.stTextInput > div > div > input,
.stTextInput [data-baseweb="input"] input,
[data-testid="stAppViewContainer"] input[type="text"] {
  background: rgba(255,255,255,0.08) !important;
  border: 1px solid var(--border) !important;
  color: #eef3f7 !important;
  -webkit-text-fill-color: #eef3f7 !important;
  caret-color: var(--text) !important;
  border-radius: 10px;
  text-shadow: 0 0 0 #eef3f7;
}
[data-testid="stTextInput"] input::placeholder,
.stTextInput input::placeholder {
  color: rgba(238, 243, 247, 0.55) !important;
}
</style>
    """,
    unsafe_allow_html=True,
)


def render_articles(articles, empty_message):
    if articles:
        st.markdown("\n".join(f"- {article_line(article)}" for article in articles))
    else:
        st.info(empty_message)


def render_result(result):
    st.subheader(result.company)
    analyzed_at = result.analyzed_at.astimezone(KST).strftime("%Y-%m-%d %H:%M")
    if result.failed_steps:
        failures = "\n".join(f"- {step.name}: {step.detail}" for step in result.failed_steps)
        st.warning(f"일부 단계 실패 · {analyzed_at}\n\n{failures}")
    else:
        st.caption(f"분석 완료 · {analyzed_at}")
    for step in result.steps:
        if step.state != DONE and step not in result.failed_steps:
            st.caption(f"{step.name}: {step.state}. {step.detail}")

    news_tab, related_tab, report_tab = st.tabs(["최신 뉴스", "관련 기사", "리포트"])
    with news_tab:
        render_articles(result.news, "가져온 뉴스가 없습니다.")
    with related_tab:
        render_articles(result.related, "저장된 기사 중 관련 기사가 없습니다.")
    with report_tab:
        if result.stale_note:
            st.info(result.stale_note)
        if result.report:
            st.markdown(result.report)
        else:
            st.info("리포트를 만들 뉴스와 재무 데이터가 없습니다.")


with st.sidebar:
    st.markdown("## 설정")
    st.caption("기업명을 입력하고 리포트를 생성하세요.")
    st.markdown(
        """
<div class="card">
  <div class="chip">RAG</div>
  <div class="chip">MoE</div>
  <div class="chip">Streamlit</div>
  <p style="margin-top:10px;color:var(--muted);font-size:13px;">
    데이터 소스: RSS + yfinance
  </p>
</div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.caption("예시 입력")
    st.code("삼성전자\nAAPL\n005930.KS", language="text")


st.markdown(
    """
<div class="hero">
  <h1>개인 투자 리포트 AI</h1>
  <p>뉴스 수집, RAG 검색, MoE 분석을 한 번에. 입력하면 즉시 요약 리포트를 제공합니다.</p>
</div>
    """,
    unsafe_allow_html=True,
)

st.write("")

with st.form("analysis", border=False):
    company_column, ticker_column = st.columns(2)
    company = company_column.text_input("회사명", "삼성전자", max_chars=100)
    ticker = ticker_column.text_input("종목 코드 (선택)", max_chars=20)
    submitted = st.form_submit_button("분석", type="primary")

if submitted and not company.strip():
    st.warning("회사명을 입력하세요.")
elif submitted:
    progress = st.empty()
    with progress.status("분석 중", expanded=True) as status:
        st.session_state["result"] = run_analysis(company, ticker, status.write)
    progress.empty()

if "result" in st.session_state:
    render_result(st.session_state["result"])
