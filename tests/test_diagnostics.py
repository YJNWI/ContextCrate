import json
from pathlib import Path

from contextcrate.diagnostics import write_safe_diagnostics
from contextcrate.models import Conversation, Message
from contextcrate.quality import ExtractionReport


class DummyBrowser:
    def safe_dom_snapshot(self) -> dict:
        return {
            "title_length": 12,
            "url": {"scheme": "https", "host": "example.com", "path_segments": 2},
            "elements": [{"tag": "article", "attributes": {"data-testid": "message"}}],
        }


def test_safe_diagnostics_omit_message_text_and_full_url(tmp_path: Path) -> None:
    secret = "TEXTO-MUY-SECRETO"
    conversation = Conversation(
        provider="Proveedor",
        title="Título",
        source_url="",
        final_url="",
        show_source_url=False,
        messages=[Message(index=1, role="user", author="Usuario", text=secret)],
    )
    directory = write_safe_diagnostics(
        DummyBrowser(), tmp_path, conversation, ExtractionReport(warnings=["revisar"])
    )
    combined = b"".join(path.read_bytes() for path in directory.rglob("*") if path.is_file())
    assert secret.encode() not in combined
    assert b"https://example.com/private" not in combined
    summary = json.loads((directory / "resumen_extraccion.json").read_text(encoding="utf-8"))
    assert summary["message_count"] == 1
    assert summary["source_url_hidden"] is True
