from contextcrate.models import Conversation, Message, RemoteAsset
from contextcrate.quality import assess_extraction


def conversation(messages: list[Message], provider_key: str = "gemini") -> Conversation:
    return Conversation(
        provider="Proveedor",
        title="Prueba",
        source_url="",
        final_url="",
        show_source_url=False,
        metadata={"provider_key": provider_key},
        messages=messages,
    )


def test_empty_extraction_is_critical() -> None:
    report = assess_extraction(conversation([]))
    assert report.ok is False
    assert report.critical


def test_report_flags_unknown_duplicate_generic_and_asset_errors() -> None:
    messages = [
        Message(index=1, role="unknown", author="No identificado", text="Hola"),
        Message(
            index=2,
            role="unknown",
            author="No identificado",
            text="Hola",
            assets=[RemoteAsset(url="x", error="falló")],
        ),
    ]
    report = assess_extraction(conversation(messages, provider_key="generic"))
    joined = "\n".join(report.warnings)
    assert "interlocutor no identificado" in joined
    assert "duplicado" in joined
    assert "recurso" in joined
    assert "extractor genérico" in joined
    assert "No se identificó ningún mensaje del usuario" in joined
    assert "No se identificó ninguna respuesta de la IA" in joined


def test_normal_pair_has_no_obvious_warning() -> None:
    messages = [
        Message(index=1, role="user", author="Usuario", text="Describe esta propuesta con detalle."),
        Message(index=2, role="assistant", author="IA", text="La propuesta contiene suficiente información para revisarla."),
    ]
    report = assess_extraction(conversation(messages))
    assert report.ok is True
    assert report.warnings == []
