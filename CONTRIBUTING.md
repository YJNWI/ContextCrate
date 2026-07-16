# Contribuir a ContextCrate

1. Crea un fork y una rama para el cambio.
2. Instala el modo de desarrollo: `pip install -e '.[dev]'`.
3. Ejecuta `pytest -q` y `ruff check .`.
4. No incluyas chats reales, enlaces privados, cookies, tokens ni documentos personales.
5. Para cambios de proveedor, usa fixtures ficticios o anonimizados.
6. Prefiere atributos semánticos, ARIA y `data-testid` antes que clases generadas.
7. Adjunta diagnósticos creados con `--debug-safe`, nunca HTML o capturas sin revisar.

Las plataformas cambian sin aviso. Una detección por dominio no garantiza que texto, imágenes y
adjuntos sigan siendo extraíbles; documenta claramente qué se probó en vivo y qué se validó solo
con fixtures.
