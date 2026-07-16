from __future__ import annotations

import base64
import time
from pathlib import Path
from typing import Any

from playwright.sync_api import (
    Browser,
    Page,
    Playwright,
    TimeoutError as PlaywrightTimeoutError,
)

from .models import Conversation, Message, RemoteAsset
from .privacy import ProtectedURL
from .providers import GENERIC_PROVIDER, ProviderSpec, detect_provider


EXTRACT_SCRIPT = r"""
(args) => {
  const spec = args.spec;

  const BLOCKED_TAGS = new Set([
    'SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'BUTTON', 'NAV', 'HEADER', 'FOOTER',
    'INPUT', 'TEXTAREA', 'SELECT', 'OPTION', 'SVG', 'PATH'
  ]);

  const UI_LABELS = new Set([
    'tú dijiste',
    'tu dijiste',
    'you said',
    'usuario',
    'user',
    'gemini dijo',
    'gemini said',
    'respuesta de gemini',
    'assistant',
    'claude said',
    'claude respondió',
    'chatgpt said',
    'copilot said',
    'perplexity said',
    'grok said',
    'deepseek said',
    'le chat said',
  ]);

  const GENERIC_TITLES = new Set([
    'gemini',
    'gemini: acceso directo a la ia de google',
    'gemini - direct access to google ai',
    'chatgpt',
    'claude',
    'perplexity',
    'microsoft copilot',
    'grok',
    'deepseek',
    'mistral le chat',
    'poe',
    'meta ai',
    'huggingchat',
    'conversación de ia',
    'conversation with ai',
  ]);

  function cleanText(value) {
    return (value || '')
      .replace(/\u00a0/g, ' ')
      .replace(/[ \t]+\n/g, '\n')
      .replace(/\n[ \t]+/g, '\n')
      .replace(/\n{3,}/g, '\n\n')
      .trim();
  }

  function normalizedLabel(value) {
    return cleanText(value)
      .toLocaleLowerCase()
      .replace(/[.:：]+$/g, '')
      .trim();
  }

  function isUiLabelElement(node) {
    if (!(node instanceof Element)) return false;
    if (node.querySelector && node.querySelector('img, video, audio, a[href]')) return false;
    const label = normalizedLabel(node.innerText || node.textContent || '');
    if (!label || !UI_LABELS.has(label)) return false;

    // No elimines una respuesta real solo porque coincide literalmente con una
    // etiqueta de interfaz (por ejemplo, un párrafo cuyo texto sea "Assistant").
    // Las etiquetas visibles de autor suelen ser elementos breves o llevar un
    // nombre de clase/atributo que indique su función.
    const marker = [
      node.tagName || '',
      node.className || '',
      node.id || '',
      node.getAttribute('aria-label') || '',
      node.getAttribute('data-testid') || '',
      node.getAttribute('data-test-id') || '',
    ].join(' ').toLowerCase();
    const shortLabelTag = ['SPAN', 'LABEL', 'SMALL'].includes(node.tagName);
    const markedAsLabel = /author|speaker|label|role|heading|said|dijiste|dijo/.test(marker);
    return shortLabelTag || markedAsLabel;
  }

  function visible(el) {
    if (!el || !(el instanceof Element)) return false;
    const style = getComputedStyle(el);
    if (style.display === 'none' || style.visibility === 'hidden' || Number(style.opacity) === 0) {
      return false;
    }
    const rect = el.getBoundingClientRect();
    return rect.width > 0 && rect.height > 0;
  }

  function roots(root, out = []) {
    out.push(root);
    let elements = [];
    try { elements = root.querySelectorAll('*'); } catch (_) {}
    for (const el of elements) {
      if (el.shadowRoot) roots(el.shadowRoot, out);
    }
    return out;
  }

  function queryAllDeep(root, selectors) {
    const result = [];
    const seen = new Set();
    for (const currentRoot of roots(root)) {
      for (const selector of selectors) {
        let found = [];
        try { found = currentRoot.querySelectorAll(selector); } catch (_) {}
        for (const el of found) {
          if (!seen.has(el) && visible(el)) {
            seen.add(el);
            result.push(el);
          }
        }
      }
    }
    return result;
  }

  function firstDeep(root, selectors) {
    const all = queryAllDeep(root, selectors);
    return all.length ? all[0] : null;
  }

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function absolutize(value) {
    if (!value) return '';
    try { return new URL(value, document.baseURI).href; }
    catch (_) { return value; }
  }

  function deepText(el) {
    if (!el) return '';
    let chunks = [];
    function walk(node) {
      if (node.nodeType === Node.TEXT_NODE) {
        const value = node.nodeValue || '';
        if (value.trim()) chunks.push(value);
        return;
      }
      if (!(node instanceof Element) && !(node instanceof ShadowRoot)) return;
      if (node instanceof Element && (BLOCKED_TAGS.has(node.tagName) || isUiLabelElement(node))) {
        return;
      }
      const children = node.shadowRoot ? node.shadowRoot.childNodes : node.childNodes;
      for (const child of children) walk(child);
      if (node instanceof Element && ['P','DIV','LI','PRE','TR','H1','H2','H3','H4','H5','H6','BR'].includes(node.tagName)) {
        chunks.push('\n');
      }
    }
    walk(el);
    return cleanText(chunks.join(''));
  }

  function serializeDeep(el) {
    if (!el) return '';
    function walk(node) {
      if (node.nodeType === Node.TEXT_NODE) return escapeHtml(node.nodeValue || '');
      if (node.nodeType !== Node.ELEMENT_NODE && node.nodeType !== Node.DOCUMENT_FRAGMENT_NODE) return '';
      if (
        node.nodeType === Node.ELEMENT_NODE
        && (BLOCKED_TAGS.has(node.tagName) || isUiLabelElement(node))
      ) return '';

      if (node.nodeType === Node.DOCUMENT_FRAGMENT_NODE) {
        return Array.from(node.childNodes).map(walk).join('');
      }

      let tag = node.tagName.toLowerCase();
      const safeTags = new Set([
        'p','div','span','br','strong','b','em','i','u','s','del','code','pre','blockquote',
        'ul','ol','li','table','thead','tbody','tfoot','tr','th','td','h1','h2','h3','h4','h5','h6',
        'a','img','figure','figcaption','details','summary','hr','sup','sub','mark','kbd'
      ]);
      if (!safeTags.has(tag)) tag = 'div';

      const attrs = [];
      if (tag === 'a') {
        const href = absolutize(node.getAttribute('href') || '');
        if (href) attrs.push(`href="${escapeHtml(href)}"`);
        if (node.hasAttribute('download')) attrs.push('download');
      }
      if (tag === 'img') {
        const src = absolutize(node.currentSrc || node.getAttribute('src') || '');
        if (src) attrs.push(`src="${escapeHtml(src)}"`);
        const alt = node.getAttribute('alt') || node.getAttribute('aria-label') || '';
        if (alt) attrs.push(`alt="${escapeHtml(alt)}"`);
      }
      for (const name of ['colspan', 'rowspan']) {
        const value = node.getAttribute(name);
        if (value) attrs.push(`${name}="${escapeHtml(value)}"`);
      }

      const contentRoot = node.shadowRoot || node;
      const inner = Array.from(contentRoot.childNodes).map(walk).join('');
      if (tag === 'br' || tag === 'hr' || tag === 'img') {
        return `<${tag}${attrs.length ? ' ' + attrs.join(' ') : ''}>`;
      }
      return `<${tag}${attrs.length ? ' ' + attrs.join(' ') : ''}>${inner}</${tag}>`;
    }
    return walk(el);
  }

  function collectAssets(el) {
    const assets = [];
    const seen = new Set();
    if (!el) return assets;

    for (const root of roots(el)) {
      let images = [];
      let links = [];
      try { images = root.querySelectorAll('img'); } catch (_) {}
      try { links = root.querySelectorAll('a[href]'); } catch (_) {}

      for (const image of images) {
        if (!visible(image)) continue;
        const rect = image.getBoundingClientRect();
        const alt = cleanText(image.getAttribute('alt') || image.getAttribute('aria-label') || '');
        const marker = [image.className || '', image.id || '', alt].join(' ').toLowerCase();
        // Evita iconos, avatares y logotipos pequeños de la interfaz.
        if (rect.width <= 48 && rect.height <= 48 && /avatar|logo|icon|profile|account/.test(marker)) continue;
        const srcset = image.getAttribute('srcset') || '';
        const srcsetUrl = srcset.split(',').map(part => part.trim().split(/\s+/)[0]).filter(Boolean).pop() || '';
        const url = absolutize(image.currentSrc || image.getAttribute('src') || srcsetUrl || '');
        if (!url || seen.has('image:' + url)) continue;
        seen.add('image:' + url);
        assets.push({
          url,
          kind: 'image',
          alt,
          download_name: '',
        });
      }

      for (const link of links) {
        const url = absolutize(link.getAttribute('href') || '');
        if (!url || url === location.href || seen.has('attachment:' + url)) continue;
        const pathname = (() => { try { return new URL(url).pathname.toLowerCase(); } catch (_) { return ''; } })();
        const downloadName = link.getAttribute('download') || '';
        const looksLikeFile = Boolean(downloadName) || /\.(pdf|docx?|xlsx?|pptx?|csv|txt|zip|rar|7z|json|xml|md|rtf|pages|numbers|key|mp3|wav|m4a|mp4|mov|webm)(\?|$)/i.test(pathname);
        if (!looksLikeFile) continue;
        seen.add('attachment:' + url);
        assets.push({
          url,
          kind: 'attachment',
          alt: cleanText(link.innerText || link.textContent || ''),
          download_name: downloadName,
        });
      }
    }
    return assets;
  }

  function roleFromElement(el) {
    const values = [];
    let current = el;
    for (let depth = 0; current && depth < 5; depth++, current = current.parentElement) {
      for (const attr of spec.role_attributes || []) {
        const value = current.getAttribute && current.getAttribute(attr);
        if (value) values.push(value);
      }
      values.push(current.className || '');
      values.push(current.id || '');
    }
    const haystack = values.join(' ').toLowerCase();
    if (/\b(user|human|prompt|question|query|you|tú|tu|customer)\b/.test(haystack)) return 'user';
    if (/\b(assistant|model|bot|ai|answer|response|claude|gemini|chatgpt|copilot|grok|deepseek|mistral|poe)\b/.test(haystack)) return 'assistant';
    return 'unknown';
  }

  function buildMessage(el, role) {
    if (!el) return null;
    const text = deepText(el);
    const html = serializeDeep(el);
    const assets = collectAssets(el);
    if (!text && !assets.length) return null;
    return {role, text, html, assets};
  }

  function titleTextFromElement(el) {
    if (!el || !visible(el)) return '';
    return cleanText(el.innerText || el.textContent || '');
  }

  function normalizeTitle(value) {
    return cleanText(value)
      .replace(/\s*[|–—-]\s*Gemini\s*$/i, '')
      .replace(/^Gemini\s*[:|–—-]\s*/i, '')
      .trim();
  }

  function acceptableTitle(value) {
    const title = normalizeTitle(value);
    if (title.length < 3 || title.length > 180) return false;
    if (GENERIC_TITLES.has(title.toLocaleLowerCase())) return false;
    if (/^(sign in|iniciar sesión|google apps|copy public link|report)$/i.test(title)) return false;
    return true;
  }

  function bestTitle(messages) {
    const candidates = [];

    for (const selector of [
      'meta[property="og:title"]',
      'meta[name="twitter:title"]',
      '[data-test-id*="conversation-title"]',
      '[data-testid*="conversation-title"]',
      '[class*="conversation-title"]',
      'main h1',
      'main h2',
      '[role="main"] h1',
      '[role="main"] h2',
      'h1',
      'h2',
    ]) {
      let found = [];
      try { found = document.querySelectorAll(selector); } catch (_) {}
      for (const el of found) {
        const value = el.tagName === 'META'
          ? (el.getAttribute('content') || '')
          : titleTextFromElement(el);
        if (value) candidates.push(value);
      }
    }

    candidates.push(document.title || '');

    for (const candidate of candidates) {
      if (acceptableTitle(candidate)) return normalizeTitle(candidate);
    }

    const firstUser = messages.find(message => message.role === 'user' && message.text);
    if (firstUser) {
      const firstLine = cleanText(firstUser.text).split('\n')[0].slice(0, 100);
      if (firstLine) return firstLine;
    }
    return 'Conversación de IA';
  }

  const messages = [];

  if (spec.mode === 'pairs') {
    const turns = queryAllDeep(document, spec.turn_selectors || []);
    const pairs = [];

    for (const turn of turns) {
      const userEl = firstDeep(turn, spec.user_selectors || []);
      const assistantEl = firstDeep(turn, spec.assistant_selectors || []);
      const userMessage = buildMessage(userEl, 'user');
      const assistantMessage = buildMessage(assistantEl, 'assistant');
      if (userMessage || assistantMessage) {
        pairs.push({turn, userMessage, assistantMessage});
      }
    }

    // Algunas webs exponen simultáneamente el contenedor principal del turno y
    // elementos internos con nombres parecidos. Eso producía mensajes cortos
    // duplicados, por ejemplo un segundo "Hola" al final de una conversación.
    const completeUserTexts = new Set(
      pairs
        .filter(pair => pair.userMessage && pair.assistantMessage)
        .map(pair => pair.userMessage.text)
    );
    const completeAssistantTexts = new Set(
      pairs
        .filter(pair => pair.userMessage && pair.assistantMessage)
        .map(pair => pair.assistantMessage.text)
    );
    const pairFingerprints = new Set();

    for (const pair of pairs) {
      const userText = pair.userMessage ? pair.userMessage.text : '';
      const assistantText = pair.assistantMessage ? pair.assistantMessage.text : '';

      if (!assistantText && userText && completeUserTexts.has(userText)) continue;
      if (!userText && assistantText && completeAssistantTexts.has(assistantText)) continue;

      const fingerprint = `${userText}\u241f${assistantText}`;
      if (pairFingerprints.has(fingerprint)) continue;
      pairFingerprints.add(fingerprint);

      if (pair.userMessage) messages.push(pair.userMessage);
      if (pair.assistantMessage) messages.push(pair.assistantMessage);
    }
  } else {
    const candidates = queryAllDeep(document, spec.message_selectors || []);

    // Los selectores de respaldo pueden encontrar simultáneamente un mensaje y
    // su contenedor exterior (por ejemplo, el artículo completo de ChatGPT).
    // Conserva el candidato más interno para evitar duplicados y texto de UI.
    const innermostCandidates = candidates.filter(candidate =>
      !candidates.some(other => other !== candidate && candidate.contains(other))
    );

    for (const candidate of innermostCandidates) {
      const message = buildMessage(candidate, roleFromElement(candidate));
      if (message) messages.push(message);
    }
  }

  // Deduplicación conservadora para candidatos anidados idénticos.
  // No elimina repeticiones legítimas separadas por otro interlocutor.
  const deduped = [];
  let previousFingerprint = '';
  for (const message of messages) {
    const fingerprint = `${message.role}\n${message.text}`;
    if (fingerprint === previousFingerprint) continue;
    deduped.push(message);
    previousFingerprint = fingerprint;
  }

  return {
    title: bestTitle(deduped),
    url: args.include_url ? location.href : '',
    messages: deduped,
  };
}
"""


