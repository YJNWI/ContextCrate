from aichatarchive.models import Conversation, Message
from aichatarchive.render import render_html


def test_offline_html_has_no_composer() -> None:
    conversation = Conversation(
        provider="Prueba",
        title="Conversación de prueba",
        source_url="https://example.com/chat",
        final_url="https://example.com/chat",
        messages=[Message(index=1, role="user", author="Usuario", text="Hola")],
    )
    result = render_html(conversation)
    assert "Hola" in result
    assert "No permite continuar la conversación" in result
    assert "textarea" not in result.lower()
