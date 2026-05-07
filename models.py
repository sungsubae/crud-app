from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Record:
    id: str
    title: str
    fields: dict[str, str]
    tags: list[str]
    created_at: str
    updated_at: str

    @staticmethod
    def create(
        title: str,
        fields: dict[str, str] | None = None,
        tags: list[str] | None = None,
    ) -> Record:
        now = datetime.now().isoformat(timespec="seconds")
        return Record(
            id=str(uuid.uuid4())[:8],
            title=title,
            fields=fields or {},
            tags=tags or [],
            created_at=now,
            updated_at=now,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "fields": self.fields,
            "tags": self.tags,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @staticmethod
    def from_dict(data: dict) -> Record:
        return Record(
            id=data["id"],
            title=data["title"],
            fields=data.get("fields", {}),
            tags=data.get("tags", []),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )
