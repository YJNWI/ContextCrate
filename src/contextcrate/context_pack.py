from __future__ import annotations

import json
import shutil
from pathlib import Path

from .models import Conversation
from .render import render_markdown


AI_INSTRUCTION = """Lee la conversación adjunta y úsala como contexto de partida.

Reglas:
1. Respeta las decisiones, requisitos, datos y avances ya establecidos.
2. Considera las imágenes y los adjuntos como parte de la conversación.
3. No inventes el contenido de archivos que no puedas abrir.
4. Antes de continuar, resume brevemente lo que has entendido.
5. Señala cualquier parte que no hayas podido procesar por límites de formato o contexto.
"""

HUMAN_README = """PAQUETE DE CONTEXTO PARA OTRA IA
==================================

Este paquete contiene una conversación exportada por ContextCrate para poder
entregarla a otro asistente de IA sin depender del chat original.

Orden recomendado:
1. Adjunta INSTRUCCION_PARA_LA_OTRA_IA.txt.
2. Adjunta conversacion.md.
3. Adjunta las imágenes y documentos necesarios de imagenes/ y adjuntos/.
4. Si la conversación es demasiado grande, divide los archivos o pide a la IA
   que los lea por partes sin perder las decisiones ya establecidas.

El paquete es una copia estática. No concede acceso a la cuenta ni permite
continuar o modificar la conversación original.
"""


def build_context_pack(conversation: Conversation, export_dir: Path) -> Path:
    pack_dir = export_dir / "PAQUETE_CONTEXTO_IA"
    pack_dir.mkdir(parents=True, exist_ok=True)

    (pack_dir / "LEEME_PRIMERO.txt").write_text(HUMAN_README, encoding="utf-8")
    (pack_dir / "INSTRUCCION_PARA_LA_OTRA_IA.txt").write_text(
        AI_INSTRUCTION, encoding="utf-8"
    )
    (pack_dir / "conversacion.md").write_text(
        render_markdown(conversation), encoding="utf-8"
    )

    for directory in ("imagenes", "adjuntos"):
        source = export_dir / directory
        if source.exists():
            shutil.copytree(source, pack_dir / directory, dirs_exist_ok=True)

    image_count = sum(
        1
        for message in conversation.messages
        for asset in message.assets
        if asset.kind == "image" and asset.local_path
    )
    attachment_count = sum(
        1
        for message in conversation.messages
        for asset in message.assets
        if asset.kind != "image" and asset.local_path
    )
    manifest = {
        "schema_version": "1.0",
        "generator": "ContextCrate",
        "generator_version": "0.2.0",
        "provider": conversation.provider,
        "provider_key": conversation.metadata.get("provider_key", "generic"),
        "title": conversation.title,
        "exported_at": conversation.exported_at,
        "message_count": len(conversation.messages),
        "image_count": image_count,
        "attachment_count": attachment_count,
        "source_link_included": bool(
            conversation.show_source_url and conversation.source_url
        ),
        "files": {
            "conversation": "conversacion.md",
            "instruction": "INSTRUCCION_PARA_LA_OTRA_IA.txt",
            "images_directory": "imagenes" if (pack_dir / "imagenes").exists() else None,
            "attachments_directory": (
                "adjuntos" if (pack_dir / "adjuntos").exists() else None
            ),
        },
    }
    if conversation.show_source_url and conversation.source_url:
        manifest["source_url"] = conversation.source_url

    (pack_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return pack_dir
