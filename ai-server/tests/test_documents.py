from app.documents import build_documents

SAMPLE = {
    "summary_ko": [
        {
            "cityKR": "아르카디아",
            "cityEN": "Arcadia",
            "Summary1": "요약1",
            "Summary2": "요약2",
            "Summary3": "요약3",
            "Summary4": "요약4",
            "Summary5": "요약5",
        }
    ],
    "summary_en": [
        {
            "cityKR": "아르카디아",
            "cityEN": "Arcadia",
            "Summary1": "s1",
            "Summary2": "s2",
            "Summary3": "s3",
            "Summary4": "s4",
            "Summary5": "s5",
        }
    ],
    "similar": {
        "2024": [
            {
                "cityKR": "노바시티",
                "cityEN": "Nova City",
                "top1KR": "아르카디아", "top1EN": "Arcadia", "top1Rank": 2,
                "top2KR": "리벤하임", "top2EN": "Rivenheim", "top2Rank": 3,
                "top3KR": "셀레스트", "top3EN": "Celeste", "top3Rank": 4,
                "top4KR": "솔라리스", "top4EN": "Solaris", "top4Rank": 5,
                "top5KR": "아우로라", "top5EN": "Aurora", "top5Rank": 6,
            }
        ],
        "2025": [
            {
                "cityKR": "노바시티",
                "cityEN": "Nova City",
                "top1KR": "아르카디아", "top1EN": "Arcadia", "top1Rank": 1,
                "top2KR": "셀레스트", "top2EN": "Celeste", "top2Rank": 3,
                "top3KR": "리벤하임", "top3EN": "Rivenheim", "top3Rank": 4,
                "top4KR": "아우로라", "top4EN": "Aurora", "top4Rank": 5,
                "top5KR": "솔라리스", "top5EN": "Solaris", "top5Rank": 6,
            }
        ],
    },
}


def test_builds_one_doc_per_record():
    # summary 2 + similar 4 + ranking 4 + catalog 2(언어2) = 12
    docs = build_documents(SAMPLE)
    assert len(docs) == 12


def test_korean_summary_doc_metadata_and_content():
    docs = build_documents(SAMPLE)
    ko = [
        d
        for d in docs
        if d.metadata["type"] == "summary" and d.metadata["lang"] == "ko"
    ]
    assert len(ko) == 1
    doc = ko[0]
    assert doc.metadata["cityKR"] == "아르카디아"
    assert doc.metadata["cityEN"] == "Arcadia"
    assert doc.metadata["year"] == "2025"
    assert "요약1" in doc.page_content
    assert "요약5" in doc.page_content


def test_similar_docs_cover_both_years_and_languages():
    docs = build_documents(SAMPLE)
    similar = [d for d in docs if d.metadata["type"] == "similar"]
    assert len(similar) == 4
    years = sorted(d.metadata["year"] for d in similar)
    assert years == ["2024", "2024", "2025", "2025"]
    langs = sorted({d.metadata["lang"] for d in similar})
    assert langs == ["en", "ko"]


def test_similar_doc_content_includes_year_and_cities():
    docs = build_documents(SAMPLE)
    ko_2025 = next(
        d
        for d in docs
        if d.metadata["type"] == "similar"
        and d.metadata["lang"] == "ko"
        and d.metadata["year"] == "2025"
    )
    assert "2025" in ko_2025.page_content
    assert "아르카디아" in ko_2025.page_content
    assert "1위" in ko_2025.page_content
    en_2024 = next(
        d
        for d in docs
        if d.metadata["type"] == "similar"
        and d.metadata["lang"] == "en"
        and d.metadata["year"] == "2024"
    )
    assert "2024" in en_2024.page_content
    assert "Arcadia" in en_2024.page_content


def test_ranking_docs_cover_both_years_and_languages():
    docs = build_documents(SAMPLE)
    ranking = [d for d in docs if d.metadata["type"] == "ranking"]
    assert len(ranking) == 4
    years = sorted(d.metadata["year"] for d in ranking)
    assert years == ["2024", "2024", "2025", "2025"]
    langs = sorted({d.metadata["lang"] for d in ranking})
    assert langs == ["en", "ko"]


def test_ranking_doc_orders_cities_by_rank():
    docs = build_documents(SAMPLE)
    ko_2024 = next(
        d
        for d in docs
        if d.metadata["type"] == "ranking"
        and d.metadata["lang"] == "ko"
        and d.metadata["year"] == "2024"
    )
    # 2024 SAMPLE 최상위는 아르카디아(2위), 최하위는 아우로라(6위)
    assert "2024" in ko_2024.page_content
    assert "2위 아르카디아" in ko_2024.page_content
    assert ko_2024.page_content.index("아르카디아") < ko_2024.page_content.index("아우로라")


def test_catalog_docs_describe_corpus():
    docs = build_documents(SAMPLE)
    catalog = [d for d in docs if d.metadata["type"] == "catalog"]
    assert len(catalog) == 2
    langs = sorted({d.metadata["lang"] for d in catalog})
    assert langs == ["en", "ko"]
    ko = next(d for d in catalog if d.metadata["lang"] == "ko")
    assert "2024" in ko.page_content
    assert "2025" in ko.page_content


def test_empty_data_returns_empty_list():
    assert build_documents({}) == []
