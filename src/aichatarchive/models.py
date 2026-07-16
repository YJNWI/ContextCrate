from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass(slots=True)
class RemoteAsset:
    url: str
    kind: str = "image"
    alt: str = ""
    download_name: str = ""
    mime_type: str = ""
    local_path: str = ""
    data_uri: str = ""
    error: str = ""

    def to_dict(self, include_remote_url: bool = True) -> dict[str, Any]:
        result = asdict(self)
        if not include_remote_url:
            result.pop("url", None)
            result.pop("data_uri", None)
        return result


@dataclass(slots=True)
class Message:
    index: int
    role: str
    author: str
    text: str
    html: str = ""
    assets: list[RemoteAsset] = field(default_factory=list)

    def to_dict(self, include_remote_urls: bool = True) -> dict[str, Any]:
        return {
            "index": self.index,
            "role": self.role,
            "author": self.author,
            "text": self.text,
            "html": self.html,
            "assets": [
                asset.to_dict(include_remote_url=include_remote_urls) for asset in self.assets
            ],
        }


@dataclass(slots=True)
class Conversation:
    provider: str
    title: str
    source_url: str
    final_url: str
    messages: list[Message]
    show_source_url: bool = True
    source_url_fingerprint: str = ""
    exported_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    )
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "provider": self.provider,
            "title": self.title,
            "exported_at": self.exported_at,
            "metadata": self.metadata,
            "messages": [
                message.to_dict(include_remote_urls=self.show_source_url)
                for message in self.messages
            ],
        }
        if self.show_source_url:
            result["source_url"] = self.source_url
            result["final_url"] = self.final_url
        else:
            result["source_url_hidden"] = True
            if self.source_url_fingerprint:
                result["source_url_sha256"] = self.source_url_fingerprint
        return result
