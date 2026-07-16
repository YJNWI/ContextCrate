import json

from contextcrate.models import Conversation, Message, RemoteAsset
from contextcrate.privacy import ProtectedURL
from contextcrate.render import render_html, render_markdown, render_text, write_json


SECRET_URL = "https://share.gemini.google/SecretExample123"


def hidden_conversation() -> Conversation:
    return Conversation(
        provider="Google Gemini",
        title="Prueba privada",
        source_url="",
        final_url="",
        show_source_url=False,
        messages=[
            Message(
                index=1,
                role="user",
                author="Usuario",
                text="Hola",
                assets=[
                    RemoteAsset(
                        url="https://example.com/private-image-token.png",
                        local_path="imagenes/usuario_001.png",
                        kind="image",
                    )
                ],
            )
        ],
    )


def test_protected_url_only_reveals_inside_callback() -> None:
    protected = ProtectedURL.from_plaintext(SECRET_URL)
    assert SECRET_URL.encode() not in bytes(protected._ciphertext)
    assert protected.use(lambda value: value) == SECRET_URL
    protected.clear()
    assert set(protected._ciphertext) <= {0}
    assert set(protected._key) <= {0}


def test_hidden_source_is_absent_from_human_exports(tmp_path) -> None:
    conversation = hidden_conversation()
    for output in (
        render_html(conversation),
        render_markdown(conversation),
        render_text(conversation),
    ):
        assert SECRET_URL not in output
        assert "Oculto por privacidad" in output or "oculto por privacidad" in output

    json_path = tmp_path / "conversation.json"
    write_json(conversation, json_path)
    payload_text = json_path.read_text(encoding="utf-8")
    payload = json.loads(payload_text)
    assert SECRET_URL not in payload_text
    assert "https://example.com/private-image-token.png" not in payload_text
    assert payload["source_url_hidden"] is True
    assert "source_url_sha256" not in payload
    assert "source_url" not in payload
    assert "final_url" not in payload


def test_visible_source_is_preserved() -> None:
    conversation = Conversation(
        provider="Prueba",
        title="Visible",
        source_url=SECRET_URL,
        final_url=SECRET_URL,
        messages=[Message(index=1, role="user", author="Usuario", text="Hola")],
        show_source_url=True,
    )
    assert SECRET_URL in render_html(conversation)
    assert conversation.to_dict()["source_url"] == SECRET_URL


def test_protected_url_can_redact_and_scan_files(tmp_path) -> None:
    protected = ProtectedURL.from_plaintext(SECRET_URL)
    assert protected.redact(f"Antes {SECRET_URL} después") == (
        "Antes [ENLACE DE ORIGEN OCULTO] después"
    )
    clean = tmp_path / "clean.txt"
    clean.write_text("sin enlace", encoding="utf-8")
    leaked = tmp_path / "leaked.txt"
    leaked.write_text(SECRET_URL, encoding="utf-8")
    assert protected.appears_in_files([clean, leaked]) == [leaked]
    protected.clear()
