# Contribuir

1. Crea un fork.
2. Crea una rama para el cambio.
3. Instala el modo de desarrollo: `pip install -e '.[dev]'`.
4. Ejecuta `pytest` y `ruff check .`.
5. No incluyas enlaces privados, cookies, tokens ni conversaciones reales en los tests.
6. Abre un pull request explicando qué proveedor o selector se ha actualizado.

Los extractores de plataformas cambian con frecuencia. Procura usar atributos semánticos,
`data-testid`, roles ARIA y selectores alternativos antes que clases generadas.
