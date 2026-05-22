# rag-sample-1

RAG 챗봇 학습용 샘플 프로젝트.
도시 데이터를 기반으로 한국어·영어 질문에 RAG로 답하는 챗봇이며,
3개 서비스(프론트엔드 / 백엔드 / AI 서버)가 실제로 통신한다.

## 아키텍처

```
브라우저
   │
   ▼  (Next.js BFF route handler)
Next.js 16  :3000 ──▶ Spring Boot  :8080 ──▶ FastAPI  :8000 ──▶ Qdrant   :6333
   프론트엔드            인증(JWT)·대화 도메인        RAG 파이프라인        벡터 DB
                         SSE 프록시                  └──▶ Ollama (LLM·임베딩)
                              │
                              ▼
                          MySQL  :3307
```

- 브라우저는 Next.js BFF하고만 통신한다. BFF가 Spring으로 프록시 → CORS 불필요.
- Spring이 인증·비즈니스 도메인 게이트웨이. 채팅은 FastAPI로 프록시한다.
- 답변은 SSE로 토큰 단위 스트리밍되어 화면에 fade-in 된다.

## 기술 스택

| 영역 | 스택 |
|------|------|
| Frontend | Next.js 16 (App Router), TypeScript, Tailwind, shadcn/ui |
| Backend | Spring Boot 3.5, Java 21, Spring Security(JWT), JPA |
| AI Server | FastAPI, LangChain |
| Vector DB | Qdrant |
| RDB | MySQL 8.4 |
| LLM / 임베딩 | Ollama — `granite4.1:3b` / `bge-m3` |

## 사전 요구사항

- Docker Desktop (Qdrant·MySQL 컨테이너)
- [Ollama](https://ollama.com) (로컬 LLM)
- Node.js (Next.js)
- Java 21 (Spring Boot)
- [uv](https://docs.astral.sh/uv/) (Python 패키지 매니저)
- GNU Make

## 빠른 시작

```bash
# 1. Ollama 모델 받기 + AI 서버 의존성 설치
make setup

# 2. 인프라 컨테이너(Qdrant, MySQL) 기동
make infra

# 3. 세 서비스 기동 (각각 별도 터미널, 또는 `make start`로 한 번에)
make ai          # FastAPI  :8000
make backend     # Spring   :8080  (첫 기동은 Gradle 빌드로 다소 걸림)
make frontend    # Next.js  :3000

# 4. 샘플 데이터 인입 (AI 서버가 떠 있는 상태에서)
make ingest

# 5. 브라우저에서 http://localhost:3000 접속
#    로그인: demo / demo1234
```

전체를 한 번에 띄우려면 `make start`, 전부 내리려면 `make stop`.

## Make 명령

| 명령 | 설명 |
|------|------|
| `make setup` | Ollama 모델 pull + AI 서버 의존성 설치 |
| `make models` | Ollama 모델만 pull |
| `make infra` / `make stop-infra` | Qdrant·MySQL 컨테이너 기동/중지 |
| `make ai` / `make backend` / `make frontend` | 각 서비스 기동 (포그라운드) |
| `make stop-ai` / `make stop-backend` / `make stop-frontend` | 각 서비스 중지 |
| `make start` / `make stop` | 인프라 + 세 서비스 전체 기동/중지 |
| `make ingest` | 샘플 데이터를 Qdrant에 인입 |
| `make test` | AI 서버 테스트 실행 |

## 프로젝트 구조

```
rag-sample-1/
├── frontend/      Next.js 16 — 로그인·채팅 UI, BFF route handler
├── backend/       Spring Boot — 인증, 대화 도메인, SSE 프록시
├── ai-server/     FastAPI — RAG 파이프라인 (청킹·임베딩·검색·생성)
├── infra/         docker-compose (Qdrant, MySQL)
├── base-data/     샘플 데이터 (RAG 코퍼스)
├── scripts/       샘플 데이터 생성기
├── docs/          설계·구현 문서
└── Makefile
```

## 데이터

`base-data/`의 데이터는 **데모용 샘플**이다. 실재하는 세계 주요 도시 48곳을
사용하지만 **순위는 특정 기관의 지수가 아니라 이 프로젝트가 임의로 구성한
예시(illustrative)**이며, `scripts/generate_sample_data.py`로 생성된다. 자세한
내용과 실데이터 교체 방법은 [`base-data/README.md`](base-data/README.md) 참고.

## 동작 방식

1. 로그인(`demo`/`demo1234`) → Spring이 JWT 발급
2. 질문 입력 → Next BFF → Spring(인증·대화 저장) → FastAPI
3. FastAPI: 질문 언어 감지 → 같은 언어 도큐먼트만 Qdrant 검색 → 프롬프트 구성
   → Ollama LLM이 답변을 SSE로 스트리밍
4. Spring이 토큰을 중계하며 대화를 MySQL에 저장, 브라우저는 fade-in으로 렌더링

## 비고

- 학습용 샘플 프로젝트다. 인증은 시드 계정 로그인만 지원하며(회원가입 없음),
  운영 환경용 보안 강화는 범위 밖이다.
- LLM은 로컬 Ollama를 사용한다. OpenRouter, AWS Bedrock 등 외부 LLM api도 사용해볼 예정.
