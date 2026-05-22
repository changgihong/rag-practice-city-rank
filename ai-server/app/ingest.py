import json
from pathlib import Path

from app.config import settings
from app.documents import build_documents
from app.vectorstore import get_client, get_vectorstore

SIMILAR_FILES = {
    "2024": "simillar_2024.json",
    "2025": "simillar_2025.json",
}


def _load(filename: str) -> list:
    path = Path(settings.base_data_dir) / filename
    return json.loads(path.read_text(encoding="utf-8"))


def load_seed() -> dict:
    """base-data의 4개 JSON 파일을 build_documents가 기대하는 형태로 조립한다."""
    return {
        "summary_ko": _load("summary_ko.json"),
        "summary_en": _load("summary_en.json"),
        "similar": {
            year: _load(filename) for year, filename in SIMILAR_FILES.items()
        },
    }


def run_ingest() -> int:
    """seed 데이터를 청킹·임베딩 후 Qdrant에 적재하고, 적재된 문서 수를 반환한다.

    멱등하다 — 기존 컬렉션을 삭제 후 재생성하므로 몇 번을 재실행해도 중복이 쌓이지 않는다.
    """
    data = load_seed()
    docs = build_documents(data)
    client = get_client()
    if client.collection_exists(settings.qdrant_collection):
        client.delete_collection(settings.qdrant_collection)
    store = get_vectorstore()
    store.add_documents(docs)
    return len(docs)
