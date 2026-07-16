from contextcrate.models import Conversation, Message, RemoteAsset
from contextcrate.render import render_html, render_markdown


def test_render_places_local_images_and_attachments_offline() -> None:
    conversation = Conversation(
        provider="Prueba",
        title="Multimedia",
        source_url="",
        final_url="",
        show_source_url=False,
        messages=[
            Message(
                index=1,
                role="user",
                author="Usuario",
                text="Consulta los recursos.",
                assets=[
                    RemoteAsset(
                        url="https://remote/image.png",
                        kind="image",
                        alt="Imagen de prueba",
                        local_path="imagenes/prueba.png",
                        data_uri="data:image/png;base64,UE5H",
                    ),
                    RemoteAsset(
                        url="https://remote/file.pdf",
                        kind="attachment",
                        alt="Documento de prueba",
                        local_path="adjuntos/prueba.pdf",
                        data_uri="data:application/pdf;base64,UERG",
                    ),
                ],
            )
        ],
    )
    offline = render_html(conversation, self_contained=False)
    single = render_html(conversation, self_contained=True)
    markdown = render_markdown(conversation)

    assert 'src="imagenes/prueba.png"' in offline
    assert 'href="adjuntos/prueba.pdf"' in offline
    assert "data:image/png;base64,UE5H" in single
    assert "data:application/pdf;base64,UERG" in single
    assert "![Imagen de prueba](imagenes/prueba.png)" in markdown
    assert "[Adjunto: Documento de prueba](adjuntos/prueba.pdf)" in markdown
    assert "https://remote/image.png" not in offline
