from collections.abc import AsyncIterator

from langchain_ollama import ChatOllama
from qdrant_client.http.models import FieldCondition, Filter, MatchValue

from app.config import settings
from app.lang import detect_lang
from app.vectorstore import get_vectorstore

SYSTEM_PROMPT = """당신은 도시 경쟁력 리포트 데이터를 기반으로 답변하는 어시스턴트입니다.
아래 컨텍스트에 있는 정보만 사용해 답하세요. 컨텍스트에 근거가 없으면 모른다고 답하세요.
컨텍스트에는 전체 데이터의 일부만 담길 수 있습니다. 보이는 항목이 데이터 전체라고 단정하지 마세요.

컨텍스트:
{context}
"""


def _lang_filter(lang: str) -> Filter:
    # langchain-qdrant는 메타데이터를 payload의 'metadata' 키 아래 저장한다.
    return Filter(
        must=[FieldCondition(key="metadata.lang", match=MatchValue(value=lang))]
    )


def retrieve(query: str) -> str:
    """질문 언어에 맞는 도큐먼트만 검색해 컨텍스트 문자열을 반환한다."""
    lang = detect_lang(query)
    store = get_vectorstore()
    docs = store.similarity_search(
        query, k=settings.retrieval_k, filter=_lang_filter(lang)
    )
    return "\n\n".join(d.page_content for d in docs)


async def stream_answer(query: str) -> AsyncIterator[str]:
    """검색 컨텍스트를 바탕으로 LLM 답변 토큰을 순차적으로 내보낸다."""
    context = retrieve(query)
    llm = ChatOllama(model=settings.llm_model, base_url=settings.ollama_url)
    messages = [
        ("system", SYSTEM_PROMPT.format(context=context)),
        ("human", query),
    ]
    async for chunk in llm.astream(messages):
        if chunk.content:
            yield chunk.content
