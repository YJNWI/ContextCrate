from __future__ import annotations

from dataclasses import dataclass, field

from .models import Conversation


@dataclass(slots=True)
class ExtractionReport:
    warnings: list[str] = field(default_factory=list)
    critical: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.critical

    def to_text(self) -> str:
        lines = ["ContextCrate — informe de calidad de extracción", ""]
        if not self.warnings and not self.critical:
            lines.append("No se han detectado problemas evidentes.")
        if self.critical:
            lines.append("Problemas críticos:")
            lines.extend(f"- {item}" for item in self.critical)
            lines.append("")
        if self.warnings:
            lines.append("Advertencias:")
            lines.extend(f"- {item}" for item in self.warnings)
        return "\n".join(lines).rstrip() + "\n"


def assess_extraction(conversation: Conversation) -> ExtractionReport:
    report = ExtractionReport()
    messages = conversation.messages

    if not messages:
        report.critical.append(
            "No se encontró ningún mensaje. La página puede requerir inicio de sesión "
            "o el proveedor puede haber cambiado su estructura."
        )
        return report

    if len(messages) == 1:
        report.warnings.append(
            "Solo se encontró un mensaje; comprueba que la conversación se haya cargado completa."
        )

    roles = [message.role for message in messages]
    unknown_count = roles.count("unknown")
    if unknown_count:
        report.warnings.append(
            f"Hay {unknown_count} mensaje(s) con interlocutor no identificado."
        )
    if unknown_count / len(messages) >= 0.25:
        report.warnings.append(
            "Una parte importante de los roles no pudo identificarse con seguridad."
        )

    if "user" not in roles:
        report.warnings.append("No se identificó ningún mensaje del usuario.")
    if "assistant" not in roles:
        report.warnings.append("No se identificó ninguna respuesta de la IA.")

    duplicate_pairs = 0
    for previous, current in zip(messages, messages[1:]):
        if previous.role == current.role and previous.text.strip() == current.text.strip():
            duplicate_pairs += 1
    if duplicate_pairs:
        report.warnings.append(
            f"Se detectaron {duplicate_pairs} posible(s) duplicado(s) consecutivo(s)."
        )

    asset_errors = sum(
        1 for message in messages for asset in message.assets if asset.error
    )
    if asset_errors:
        report.warnings.append(
            f"No se pudieron descargar {asset_errors} recurso(s) multimedia o adjunto(s)."
        )

    provider_key = str(conversation.metadata.get("provider_key", ""))
    if provider_key == "generic":
        report.warnings.append(
            "Se utilizó el extractor genérico; revisa con especial atención el resultado."
        )

    total_text = sum(len(message.text.strip()) for message in messages)
    if total_text < 20:
        report.warnings.append(
            "El texto total extraído es muy corto; puede faltar contenido de la conversación."
        )

    return report
