from aichatarchive.providers import detect_provider


def test_detect_chatgpt() -> None:
    assert detect_provider("https://chatgpt.com/share/example").key == "chatgpt"


def test_detect_gemini_short_link() -> None:
    assert detect_provider("https://share.gemini.google/example").key == "gemini"


def test_detect_claude() -> None:
    assert detect_provider("https://claude.ai/share/example").key == "claude"


def test_detect_unknown() -> None:
    assert detect_provider("https://example.com/chat/1").key == "generic"
