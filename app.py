import streamlit as st

from analysis import DONE, FAILED, NEWS, RELATED, run_analysis
from utils.markdown import KST, article_line

st.set_page_config(page_title="개인 투자 리포트")
st.html("<style>.stApp, .stApp p, .stApp li, .stApp [data-testid=stMarkdownContainer] { word-break: keep-all; overflow-wrap: anywhere; }</style>")


def render_articles(articles, failed, failed_message, empty_message):
    if articles:
        st.markdown("\n".join(f"- {article_line(article)}" for article in articles))
    else:
        st.info(failed_message if failed else empty_message)


def render_result(result):
    st.subheader(result.company)
    analyzed_at = result.analyzed_at.astimezone(KST).strftime("%Y-%m-%d %H:%M")
    if result.failed_steps:
        failures = "\n".join(f"- {step.name}: {step.detail}" for step in result.failed_steps)
        st.warning(f"일부 단계 실패 · {analyzed_at}\n\n{failures}")
    else:
        st.caption(f"분석 완료 · {analyzed_at}")
    for step in result.steps:
        if step.state not in (DONE, FAILED):
            st.caption(f"{step.name}: {step.state}. {step.detail}".strip())

    failed = {step.name for step in result.failed_steps}
    news_tab, related_tab, report_tab = st.tabs(["최신 뉴스", "관련 기사", "리포트"])
    with news_tab:
        render_articles(result.news, NEWS in failed, "뉴스를 가져오지 못했습니다.", "검색된 뉴스가 없습니다.")
    with related_tab:
        render_articles(
            result.related, RELATED in failed, "관련 기사를 검색하지 못했습니다.", "최근 30일 안에 저장된 기사가 없습니다."
        )
    with report_tab:
        if result.stale_note:
            st.info(result.stale_note)
        if result.report:
            st.markdown(result.report)
        else:
            st.info("리포트를 만들 뉴스와 재무 데이터가 없습니다.")


st.title("개인 투자 리포트")
st.caption("회사 뉴스와 재무 지표를 모아 보여주는 데모입니다. 투자 판단에 쓰지 마세요.")

with st.form("analysis", border=False):
    company_column, ticker_column = st.columns(2)
    company = company_column.text_input("회사명", "삼성전자", max_chars=100)
    ticker = ticker_column.text_input("종목 코드 (선택)", placeholder="005930.KS, AAPL", max_chars=20)
    st.caption("종목 코드는 Yahoo Finance 기준입니다. 비우면 재무 데이터를 건너뜁니다.")
    submitted = st.form_submit_button("분석")

if submitted and not company.strip():
    st.warning("회사명을 입력하세요.")
elif submitted:
    progress = st.empty()
    with progress.status("분석 중", expanded=True) as status:
        st.session_state["result"] = run_analysis(company, ticker, status.write)
    progress.empty()

if "result" in st.session_state:
    render_result(st.session_state["result"])
