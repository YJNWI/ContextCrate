# ContextCrate

### Private AI Chat Archive & Context Transfer

**Local processing. Offline archives. Portable context.**

[![tests](https://github.com/YJNWI/ContextCrate/actions/workflows/tests.yml/badge.svg)](https://github.com/YJNWI/ContextCrate/actions/workflows/tests.yml)
[![CodeQL](https://github.com/YJNWI/ContextCrate/actions/workflows/codeql.yml/badge.svg)](https://github.com/YJNWI/ContextCrate/actions/workflows/codeql.yml)
[![release](https://img.shields.io/github/v/release/YJNWI/ContextCrate?include_prereleases)](https://github.com/YJNWI/ContextCrate/releases)
[![license](https://img.shields.io/github/license/YJNWI/ContextCrate)](LICENSE)
[![python](https://img.shields.io/badge/Python-3.11%2B-blue)](pyproject.toml)

**Exporta, conserva, comparte y continúa tus conversaciones de IA de forma privada.**

ContextCrate abre un enlace compartido con Chromium, detecta la plataforma, extrae los mensajes y
descarga las imágenes y adjuntos recuperables. Después crea una copia offline, estática y sin caja
de escritura, además de un paquete preparado para entregar el contexto a otra IA.

> Proyecto anteriormente llamado **AIChatArchive**. La versión 0.2.0 introduce el nuevo nombre y
> mantiene temporalmente el comando antiguo como alias.

![Vista previa de una exportación de ContextCrate](docs/demo-preview.svg)

> Estado: **Alpha**. Las plataformas cambian su HTML sin aviso. Revisa siempre la exportación,
> especialmente cuando una compatibilidad figure como experimental.

## Por qué usarlo

### Compartir un chat sin dar acceso al original

La persona que recibe la exportación puede leer mensajes, imágenes y adjuntos sin iniciar sesión y
sin conexión a Internet. La copia no incluye compositor ni botón de envío y no permite modificar o
continuar el chat original.

Como cualquier archivo local, su propia copia podría editarse con herramientas externas.
`SHA256SUMS.txt` permite detectar modificaciones posteriores.

### Pasar el contexto a otra IA

El modo **Paquete para otra IA** genera `PAQUETE_CONTEXTO_IA/` con:

```text
PAQUETE_CONTEXTO_IA/
├── LEEME_PRIMERO.txt
├── INSTRUCCION_PARA_LA_OTRA_IA.txt
├── conversacion.md
├── manifest.json
├── imagenes/
└── adjuntos/
```

Puedes adjuntar esos archivos a otro chat para continuar un proyecto en otra plataforma, conservar
decisiones y requisitos o superar un límite de contexto. La IA receptora solo podrá procesar los
formatos y la cantidad de información que admita su propio modelo.

## Resultado generado

```text
Proveedor_Titulo_20260716_230000/
├── ABRIR_CONVERSACION.html
├── CONVERSACION_UN_SOLO_ARCHIVO.html
├── conversacion.pdf
├── conversacion.md
├── conversacion.txt
├── conversacion.json
├── SHA256SUMS.txt
├── PRIVACIDAD.txt                 # modo privado
├── ADVERTENCIAS_EXTRACCION.txt    # solo cuando se detectan riesgos
├── PAQUETE_CONTEXTO_IA/           # modo context
├── imagenes/
└── adjuntos/
```

- `ABRIR_CONVERSACION.html`: HTML ligero que usa las carpetas locales.
- `CONVERSACION_UN_SOLO_ARCHIVO.html`: incrusta recursos como Base64 y puede enviarse solo.
- `conversacion.pdf`: copia fija para lectura e impresión.
- `conversacion.md`: formato recomendado para entregar texto a otra IA.

Los HTML aplican una política de seguridad que bloquea conexiones automáticas de red.

## Compatibilidad

| Plataforma | Detección | Texto | Imágenes/adjuntos | Comprobación actual |
|---|---:|---:|---:|---|
| Google Gemini | Sí | Sí | Inicial | Probada en vivo en macOS |
| OpenAI ChatGPT | Sí | Experimental | Experimental | Detección automatizada; prueba en vivo pendiente |
| Anthropic Claude | Sí | Experimental | Experimental | Detección automatizada; prueba en vivo pendiente |
| Perplexity | Sí | Experimental | Experimental | Detección automatizada; prueba en vivo pendiente |
| Microsoft Copilot | Sí | Experimental | Experimental | Detección automatizada; prueba en vivo pendiente |
| Grok, DeepSeek, Mistral, Poe, Meta AI, HuggingChat | Sí | Experimental | Experimental | Detección y extractor genérico |
| Otras webs | Genérica | Experimental | Experimental | Sin garantía |

**Detectar un dominio no garantiza una exportación completa.** Usa `--debug-safe` y abre un issue
cuando una plataforma cambie.

## Instalación rápida en macOS

```bash
git clone https://github.com/YJNWI/ContextCrate.git
cd ContextCrate
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e .
python -m playwright install chromium
contextcrate --version
```

También puedes ejecutar `INSTALAR_MAC.command` y después `ABRIR_CONTEXTCRATE.command`.

## Uso interactivo

```bash
contextcrate
```

El programa pregunta:

1. El enlace de la conversación.
2. Si el enlace original debe aparecer en los archivos.
3. Qué paquete quieres generar.

### Modos

```bash
contextcrate "URL" --mode share
contextcrate "URL" --mode complete
contextcrate "URL" --mode context
```

- `share`: HTML offline, HTML único, PDF, multimedia y ZIP.
- `complete`: añade JSON, Markdown y TXT.
- `context`: añade el paquete para transferir la conversación a otra IA.

También puedes añadir `--context-pack` a cualquier modo.

## Privacidad

ContextCrate no envía la conversación a un servidor propio ni a un servicio intermediario. El
navegador sí debe conectarse a la plataforma original y a los dominios que esta utiliza para servir
sus recursos.

```bash
contextcrate "URL" --hide-source-link
```

El modo privado:

- omite el enlace original de HTML, PDF, Markdown, TXT, JSON y manifest;
- protege el enlace en memoria hasta que Chromium necesita abrirlo;
- usa un contexto de navegador efímero sin perfil persistente;
- protege también la URL final después de redirecciones;
- escanea todos los archivos antes de crear el ZIP;
- cancela y elimina la exportación parcial si detecta el enlace.

No promete anonimato frente al proveedor ni borrado forense de copias temporales internas de
Python, Playwright, macOS o Chromium.

## Diagnóstico seguro

```bash
contextcrate "URL" --debug-safe
```

Guarda una estructura limitada del DOM y un resumen técnico sin texto de la conversación,
capturas, valores de formularios ni URLs completas. Sigue siendo recomendable revisarlo antes de
publicarlo.

`--debug` guarda la página y captura originales y puede contener datos sensibles. En modo privado
se desactiva automáticamente.

## Comprobación de extracción

ContextCrate avisa cuando encuentra cero o muy pocos mensajes, roles desconocidos, duplicados,
recursos fallidos o un extractor genérico. La exportación incluye `ADVERTENCIAS_EXTRACCION.txt`.

Para cancelar ante problemas críticos:

```bash
contextcrate "URL" --strict
```

## Más ejemplos

```bash
# Conversación que exige iniciar sesión
contextcrate "URL" --login

# Ocultar navegador
contextcrate "URL" --headless

# Carpeta de salida distinta
contextcrate "URL" --output ~/Desktop/ChatsGuardados

# No generar PDF o ZIP
contextcrate "URL" --no-pdf --no-zip

# Abrir el HTML al terminar
contextcrate "URL" --open
```

## Demostración ficticia

`examples/demo_export/` contiene una conversación inventada y sin datos personales para revisar el
formato de salida. No utiliza contenido de usuarios reales.

## Desarrollo

```bash
pip install -e '.[dev]'
pytest -q
ruff check .
```

El repositorio incluye Dependabot, CodeQL y formularios para errores y cambios de proveedor.
Consulta [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md) y
[MIGRACION_DESDE_AICHATARCHIVE.md](MIGRACION_DESDE_AICHATARCHIVE.md).

## Independencia

ContextCrate es un proyecto independiente y no está afiliado, patrocinado ni aprobado por OpenAI,
Google, Anthropic, Microsoft, Perplexity, xAI ni las demás plataformas compatibles.

## Licencia

MIT. Consulta [LICENSE](LICENSE).
