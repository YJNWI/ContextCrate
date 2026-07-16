from __future__ import annotations

import html
import json
from pathlib import Path

from bs4 import BeautifulSoup

from .models import Conversation, Message, RemoteAsset


CSS = r"""
:root {
  color-scheme: light dark;
  --bg: #f4f5f7;
  --panel: #ffffff;
  --text: #17191c;
  --muted: #657080;
  --user: #e8f0ff;
  --assistant: #f1f1f4;
  --unknown: #fff4d6;
  --border: #d9dde4;
  --accent: #315efb;
  --code: #111318;
  --code-text: #f6f7f9;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #101216;
    --panel: #171a20;
    --text: #f2f3f5;
    --muted: #a1a8b3;
    --user: #182844;
    --assistant: #20242b;
    --unknown: #3b321d;
    --border: #303640;
    --accent: #8aa4ff;
    --code: #090a0c;
    --code-text: #f6f7f9;
  }
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font: 16px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
a { color: var(--accent); overflow-wrap: anywhere; }
header {
  position: sticky;
  top: 0;
  z-index: 5;
  padding: 18px max(20px, calc((100vw - 980px) / 2));
  border-bottom: 1px solid var(--border);
  background: color-mix(in srgb, var(--panel) 94%, transparent);
  backdrop-filter: blur(16px);
}
header h1 { margin: 0 0 4px; font-size: 22px; }
.meta { color: var(--muted); font-size: 13px; overflow-wrap: anywhere; }
.toolbar { margin-top: 12px; display: flex; gap: 8px; }
.search {
  width: min(460px, 100%);
  padding: 10px 12px;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: var(--bg);
  color: var(--text);
}
main { width: min(980px, calc(100% - 28px)); margin: 28px auto 80px; }
.message {
  margin: 0 0 20px;
  padding: 18px 20px;
  border: 1px solid var(--border);
  border-radius: 16px;
  background: var(--assistant);
  box-shadow: 0 2px 10px rgb(0 0 0 / 5%);
}
.message.user { background: var(--user); margin-left: min(10%, 90px); }
.message.assistant { margin-right: min(4%, 40px); }
.message.unknown { background: var(--unknown); }
.message-head { display: flex; gap: 12px; align-items: baseline; margin-bottom: 10px; }
.message-head strong { font-size: 15px; }
.message-head span { color: var(--muted); font-size: 12px; }
.content { overflow-wrap: anywhere; }
.content > :first-child { margin-top: 0; }
.content > :last-child { margin-bottom: 0; }
.content img, .asset-image {
  display: block;
  max-width: 100%;
  max-height: 780px;
  object-fit: contain;
  margin: 14px 0;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: var(--panel);
}
pre {
  overflow-x: auto;
  padding: 14px;
  border-radius: 10px;
  background: var(--code);
  color: var(--code-text);
  white-space: pre-wrap;
}
code { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }
table { border-collapse: collapse; width: 100%; display: block; overflow-x: auto; }
th, td { border: 1px solid var(--border); padding: 7px 9px; text-align: left; }
blockquote { margin-left: 0; padding-left: 14px; border-left: 4px solid var(--border); color: var(--muted); }
.asset-card {
  margin-top: 12px;
  padding: 12px;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: color-mix(in srgb, var(--panel) 70%, transparent);
}
.asset-error { color: #b42318; }
.empty { padding: 30px; text-align: center; color: var(--muted); }
footer { text-align: center; color: var(--muted); font-size: 12px; margin-top: 36px; }
@media print {
  header { position: static; backdrop-filter: none; }
  .toolbar { display: none; }
  body { background: white; color: black; }
  main { width: 100%; margin: 15px 0; }
  .message { break-inside: avoid; box-shadow: none; }
  a { color: black; text-decoration: none; }
}
"""

JS = r"""
const search = document.getElementById('search');
search?.addEventListener('input', () => {
  const needle = search.value.toLocaleLowerCase();
  for (const message of document.querySelectorAll('.message')) {
    message.hidden = needle && !message.innerText.toLocaleLowerCase().includes(needle);
  }
});
"""


def _safe_message_html(message: Message, self_contained: bool) -> str:
    raw = message.html.strip()
    if not raw:
        raw = "<p>" + html.escape(message.text).replace("\n", "<br>") + "</p>"

    soup = BeautifulSoup(raw, "lxml")
    root = soup.body or soup
    for tag in root.find_all(["script", "style", "iframe", "form", "input", "textarea", "button"]):
        tag.decompose()
    for tag in root.find_all(True):
        for attribute in list(tag.attrs):
            if attribute.lower().startswith("on"):
                del tag.attrs[attribute]

    for asset in message.assets:
        target = asset.data_uri if self_contained else asset.local_path
        if not target:
            continue
        for tag in root.find_all(src=asset.url):
            tag["src"] = target
        for tag in root.find_all(href=asset.url):
            tag["href"] = target
            if asset.kind == "attachment":
                tag["download"] = Path(asset.local_path or asset.download_name or "adjunto").name

    return "".join(str(child) for child in root.contents)


