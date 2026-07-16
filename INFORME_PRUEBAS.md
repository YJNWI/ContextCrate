# Informe de pruebas — ContextCrate 0.2.0

## Resultado local de esta entrega

- 22 pruebas unitarias superadas.
- Compilación de todos los módulos Python superada.
- Ruff sin errores.
- Instalación editable del paquete verificada.
- Comandos comprobados:
  - `contextcrate --version`
  - `python -m contextcrate --version`
  - alias temporal `aichatarchive --version`
  - alias temporal `python -m aichatarchive --version`

## Comprobaciones automatizadas

- Detección por dominio de 11 proveedores mediante URLs ficticias de prueba.
- Render HTML offline sin compositor ni conexiones automáticas.
- HTML autocontenido con imágenes y adjuntos incrustados.
- Markdown con referencias locales a multimedia.
- Modo privado sin URL de origen en HTML, Markdown, TXT ni JSON.
- Protección, redacción y búsqueda de fugas de la URL.
- Paquete `PAQUETE_CONTEXTO_IA/`, manifest e instrucciones.
- Diagnóstico seguro sin texto de la conversación ni URLs completas.
- Alertas de calidad para extracciones vacías, duplicadas, genéricas o incompletas.
- Lectura de adjuntos mediante URI `data:` con parámetros y Base64.

## Alcance y límites

La detección automatizada de un proveedor no garantiza que su estructura web actual pueda extraerse
perfectamente. Google Gemini se ha probado en vivo en macOS durante el desarrollo inicial. El resto
de proveedores requiere pruebas en vivo y puede necesitar ajustes cuando cambie su DOM.

El ejemplo de `examples/demo_export/` es completamente ficticio y sirve para comprobar el formato,
no como prueba de navegación contra una plataforma real.
