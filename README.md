# AIChatArchive

Exportador local de conversaciones de IA a archivos **offline**, estáticos y de solo lectura.

Pega un enlace compartido de ChatGPT, Gemini, Claude, Perplexity, Copilot u otra web de IA. El
programa abre la página con Chromium mediante Playwright, detecta el proveedor, extrae la
conversación, descarga las imágenes y los adjuntos que pueda recuperar y crea un paquete que se
puede leer sin conexión.

> Estado: **alpha**. Las plataformas cambian su HTML con frecuencia. Los adaptadores principales
> incluyen varios selectores alternativos y un extractor genérico, pero pueden necesitar ajustes.

## Qué genera

La exportación predeterminada crea una carpeta y un ZIP con esta estructura aproximada:

```text
Proveedor_Titulo_20260716_230000/
├── ABRIR_CONVERSACION.html
├── CONVERSACION_UN_SOLO_ARCHIVO.html
├── conversacion.pdf
├── conversacion.md
├── conversacion.txt
├── conversacion.json
├── SHA256SUMS.txt
├── imagenes/
│   ├── usuario_001_001.jpg
│   └── ia_002_002.png
└── adjuntos/
    └── documento.pdf
```

### Dos HTML diferentes

- `ABRIR_CONVERSACION.html`: usa las carpetas locales `imagenes/` y `adjuntos/`. Es la opción más
  ligera y recomendable dentro del ZIP.
- `CONVERSACION_UN_SOLO_ARCHIVO.html`: incrusta imágenes y adjuntos como datos Base64. Es más
  grande, pero puedes enviar **un solo archivo**.

Ambos son estáticos: no tienen caja de escritura, botón de envío, cookies ni credenciales. El
contenido puede buscarse desde la barra superior y se puede imprimir. El HTML usa una política de
seguridad que bloquea conexiones de red automáticas.

## Proveedores

Detección incluida para:

- OpenAI ChatGPT
- Google Gemini
- Anthropic Claude
- Perplexity
- Microsoft Copilot
- Proveedor desconocido mediante extractor genérico

La detección automática no significa que cualquier web vaya a extraerse perfectamente. Cada
plataforma usa una estructura distinta y puede cambiarla sin aviso.

## Casos de uso principales

### Compartir una conversación sin dar acceso al chat original

AIChatArchive permite convertir una conversación de IA en una copia estática,
offline y de solo lectura desde su interfaz.

Esto resulta especialmente útil cuando quieres compartir un chat con otra
persona sin darle acceso a tu cuenta ni permitirle continuar la conversación.

La persona que recibe la exportación puede:

- Leer todos los mensajes.
- Consultar las imágenes y archivos adjuntos incluidos.
- Abrir la conversación sin conexión a Internet.
- Buscar contenido dentro del documento.
- Conservar una copia aunque el enlace original deje de funcionar.

La copia exportada:

- No incluye un cuadro para escribir.
- No tiene botón para enviar mensajes.
- No permite continuar la conversación.
- No proporciona acceso a la cuenta del propietario.
- No permite modificar el chat original.

> **Nota:** como ocurre con cualquier archivo local, una persona con las
> herramientas adecuadas podría modificar manualmente su propia copia del
> HTML, Markdown o PDF. Esto nunca modifica la conversación original.
> Los archivos de integridad SHA-256 permiten detectar cambios en el paquete
> exportado.

### Trasladar el contexto de un chat a otra IA

También puedes usar AIChatArchive para guardar una conversación completa como
un conjunto de archivos y entregársela después a otro asistente de IA.

Por ejemplo:

1. Exporta la conversación en modo **Archivo completo**.
2. Abre un nuevo chat en otra plataforma.
3. Adjunta `conversacion.md`, `conversacion.pdf`,
   `CONVERSACION_UN_SOLO_ARCHIVO.html` o los archivos que necesites.
4. Pide a la nueva IA que lea la conversación y la utilice como contexto.

Ejemplo de instrucción:

> Lee la conversación adjunta y úsala como contexto de partida. Respeta las
> decisiones, requisitos, datos y avances ya establecidos. Antes de continuar,
> resume brevemente lo que has entendido.

Esto permite:

- Continuar un proyecto en otra plataforma de IA.
- Cambiar de modelo sin perder el trabajo anterior.
- Entregar el historial completo a otra persona o equipo.
- Conservar decisiones, requisitos, código, imágenes y documentos.
- Crear una copia de seguridad portátil de conversaciones importantes.

La cantidad de información que la nueva IA pueda procesar dependerá de los
formatos de archivo que admita y del límite de contexto del modelo. Para chats
muy largos, `conversacion.md` suele ser el formato más fácil de interpretar.
Las imágenes y adjuntos pueden subirse junto a él cuando sean necesarios.

## Instalación en macOS

### 1. Comprobar Python

Abre Terminal y ejecuta:

```bash
python3 --version
```

Necesitas Python 3.11 o posterior. Si no lo tienes, instala Python desde python.org o con Homebrew:

```bash
brew install python
```

### 2. Descargar el proyecto

Cuando esté en GitHub:

```bash
git clone https://github.com/YJNWI/AIChatArchive.git
cd AIChatArchive
```

Mientras lo pruebas desde un ZIP:

```bash
cd ~/Downloads
unzip AIChatArchive.zip
cd AIChatArchive
```

### 3. Crear un entorno virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Cuando el entorno esté activo verás `(.venv)` al principio de la línea de Terminal.

### 4. Instalar el programa

```bash
python -m pip install --upgrade pip
pip install -e .
```

### 5. Instalar Chromium para Playwright

```bash
python -m playwright install chromium
```

## Primer uso

Ejecuta:

```bash
aichatarchive
```

