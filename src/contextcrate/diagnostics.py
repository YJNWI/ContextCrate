from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Protocol

from .models import Conversation
from .quality import ExtractionReport


class SafeSnapshotBrowser(Protocol):
    def safe_dom_snapshot(self) -> dict[str, Any]: ...


README = """DIAGNÓSTICO SEGURO DE CONTEXTCRATE
=================================

Este diagnóstico evita guardar el texto de la conversación, valores de
formularios, cookies, capturas de pantalla y URLs completas. Conserva solo una
estructura limitada de etiquetas y atributos útiles para reparar selectores.

Aun así, revisa los archivos antes de publicarlos: nombres de clases o atributos
creados por una plataforma podrían contener identificadores inesperados.
"""


def write_safe_diagnostics(
    browser: SafeSnapshotBrowser,
    export_dir: Path,
    conversation: Conversation,
    report: ExtractionReport,
) -> Path:
    directory = export_dir / "diagnostico_seguro"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "LEEME.txt").write_text(README, encoding="utf-8")
    (directory / "estructura_dom.json").write_text(
        json.dumps(browser.safe_dom_snapshot(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    summary = {
        "provider": conversation.provider,
        "provider_key": conversation.metadata.get("provider_key", "generic"),
        "message_count": len(conversation.messages),
        "roles": [message.role for message in conversation.messages],
        "assets": sum(len(message.assets) for message in conversation.messages),
        "warnings": report.warnings,
        "critical": report.critical,
        "source_url_hidden": not conversation.show_source_url,
    }
    (directory / "resumen_extraccion.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return directory