def _asset_extra(asset: RemoteAsset, message_html: str, self_contained: bool) -> str:
    if asset.error:
        return (
            '<div class="asset-card asset-error">No se pudo guardar este recurso: '
            + html.escape(asset.error)
            + "</div>"
        )
    target = asset.data_uri if self_contained else asset.local_path
    if not target or asset.url in message_html:
        return ""
    label = asset.alt or Path(asset.local_path or asset.download_name or "recurso").name
    if asset.kind == "image":
        return (
            '<figure class="asset-card"><img class="asset-image" src="'
            + html.escape(target, quote=True)
            + '" alt="'
            + html.escape(label, quote=True)
            + '"><figcaption>'
            + html.escape(label)
            + "</figcaption></figure>"
        )
    return (
        '<div class="asset-card">📎 <a download href="'
        + html.escape(target, quote=True)
        + '">'
        + html.escape(label)
        + "</a></div>"
    )


def _origin_html(conversation: Conversation) -> str:
    if conversation.show_source_url and conversation.source_url:
        visible = html.escape(conversation.source_url)
        href = html.escape(conversation.source_url, quote=True)
        return f'<div class="meta">Origen: <a href="{href}">{visible}</a></div>'
    return '<div class="meta">Origen: oculto por privacidad</div>'


def render_html(conversation: Conversation, self_contained: bool = False) -> str:
    cards: list[str] = []
    for message in conversation.messages:
        original_html = message.html
        body = _safe_message_html(message, self_contained=self_contained)
        extras = "".join(
            _asset_extra(asset, original_html, self_contained=self_contained)
            for asset in message.assets
        )
        cards.append(
            f'''<article class="message {html.escape(message.role)}" data-index="{message.index}">
              <div class="message-head"><strong>{html.escape(message.author)}</strong>
              <span>Mensaje {message.index}</span></div>
              <div class="content">{body}</div>{extras}
            </article>'''
        )

    if not cards:
        cards.append(
            '<div class="empty">No se encontraron mensajes. Prueba a ejecutar de nuevo con '
            '<code>--login</code> o <code>--debug</code>.</div>'
        )

    csp = (
        "default-src 'none'; img-src 'self' data: blob:; media-src 'self' data:; "
        "object-src 'self' data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
        "font-src data:; connect-src 'none'; frame-src 'none';"
    )
    return f'''<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="{csp}">
  <title>{html.escape(conversation.title)}</title>
  <style>{CSS}</style>
</head>
<body>
<header>
  <h1>{html.escape(conversation.title)}</h1>
  <div class="meta">Proveedor: {html.escape(conversation.provider)} · Exportado: {html.escape(conversation.exported_at)}</div>
  {_origin_html(conversation)}
  <div class="toolbar"><input id="search" class="search" type="search" placeholder="Buscar dentro de la conversación…"></div>
</header>
<main>
{''.join(cards)}
<footer>Copia estática de solo lectura generada por AIChatArchive. No permite continuar la conversación.</footer>
</main>
<script>{JS}</script>
</body>
</html>'''


def render_markdown(conversation: Conversation) -> str:
    origin = conversation.source_url if conversation.show_source_url else "Oculto por privacidad"
    lines = [
        f"# {conversation.title}",
        "",
        f"- Proveedor: {conversation.provider}",
        f"- Origen: {origin}",
        f"- Exportado: {conversation.exported_at}",
        "",
    ]
    for message in conversation.messages:
        lines.extend([f"## {message.author} · Mensaje {message.index}", "", message.text, ""])
        for asset in message.assets:
            if asset.error:
                lines.extend([f"> Recurso no descargado: {asset.error}", ""])
            elif asset.kind == "image" and asset.local_path:
                lines.extend([f"![{asset.alt or 'Imagen'}]({asset.local_path})", ""])
            elif asset.local_path:
                lines.extend([f"[Adjunto: {asset.alt or Path(asset.local_path).name}]({asset.local_path})", ""])
    return "\n".join(lines).rstrip() + "\n"


def render_text(conversation: Conversation) -> str:
    origin = conversation.source_url if conversation.show_source_url else "Oculto por privacidad"
    lines = [
        "=" * 72,
        conversation.title,
        f"Proveedor: {conversation.provider}",
        f"Origen: {origin}",
        f"Exportado: {conversation.exported_at}",
        "=" * 72,
        "",
    ]
    for message in conversation.messages:
        lines.extend([f"[{message.author.upper()} · MENSAJE {message.index}]", message.text, ""])
        for asset in message.assets:
            if asset.local_path:
                lines.append(f"[{asset.kind.upper()}] {asset.local_path}")
            elif asset.error:
                lines.append(f"[RECURSO NO DESCARGADO] {asset.error}")
        lines.append("")
    return "\n".join(lines)


def write_json(conversation: Conversation, path: Path) -> None:
    path.write_text(json.dumps(conversation.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
