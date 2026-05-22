from app.lang import detect_lang


def test_detects_korean():
    assert detect_lang("오사카의 종합 순위는?") == "ko"


def test_detects_english():
    assert detect_lang("What is Osaka's overall rank?") == "en"


def test_mixed_text_with_hangul_is_korean():
    assert detect_lang("Osaka 순위 알려줘") == "ko"


def test_empty_string_defaults_to_english():
    assert detect_lang("") == "en"
