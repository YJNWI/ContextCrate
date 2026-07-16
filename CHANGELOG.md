# Changelog

## 0.2.0

- Identidad pública: **ContextCrate — Private AI Chat Archive & Context Transfer**.

- El proyecto pasa a llamarse **ContextCrate** para diferenciarse de productos existentes.
- Añade el modo `context` y `PAQUETE_CONTEXTO_IA/` con conversación Markdown, instrucciones,
  manifest, imágenes y adjuntos.
- Mantiene temporalmente el comando `aichatarchive` como alias de compatibilidad.
- Añade `--debug-safe`, que guarda estructura DOM sin texto, capturas ni URLs completas.
- Añade evaluación de calidad y `ADVERTENCIAS_EXTRACCION.txt` cuando el resultado parece incompleto.
- Añade `--strict` para cancelar ante problemas críticos.
- Documenta con precisión el alcance del modo privado y del procesamiento local.
- Añade tabla de compatibilidad verificada, exportación ficticia de ejemplo y vista previa.
- Añade Dependabot, CodeQL y formularios de issues específicos para cambios de proveedor.
- Amplía los tests para paquetes de contexto, multimedia, diagnósticos, calidad, privacidad y alias.

## 0.1.4

- Refuerza el modo privado: protege también la URL final tras redirecciones.
- Redacta el enlace original y la URL final dentro de títulos, mensajes y HTML extraído.
- Escanea todos los archivos antes de crear el ZIP y elimina una exportación parcial si detecta una fuga.
- Deja de guardar la huella SHA-256 del enlace en JSON.
- Oculta detalles de errores de navegación que podrían incluir la URL privada.
- Añade `PRIVACIDAD.txt` a las exportaciones privadas verificadas.
- Añade detección para Grok, DeepSeek, Mistral Le Chat, Poe, Meta AI y HuggingChat.
- Mejora la detección de roles mediante atributos de elementos ancestros.
- Evita avatares, iconos y logotipos pequeños al recuperar imágenes.
- Añade `--version` y `--open`.
