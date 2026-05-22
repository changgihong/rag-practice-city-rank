import re

_HANGUL = re.compile(r"[가-힣]")


def detect_lang(text: str) -> str:
    """한글이 한 글자라도 있으면 'ko', 아니면 'en'을 반환한다."""
    return "ko" if _HANGUL.search(text) else "en"
