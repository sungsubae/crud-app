from __future__ import annotations

from datetime import datetime

from models import Record
from storage import load_data, save_data


def create(
    title: str,
    fields: dict[str, str] | None = None,
    tags: list[str] | None = None,
) -> Record:
    data = load_data()
    record = Record.create(title=title, fields=fields, tags=tags)
    data["records"].append(record.to_dict())
    save_data(data)
    return record


def read_all() -> list[Record]:
    return [Record.from_dict(r) for r in load_data()["records"]]


def find_by_id(record_id: str) -> Record | None:
    for r in read_all():
        if r.id == record_id:
            return r
    return None


def search(query: str) -> list[Record]:
    q = query.lower()
    return [
        r for r in read_all()
        if q in r.title.lower()
        or any(q in v.lower() for v in r.fields.values())
        or any(q in tag.lower() for tag in r.tags)
    ]


def update(record_id: str, **kwargs) -> Record | None:
    data = load_data()
    for item in data["records"]:
        if item["id"] != record_id:
            continue
        if "title" in kwargs:
            item["title"] = kwargs["title"]
        if "fields" in kwargs:
            item["fields"] = kwargs["fields"]
        if "tags" in kwargs:
            item["tags"] = kwargs["tags"]
        item["updated_at"] = datetime.now().isoformat(timespec="seconds")
        save_data(data)
        return Record.from_dict(item)
    return None


def delete(record_id: str) -> bool:
    data = load_data()
    before = len(data["records"])
    data["records"] = [r for r in data["records"] if r["id"] != record_id]
    if len(data["records"]) < before:
        save_data(data)
        return True
    return False
