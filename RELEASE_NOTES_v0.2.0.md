# ContextCrate v0.2.0 Alpha

### Private AI Chat Archive & Context Transfer

**Local processing. Offline archives. Portable context.**

AIChatArchive pasa a llamarse **ContextCrate**.

## Novedades principales

- Nuevo modo `context` para entregar una conversación completa a otra IA.
- Carpeta `PAQUETE_CONTEXTO_IA/` con instrucciones, Markdown, manifest, imágenes y adjuntos.
- Compatibilidad temporal con el comando antiguo `aichatarchive`.
- Diagnóstico seguro con `--debug-safe`.
- Evaluación automática de extracciones incompletas y opción `--strict`.
- Ejemplo ficticio offline en `examples/demo_export/`.
- Tabla de compatibilidad más precisa y documentación de privacidad revisada.
- Dependabot, CodeQL y formularios de issues.
- 22 pruebas automatizadas, compilación y Ruff superados.

## Migración

Consulta `MIGRACION_DESDE_AICHATARCHIVE.md`. GitHub redirige el nombre anterior después de
renombrar el repositorio, pero conviene actualizar el remoto local.

## Estado

Alpha. La detección de un proveedor no garantiza que su web actual pueda extraerse por completo.
Gemini se ha probado en vivo en macOS; el resto requiere más pruebas en vivo.
