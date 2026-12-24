# 개인 투자 리포트 (RAG + MoE)

Streamlit 기반으로 만든 **개인 투자 리포트 데모 프로젝트**입니다.  
기업 관련 뉴스를 수집하고, 재무 정보를 불러온 뒤, **RAG 검색 + 간단한 MoE 조합**으로 요약 리포트를 생성합니다.  
이 프로젝트는 **RAG와 MoE 흐름을 직접 구현하며 익숙해지기 위한 데모**입니다.  
실제 서비스 수준의 정교한 분석보다, **데이터 수집 → 임베딩 → 검색 → 전문가 조합**의 전 과정을 한 번에 연결하는 데 집중했습니다.

---

## 핵심 기능

- **뉴스 수집**: Google News RSS 기반
- **재무 데이터**: `yfinance` 기반 (종목 코드를 입력했을 때만)
- **RAG**: 임베딩 저장 및 코사인 유사도 검색 (MySQL 저장, 최근 30일 기사만)
- **MoE**: 뉴스 요약 / 감성(룰 기반) / 재무 요약 / 리스크 메모 생성
- **UI**: Streamlit 단일 앱

---

## 기술 스택

- Python
- Streamlit
- SQLAlchemy + MySQL
- Sentence-Transformers
- yfinance

---

## 프로젝트 구조

- `app.py`: Streamlit 화면
- `analysis.py`: 수집 → 저장 → 검색 → 리포트 흐름과 단계별 상태
- `data/`: 뉴스/재무 수집
- `rag/`: 임베딩, 저장, 검색
- `moe/`: 전문가 라우팅 및 리포트 생성
- `database/`: DB 연결/테이블 정의·생성/연결 점검
- `utils/`: 설정, 텍스트 정리, 마크다운 이스케이프
- `tests/`: 네트워크와 MySQL 없이 도는 테스트

---

## 실행 방법

[uv](https://docs.astral.sh/uv/)와 MySQL이 필요합니다(MySQL 9.4에서 확인).

```bash
# 1) 의존성 설치, git hook 연결
make setup

# 2) 데이터베이스 생성
mysql -u root -p -e "CREATE DATABASE personal CHARACTER SET utf8mb4"

# 3) 접속 정보 작성 (.env 를 열어 값을 채운다)
cp .env.example .env

# 4) 테이블 생성과 연결 점검
make db-init
make db-check

# 5) 앱 실행 (기본 포트 8501, 바꾸려면 make dev PORT=9000)
make dev
```

첫 분석 때 임베딩 모델 약 458MB를 내려받습니다.
MySQL이 꺼져 있어도 앱은 뜨며, 관련 기사 검색만 빠집니다.

코드를 고친 뒤에는 `make check`(ruff + pytest)를 실행합니다.

---

## 주의 사항

- 데모 프로젝트이며 투자 의사결정에 사용하면 안 됩니다.

---

## 앞으로 확장한다면

- LLM 기반 요약/추론 연결
- 벡터 DB(FAISS/PGVector)로 전환
- 뉴스 원문 요약 + 출처 하이라이트
- UI에서 결과 비교 및 히스토리 관리
