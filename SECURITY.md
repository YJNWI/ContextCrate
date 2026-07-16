# Seguridad y privacidad

ContextCrate procesa la conversación en el ordenador del usuario. No utiliza un servidor propio
ni un servicio intermediario para interpretar el chat. Chromium sí se conecta a la plataforma
original y a los dominios que esta utiliza para servir imágenes y adjuntos.

## Qué protege el modo privado

`--hide-source-link` evita que el enlace original y la URL final tras redirecciones aparezcan en
los archivos exportados. Usa un contexto de Chromium efímero y escanea la exportación antes de
crear el ZIP.

Esto no equivale a anonimato frente a la plataforma original ni promete borrado forense de copias
temporales internas de Python, Playwright, el sistema operativo o Chromium.

## Diagnósticos

- `--debug` guarda HTML y captura originales. Pueden contener la conversación completa.
- `--debug-safe` guarda una estructura limitada del DOM sin texto, formularios, capturas ni URLs
  completas. Revísala igualmente antes de publicarla.

## Datos sensibles

- No publiques enlaces de conversaciones privadas.
- `.browser-profile/` puede contener cookies de sesión y está excluida de Git.
- `exports/` puede contener conversaciones, imágenes y documentos personales y está excluida de Git.
- Una copia HTML es de solo lectura desde su interfaz, pero cualquier archivo local puede editarse
  con herramientas externas. Las sumas SHA-256 permiten detectar cambios.

## Informar de una vulnerabilidad

Utiliza la sección **Security** del repositorio. No abras un issue público con tokens, cookies,
credenciales, conversaciones privadas o capturas sensibles.
