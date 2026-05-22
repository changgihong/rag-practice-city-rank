# base-data

RAG가 인입하는 도시 리포트 데이터.

> **이 디렉터리의 JSON은 데모용 샘플 데이터입니다.**
> 실재하는 세계 주요 도시 48곳을 사용하지만, **순위는 특정 기관의 지수가 아니라
> 이 프로젝트가 데모용으로 임의 구성한 예시(illustrative)**입니다. 도시 이름은
> 공개된 사실 정보이고 순위는 자체 생성한 것이라 저작권·재배포 문제가 없습니다.
> `scripts/generate_sample_data.py`로 생성됩니다.

## 파일

| 파일 | 내용 |
|------|------|
| `summary_ko.json` | 도시별 한국어 요약 — `{cityKR, cityEN, Summary1~5}` |
| `summary_en.json` | 도시별 영어 요약 — 동일 구조 |
| `simillar_2024.json` | 2024 유사 도시(순위가 비슷한 도시) — `{cityKR, cityEN, top1~5 KR/EN/Rank}` |
| `simillar_2025.json` | 2025 유사 도시 — 동일 구조 |

## 다른 데이터로 교체

이 샘플과 **동일한 스키마**의 데이터 JSON 4개를 이 디렉터리에 덮어쓰고
`make ingest`를 다시 실행하면 된다.

## 재생성

```
python scripts/generate_sample_data.py
```