El programa te pedirá el enlace, si quieres mostrar u ocultar ese enlace en la copia y el tipo de paquete. También puedes pasar el enlace directamente:

```bash
aichatarchive "https://share.gemini.google/XXXXXXXX"
```

### Ocultar el enlace original

Cuando respondas **No** a la pregunta sobre el enlace, AIChatArchive activa el modo privado:

- no muestra ni guarda el enlace original en HTML, PDF, Markdown, TXT o JSON;
- lo mantiene protegido en memoria y solo lo reconstruye temporalmente para abrir la página;
- usa un Chromium efímero que no escribe historial, cookies ni la URL en `.browser-profile/`;
- guarda únicamente una huella SHA-256 no reversible en el JSON completo;
- desactiva `--debug`, porque una captura o el HTML original podrían volver a mostrar el enlace.

Para elegirlo directamente desde Terminal:

```bash
aichatarchive "URL" --hide-source-link
aichatarchive "URL" --show-source-link
```

El navegador necesita recibir la URL en texto normal durante el instante de navegación. Python y Chromium pueden crear copias temporales internas, por lo que no se promete borrado forense de la memoria; el objetivo es evitar que el enlace quede expuesto en archivos, mensajes de Terminal, historial o perfiles persistentes.

La ventana de Chromium se abre de forma visible por defecto. Esto facilita comprobar que la
conversación se ha cargado y suele funcionar mejor que el modo invisible.

Los resultados aparecen en:

```text
./exports/
```

## Ejemplos

### Exportación completa

```bash
aichatarchive "https://chatgpt.com/share/XXXXXXXX" --mode complete
```

### Paquete sencillo para compartir

```bash
aichatarchive "https://claude.ai/share/XXXXXXXX" --mode share
```

### Conversación privada o página que exige iniciar sesión

```bash
aichatarchive "https://gemini.google.com/app/XXXXXXXX" --login
```

Se abrirá Chromium. Inicia sesión manualmente, deja la conversación visible y vuelve a Terminal
para pulsar Intro. La sesión se conserva localmente en `.browser-profile/`.

### Ejecutar sin mostrar el navegador

```bash
aichatarchive "URL" --headless
```

### Guardar diagnóstico cuando una plataforma cambie

```bash
aichatarchive "URL" --login --debug
```

Esto añade una captura y el HTML renderizado dentro de `diagnostico/`. Revísalos antes de
compartirlos porque pueden contener datos de la conversación.

### Elegir otra carpeta de salida

```bash
aichatarchive "URL" --output ~/Desktop/ChatsGuardados
```

### No generar PDF

```bash
aichatarchive "URL" --no-pdf
```

### No generar ZIP

```bash
aichatarchive "URL" --no-zip
```

### No crear el HTML autocontenido grande

```bash
aichatarchive "URL" --no-single-file
```

## Privacidad

AIChatArchive no usa Jina, APIs de terceros ni un servidor propio. El navegador se conecta a la
plataforma original y a los dominios desde los que esa plataforma sirve sus imágenes y adjuntos.

El modo `--hide-source-link` evita que el enlace de la conversación aparezca en los archivos
exportados y abre la página en un contexto efímero. El enlace se protege mientras lo mantiene el
proceso y se reconstruye solo para las operaciones que necesariamente requieren navegar a él.

La carpeta `.browser-profile/` puede guardar cookies de inicio de sesión. Está incluida en
`.gitignore`; no la publiques ni la envíes a otras personas.

Un enlace compartido sigue teniendo la privacidad que le haya dado la plataforma original. Si es
público, cualquiera que lo tenga puede abrirlo hasta que lo revoques.

## Solo lectura e integridad

La copia exportada no permite escribir ni continuar el chat. No concede acceso a tu cuenta y no
contiene una sesión funcional. Como cualquier archivo local, alguien con herramientas externas
puede modificar su propia copia. `SHA256SUMS.txt` permite detectar cambios posteriores.

Para comprobar los hashes en macOS desde dentro de la carpeta exportada:

```bash
shasum -a 256 -c SHA256SUMS.txt
```

## Subir el proyecto a GitHub

1. Crea un repositorio vacío en GitHub llamado `AIChatArchive`.
2. Dentro de la carpeta del proyecto ejecuta:

```bash
git init
git add .
git commit -m "Primera versión de AIChatArchive"
git branch -M main
git remote add origin https://github.com/YJNWI/AIChatArchive.git
git push -u origin main
```


No subas:

- `.browser-profile/`
- `.venv/`
- `exports/`
- conversaciones reales
- cookies, tokens o credenciales

Ya están excluidos por `.gitignore`.

## Desarrollo

```bash
source .venv/bin/activate
pip install -e '.[dev]'
pytest
ruff check .
```

La detección de proveedores está en `src/aichatarchive/providers.py`. La extracción profunda de DOM
y Shadow DOM está en `src/aichatarchive/browser.py`.

## Limitaciones conocidas

- Las páginas pueden cambiar sus selectores y romper parcialmente un adaptador.
- Recursos con URLs caducadas, DRM, canvas, vídeo protegido o permisos especiales pueden no
  descargarse.
- Una conversación muy grande con muchos archivos puede producir un HTML autocontenido enorme.
- El extractor genérico es una red de seguridad, no una garantía de compatibilidad perfecta.
- Los enlaces externos citados en una respuesta se conservan, pero naturalmente requieren Internet
  para abrirse. El texto, las imágenes descargadas y los adjuntos guardados sí funcionan offline.

## Uso responsable

Exporta únicamente conversaciones y archivos a los que tengas derecho de acceso. Respeta la
privacidad de otras personas, los términos de cada plataforma y los derechos de autor.

## Licencia

MIT.
