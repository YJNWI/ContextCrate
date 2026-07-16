# Changelog

## 0.1.2

- Pregunta si el enlace original debe aparecer en la exportación.
- Añade `--hide-source-link` y `--show-source-link` para uso no interactivo.
- En modo privado, el enlace se conserva protegido en memoria y solo se reconstruye temporalmente al navegar.
- En modo privado, Chromium usa un contexto efímero sin historial ni perfil persistente.
- El enlace original se omite de HTML, PDF, Markdown, TXT y JSON.
- El modo de diagnóstico se desactiva automáticamente cuando podría revelar el enlace.
- Añade una huella SHA-256 no reversible para identificar internamente el origen sin mostrarlo.

## 0.1.1

- Corrige mensajes cortos duplicados en exportaciones de Gemini.
- Elimina etiquetas de interfaz como «Tú dijiste» del contenido exportado.
- Intenta recuperar el título real de la conversación antes de usar el título genérico de la web.
- Mantiene la deduplicación conservadora para no borrar repeticiones legítimas separadas por otro turno.
