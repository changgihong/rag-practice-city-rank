from langchain_core.documents import Document

SUMMARY_YEAR = "2025"


def _summary_doc(entry: dict, lang: str) -> Document:
    body = "\n".join(entry[f"Summary{i}"] for i in range(1, 6))
    content = f"{entry['cityKR']}({entry['cityEN']}) {SUMMARY_YEAR}년 도시 요약:\n{body}"
    return Document(
        page_content=content,
        metadata={
            "cityKR": entry["cityKR"],
            "cityEN": entry["cityEN"],
            "lang": lang,
            "type": "summary",
            "year": SUMMARY_YEAR,
        },
    )


def _similar_doc(entry: dict, lang: str, year: str) -> Document:
    if lang == "ko":
        names = ", ".join(
            f"{entry[f'top{i}KR']}({entry[f'top{i}Rank']}위)" for i in range(1, 6)
        )
        content = (
            f"{entry['cityKR']}({entry['cityEN']})의 {year}년 기준 유사한 도시: {names}"
        )
    else:
        names = ", ".join(
            f"{entry[f'top{i}EN']}(rank {entry[f'top{i}Rank']})" for i in range(1, 6)
        )
        content = f"Cities similar to {entry['cityEN']} in {year}: {names}"
    return Document(
        page_content=content,
        metadata={
            "cityKR": entry["cityKR"],
            "cityEN": entry["cityEN"],
            "lang": lang,
            "type": "similar",
            "year": year,
        },
    )


def _ranking_docs(year: str, entries: list[dict]) -> list[Document]:
    """similar 레코드들에 흩어진 (도시, rank) 정보를 모아 연도별 종합 순위 문서를 만든다.

    각 similar 레코드의 top1~5는 '유사 도시'이며 그 rank는 해당 도시의 전역 순위다.
    이를 전부 수집·중복제거·정렬하면 그 연도의 도시 종합 순위표가 된다.
    """
    ranks: dict[str, tuple[str, int]] = {}
    for entry in entries:
        for i in range(1, 6):
            city_en = entry[f"top{i}EN"]
            ranks[city_en] = (entry[f"top{i}KR"], entry[f"top{i}Rank"])
    ordered = sorted(ranks.items(), key=lambda item: item[1][1])

    ko_body = ", ".join(
        f"{rank}위 {city_kr}({city_en})" for city_en, (city_kr, rank) in ordered
    )
    en_body = ", ".join(
        f"rank {rank} {city_en}" for city_en, (city_kr, rank) in ordered
    )
    return [
        Document(
            page_content=f"{year}년 도시 종합 순위: {ko_body}",
            metadata={"lang": "ko", "type": "ranking", "year": year},
        ),
        Document(
            page_content=f"City overall ranking in {year}: {en_body}",
            metadata={"lang": "en", "type": "ranking", "year": year},
        ),
    ]


def _catalog_docs(data: dict) -> list[Document]:
    """코퍼스 자체를 설명하는 카탈로그 문서를 만든다.

    "어떤 연도/도시 데이터가 있나" 같은 메타 질문은 개별 데이터 조각이 아니라
    코퍼스 개요를 검색해야 답할 수 있다. 그 개요 문서를 합성한다.
    """
    years = sorted(set(data.get("similar", {}).keys()) | {SUMMARY_YEAR})
    years_ko = ", ".join(f"{year}년" for year in years)
    years_en = ", ".join(years)
    city_count = len(data.get("summary_ko", []))
    return [
        Document(
            page_content=(
                f"데이터 개요: 이 데이터셋은 도시 경쟁력 리포트입니다. "
                f"종합 순위를 제공하는 연도는 {years_ko}입니다. "
                f"총 {city_count}개 도시의 연도별 종합 순위, 도시별 요약, "
                f"유사 도시 정보를 포함합니다."
            ),
            metadata={"lang": "ko", "type": "catalog"},
        ),
        Document(
            page_content=(
                f"Dataset overview: this is a city competitiveness report dataset. "
                f"Overall rankings are available for the years {years_en}. "
                f"It covers {city_count} cities with yearly overall rankings, "
                f"per-city summaries, and similar-city information."
            ),
            metadata={"lang": "en", "type": "catalog"},
        ),
    ]


def build_documents(data: dict) -> list[Document]:
    """seed 데이터 딕셔너리를 LangChain Document 리스트로 변환한다."""
    docs: list[Document] = []
    for entry in data.get("summary_ko", []):
        docs.append(_summary_doc(entry, "ko"))
    for entry in data.get("summary_en", []):
        docs.append(_summary_doc(entry, "en"))
    for year, entries in data.get("similar", {}).items():
        for entry in entries:
            docs.append(_similar_doc(entry, "ko", year))
            docs.append(_similar_doc(entry, "en", year))
        docs.extend(_ranking_docs(year, entries))
    if docs:
        docs.extend(_catalog_docs(data))
    return docs
