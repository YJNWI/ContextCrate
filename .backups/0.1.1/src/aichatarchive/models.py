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

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class Message:
    index: int
    role: str
    author: str
    text: str
    html: str = ""
    assets: list[RemoteAsset] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "role": self.role,
            "author": self.author,
            "text": self.text,
            "html": self.html,
            "assets": [asset.to_dict() for asset in self.assets],
        }


@dataclass(slots=True)
class Conversation:
    provider: str
    title: str
    source_url: str
    final_url: str
    messages: list[Message]
    exported_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    )
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "title": self.title,
            "source_url": self.source_url,
            "final_url": self.final_url,
            "exported_at": self.exported_at,
            "metadata": self.metadata,
            "messages": [message.to_dict() for message in self.messages],
        }
