from __future__ import annotations

import hashlib
import mimetypes
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlparse


def slugify(value: str, fallback: str = "conversacion") -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii")
    ascii_value = re.sub(r"[^A-Za-z0-9._-]+", "_", ascii_value).strip("._-")
    return ascii_value[:90] or fallback


def guess_extension(url: str, mime_type: str = "", fallback: str = ".bin") -> str:
    path_suffix = Path(urlparse(url).path).suffix.lower()
    if re.fullmatch(r"\.[a-z0-9]{1,8}", path_suffix):
        return path_suffix
    if mime_type:
        clean_mime = mime_type.split(";", 1)[0].strip().lower()
        extension = mimetypes.guess_extension(clean_mime)
        if extension == ".jpe":
            return ".jpg"
        if extension:
            return extension
    return fallback


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()
