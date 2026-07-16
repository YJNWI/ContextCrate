import json
from pathlib import Path

from contextcrate.context_pack import build_context_pack
from contextcrate.models import Conversation, Message, RemoteAsset


def make_conversation(*, show_source_url: bool = False) -> Conversation:
    return Conversation(
        provider="Google Gemini",
        title="Proyecto de prueba",
        source_url="https://share.gemini.google/example" if show_source_url else "",
        final_url="https://gemini.google.com/share/example" if show_source_url else "",
        show_source_url=show_source_url,
        metadata={"provider_key": "gemini"},
        messages=[
            Message(
                index=1,
                role="user",
                author="Usuario",
                text="Analiza la imagen y el documento.",
                assets=[
                    RemoteAsset(
                        url="https://example.com/image.png",
                        kind="image",
                        alt="Diagrama",
                        local_path="imagenes/usuario_001.png",
                    ),
                    RemoteAsset(
                        url="https://example.com/brief.pdf",
                        kind="attachment",
                        alt="Brief",
                        local_path="adjuntos/brief.pdf",
                    ),
                ],
            ),
            Message(
                index=2,
                role="assistant",
                author="Google Gemini",
                text="He analizado ambos recursos.",
            ),
        ],
    )


def test_context_pack_contains_manifest_instructions_and_assets(tmp_path: Path) -> None:
    export_dir = tmp_path / "export"
    (export_dir / "imagenes").mkdir(parents=True)
    (export_dir / "adjuntos").mkdir()
    (export_dir / "imagenes" / "usuario_001.png").write_bytes(b"PNG")
    (export_dir / "adjuntos" / "brief.pdf").write_bytes(b"PDF")

    pack = build_context_pack(make_conversation(), export_dir)

    assert (pack / "LEEME_PRIMERO.txt").is_file()
    assert (pack / "INSTRUCCION_PARA_LA_OTRA_IA.txt").is_file()
    assert (pack / "conversacion.md").is_file()
    assert (pack / "imagenes" / "usuario_001.png").read_bytes() == b"PNG"
    assert (pack / "adjuntos" / "brief.pdf").read_bytes() == b"PDF"

    manifest = json.loads((pack / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["schema_version"] == "1.0"
    assert manifest["generator"] == "ContextCrate"
    assert manifest["provider_key"] == "gemini"
    assert manifest["message_count"] == 2
    assert manifest["image_count"] == 1
    assert manifest["attachment_count"] == 1
    assert manifest["source_link_included"] is False
    assert "source_url" not in manifest


def test_context_pack_includes_source_only_when_requested(tmp_path: Path) -> None:
    export_dir = tmp_path / "export"
    export_dir.mkdir()
    build_context_pack(make_conversation(show_source_url=True), export_dir)
    manifest = json.loads(
        (export_dir / "PAQUETE_CONTEXTO_IA" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )
    assert manifest["source_link_included"] is True
    assert manifest["source_url"] == "https://share.gemini.google/example"
