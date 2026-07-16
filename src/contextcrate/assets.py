from __future__ import annotations

import base64
import mimetypes
import re
from pathlib import Path
from urllib.parse import unquote_to_bytes, urlparse

from .browser import BrowserSession
from .models import Conversation
from .util import guess_extension, slugify


DATA_URI_RE = re.compile(r"^data:([^;,]+)?((?:;[^,]*)?),(.*)$", re.DOTALL)


class AssetDownloader:
    def __init__(self, browser: BrowserSession, export_dir: Path) -> None:
        self.browser = browser
        self.export_dir = export_dir
        self.cache: dict[str, tuple[str, str, str]] = {}

    def download_all(self, conversation: Conversation) -> None:
        counters = {"image": 0, "attachment": 0}
        for message in conversation.messages:
            for asset in message.assets:
                if not asset.url:
                    continue
                if asset.url in self.cache:
                    asset.local_path, asset.data_uri, asset.mime_type = self.cache[asset.url]
                    continue

                counters[asset.kind] = counters.get(asset.kind, 0) + 1
                try:
                    payload, mime_type = self._fetch(asset.url)
                    mime_type = (mime_type or "application/octet-stream").split(";", 1)[0]
                    extension = guess_extension(asset.url, mime_type)
                    if asset.kind == "image" and extension == ".bin":
                        extension = mimetypes.guess_extension(mime_type) or ".img"

                    directory = "imagenes" if asset.kind == "image" else "adjuntos"
                    owner = "usuario" if message.role == "user" else "ia"
                    preferred = Path(asset.download_name).name if asset.download_name else ""
                    if preferred:
                        filename = slugify(Path(preferred).stem) + (Path(preferred).suffix or extension)
                    else:
                        filename = f"{owner}_{message.index:03d}_{counters[asset.kind]:03d}{extension}"

                    relative_path = Path(directory) / filename
                    absolute_path = self.export_dir / relative_path
                    absolute_path.parent.mkdir(parents=True, exist_ok=True)
                    absolute_path.write_bytes(payload)

                    asset.mime_type = mime_type
                    asset.local_path = relative_path.as_posix()
                    asset.data_uri = f"data:{mime_type};base64,{base64.b64encode(payload).decode('ascii')}"
                    self.cache[asset.url] = (
                        asset.local_path,
                        asset.data_uri,
                        asset.mime_type,
                    )
                except Exception as exc:  # noqa: BLE001 - se registra por activo y continúa.
                    asset.error = str(exc)

    def _fetch(self, url: str) -> tuple[bytes, str]:
        if url.startswith("data:"):
            match = DATA_URI_RE.match(url)
            if not match:
                raise ValueError("URI data no válida")
            mime_type = match.group(1) or "application/octet-stream"
            parameters = match.group(2) or ""
            encoded = match.group(3)
            if ";base64" in parameters.casefold():
                return base64.b64decode(encoded), mime_type
            return unquote_to_bytes(encoded), mime_type

        if url.startswith("blob:"):
            return self.browser.fetch_blob(url)

        parsed = urlparse(url)
        if parsed.scheme in {"http", "https"}:
            return self.browser.fetch_http(url)

        raise ValueError(f"Esquema de URL no compatible: {parsed.scheme or 'vacío'}")
