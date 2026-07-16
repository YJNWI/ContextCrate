from contextcrate.providers import detect_provider


def test_detect_chatgpt() -> None:
    assert detect_provider("https://chatgpt.com/share/example").key == "chatgpt"


def test_detect_gemini_short_link() -> None:
    assert detect_provider("https://share.gemini.google/example").key == "gemini"


def test_detect_claude() -> None:
    assert detect_provider("https://claude.ai/share/example").key == "claude"


def test_detect_unknown() -> None:
    assert detect_provider("https://example.com/chat/1").key == "generic"


def test_detect_more_providers() -> None:
    assert detect_provider("https://grok.com/share/example").key == "grok"
    assert detect_provider("https://chat.deepseek.com/a/chat/s/example").key == "deepseek"
    assert detect_provider("https://chat.mistral.ai/chat/example").key == "mistral"
    assert detect_provider("https://poe.com/s/example").key == "poe"
    assert detect_provider("https://www.meta.ai/share/example").key == "meta"
    assert detect_provider("https://huggingface.co/chat/conversation/example").key == "huggingchat"


def test_all_provider_url_fixtures() -> None:
    import json
    from pathlib import Path

    fixtures = json.loads(
        (Path(__file__).parent / "fixtures" / "provider_urls.json").read_text(
            encoding="utf-8"
        )
    )
    assert len(fixtures) == 11
    for fixture in fixtures:
        assert detect_provider(fixture["url"]).key == fixture["key"]