class BrowserSession:
    def __init__(
        self,
        playwright: Playwright,
        profile_dir: Path,
        headed: bool = True,
        slow_mo: int = 0,
        private: bool = False,
    ) -> None:
        self.playwright = playwright
        self.profile_dir = profile_dir
        self.headed = headed
        self.private = private
        self.browser: Browser | None = None

        common = {
            "headless": not headed,
            "slow_mo": slow_mo,
            "args": ["--disable-blink-features=AutomationControlled"],
        }
        context_options = {
            "accept_downloads": True,
            "viewport": {"width": 1440, "height": 1000},
        }

        if private:
            # Contexto efímero: no usa el perfil persistente ni conserva historial,
            # cookies o la URL al cerrar el navegador.
            self.browser = playwright.chromium.launch(**common)
            self.context = self.browser.new_context(**context_options)
        else:
            self.context = playwright.chromium.launch_persistent_context(
                user_data_dir=str(profile_dir),
                **common,
                **context_options,
            )

        self.page: Page = self.context.pages[0] if self.context.pages else self.context.new_page()
        self.page.set_default_timeout(30_000)

    def close(self) -> None:
        try:
            self.context.close()
        finally:
            if self.browser is not None:
                self.browser.close()

    def open(self, url: str, login: bool = False) -> str:
        try:
            self.page.goto(url, wait_until="domcontentloaded", timeout=120_000)
        except PlaywrightTimeoutError:
            # Algunas páginas mantienen conexiones abiertas; continuar si el DOM ya existe.
            pass
        self.page.wait_for_timeout(2500)

        if login:
            print("\nEl navegador está abierto. Inicia sesión y deja visible la conversación.")
            input("Pulsa Intro en Terminal cuando esté lista... ")

        self._load_entire_page()
        return self.page.url

    def open_protected(self, protected_url: ProtectedURL, login: bool = False) -> ProtectedURL:
        def navigate(plaintext: str) -> None:
            self.open(plaintext, login=login)

        protected_url.use(navigate)
        # La URL final puede ser distinta por una redirección. Se protege en
        # cuanto Playwright la entrega y no se devuelve como texto normal.
        return ProtectedURL.from_plaintext(self.page.url)

    def _load_entire_page(self) -> None:
        last_height = -1
        stable_rounds = 0
        for _ in range(30):
            height = self.page.evaluate(
                "Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)"
            )
            self.page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
            self.page.wait_for_timeout(500)
            if height == last_height:
                stable_rounds += 1
            else:
                stable_rounds = 0
                last_height = height
            if stable_rounds >= 3:
                break
        self.page.evaluate("window.scrollTo(0, 0)")
        self.page.wait_for_timeout(500)

    def extract(
        self,
        source_url: str,
        spec: ProviderSpec,
        *,
        show_source_url: bool = True,
        sensitive_urls: tuple[ProtectedURL, ...] = (),
    ) -> Conversation:
        payload = {
            "include_url": show_source_url,
            "spec": {
                "mode": spec.mode,
                "turn_selectors": list(spec.turn_selectors),
                "user_selectors": list(spec.user_selectors),
                "assistant_selectors": list(spec.assistant_selectors),
                "message_selectors": list(spec.message_selectors),
                "role_attributes": list(spec.role_attributes),
            }
        }
        result: dict[str, Any] = self.page.evaluate(EXTRACT_SCRIPT, payload)

        # En modo visible se puede usar la redirección para afinar el proveedor.
        # En modo privado ya se detectó con la URL final protegida, por lo que la
        # URL no cruza desde JavaScript al proceso de Python.
        if show_source_url:
            final_spec = detect_provider(result.get("url") or self.page.url)
            if spec.key == "generic" and final_spec.key != "generic":
                spec = final_spec
                payload["spec"].update(
                    {
                        "mode": spec.mode,
                        "turn_selectors": list(spec.turn_selectors),
                        "user_selectors": list(spec.user_selectors),
                        "assistant_selectors": list(spec.assistant_selectors),
                        "message_selectors": list(spec.message_selectors),
                        "role_attributes": list(spec.role_attributes),
                    }
                )
                result = self.page.evaluate(EXTRACT_SCRIPT, payload)

        raw_messages = result.get("messages") or []
        if not raw_messages and spec.key != "generic":
            generic_payload = {
                "include_url": show_source_url,
                "spec": {
                    "mode": GENERIC_PROVIDER.mode,
                    "turn_selectors": list(GENERIC_PROVIDER.turn_selectors),
                    "user_selectors": list(GENERIC_PROVIDER.user_selectors),
                    "assistant_selectors": list(GENERIC_PROVIDER.assistant_selectors),
                    "message_selectors": list(GENERIC_PROVIDER.message_selectors),
                    "role_attributes": list(GENERIC_PROVIDER.role_attributes),
                }
            }
            generic_result = self.page.evaluate(EXTRACT_SCRIPT, generic_payload)
            if generic_result.get("messages"):
                result = generic_result
                raw_messages = result.get("messages") or []

        def redact_sensitive(value: str) -> str:
            result_value = value or ""
            for protected in sensitive_urls:
                result_value = protected.redact(result_value)
            return result_value

        messages: list[Message] = []
        for index, raw in enumerate(raw_messages, start=1):
            role = raw.get("role") or "unknown"
            author = {
                "user": "Usuario",
                "assistant": spec.label,
                "unknown": "No identificado",
            }.get(role, role.title())
            assets: list[RemoteAsset] = []
            for item in raw.get("assets", []):
                remote_url = item.get("url", "")
                if not remote_url:
                    continue
                # Un enlace de origen nunca debe convertirse en adjunto cuando
                # se ha pedido ocultarlo.
                if any(protected.appears_in_text(remote_url) for protected in sensitive_urls):
                    continue
                assets.append(
                    RemoteAsset(
                        url=remote_url,
                        kind=item.get("kind", "image"),
                        alt=redact_sensitive(item.get("alt", "")),
                        download_name=item.get("download_name", ""),
                    )
                )
            messages.append(
                Message(
                    index=index,
                    role=role,
                    author=author,
                    text=redact_sensitive(raw.get("text", "")),
                    html=redact_sensitive(raw.get("html", "")),
                    assets=assets,
                )
            )

        # Si un proveedor no expone roles fiables pero devuelve una secuencia
        # alterna, repara únicamente los desconocidos sin tocar roles seguros.
        for index, message in enumerate(messages):
            if message.role != "unknown":
                continue
            previous = messages[index - 1].role if index > 0 else ""
            following = messages[index + 1].role if index + 1 < len(messages) else ""
            if previous == "user" or following == "user":
                message.role = "assistant"
                message.author = spec.label
            elif previous == "assistant" or following == "assistant":
                message.role = "user"
                message.author = "Usuario"
            elif len(messages) > 1:
                message.role = "user" if index % 2 == 0 else "assistant"
                message.author = "Usuario" if message.role == "user" else spec.label

        title = redact_sensitive((result.get("title") or "Conversación de IA").strip())
        final_url = (result.get("url") or self.page.url) if show_source_url else ""
        return Conversation(
            provider=spec.label,
            title=title,
            source_url=source_url if show_source_url else "",
            final_url=final_url,
            messages=messages,
            show_source_url=show_source_url,
            metadata={
                "provider_key": spec.key,
                "browser_title": title,
                "message_count": len(messages),
                "source_url_hidden": not show_source_url,
            },
        )


    def safe_dom_snapshot(self) -> dict[str, Any]:
        """Devuelve estructura útil para selectores sin texto ni URLs completas."""
        return self.page.evaluate(
            r"""
            () => {
              const allowed = [
                'id', 'class', 'role', 'data-testid', 'data-test-id',
                'data-role', 'data-content', 'data-message-author-role',
                'data-message-role', 'data-author-role'
              ];
              const clean = value => String(value || '')
                .replace(/https?:\/\/[^\s"']+/gi, '[URL_OCULTA]')
                .replace(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/gi, '[EMAIL_OCULTO]')
                .replace(/[0-9a-f]{8}-[0-9a-f-]{27,}/gi, '[UUID_OCULTO]')
                .replace(/[A-Za-z0-9_-]{32,}/g, '[TOKEN_OCULTO]')
                .replace(/\d{5,}/g, '[NUMERO_OCULTO]')
                .slice(0, 300);
              const nodes = [];
              const seenRoots = new Set();
              const visitRoot = root => {
                if (!root || seenRoots.has(root)) return;
                seenRoots.add(root);
                let elements = [];
                try { elements = root.querySelectorAll('*'); } catch (_) {}
                for (const el of elements) {
                  if (nodes.length >= 12000) break;
                  const attrs = {};
                  for (const name of allowed) {
                    const value = el.getAttribute && el.getAttribute(name);
                    if (value) attrs[name] = clean(value);
                  }
                  if (Object.keys(attrs).length || el.shadowRoot) {
                    nodes.push({
                      tag: (el.tagName || '').toLowerCase(),
                      attrs,
                      child_count: el.childElementCount || 0,
                      shadow_root: Boolean(el.shadowRoot),
                    });
                  }
                  if (el.shadowRoot) visitRoot(el.shadowRoot);
                }
              };
              visitRoot(document);
              return {
                schema_version: '1.0',
                title_present: Boolean(document.title),
                node_count: nodes.length,
                truncated: nodes.length >= 12000,
                nodes,
              };
            }
            """
        )

    def screenshot(self, path: Path) -> None:
        self.page.screenshot(path=str(path), full_page=True)

    def fetch_blob(self, url: str) -> tuple[bytes, str]:
        result = self.page.evaluate(
            """
            async (url) => {
              const response = await fetch(url);
              if (!response.ok) throw new Error(`HTTP ${response.status}`);
              const blob = await response.blob();
              const data = await new Promise((resolve, reject) => {
                const reader = new FileReader();
                reader.onload = () => resolve(reader.result);
                reader.onerror = reject;
                reader.readAsDataURL(blob);
              });
              return {data, type: blob.type || response.headers.get('content-type') || ''};
            }
            """,
            url,
        )
        data_uri = result["data"]
        encoded = data_uri.split(",", 1)[1]
        return base64.b64decode(encoded), result.get("type", "")

    def fetch_http(self, url: str) -> tuple[bytes, str]:
        response = self.context.request.get(url, timeout=120_000)
        if response.ok:
            return response.body(), response.headers.get("content-type", "")

        # Algunos recursos aceptan la petición únicamente desde la propia página,
        # con su cabecera Referer, cookies y contexto de origen.
        try:
            return self.fetch_blob(url)
        except Exception as page_error:  # noqa: BLE001 - se conserva el error HTTP original.
            raise RuntimeError(
                f"HTTP {response.status}: recurso remoto. Reintento desde la página: {page_error}"
            ) from page_error


def wait_briefly(seconds: float = 0.2) -> None:
    time.sleep(seconds)

