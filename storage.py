from __future__ import annotations

import os
import sys

from json_parser import dump, load, JSONFileError, JSONParseError

_DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "records.json")
_EMPTY: dict = {"records": []}


def _ensure_file() -> None:
    os.makedirs(os.path.dirname(_DATA_FILE), exist_ok=True)
    if not os.path.exists(_DATA_FILE):
        dump(_EMPTY, _DATA_FILE, indent=2, ensure_ascii=False)


def load_data() -> dict:
    _ensure_file()
    try:
        return load(_DATA_FILE)
    except (JSONFileError, JSONParseError) as e:
        print(f"[경고] 데이터 파일 읽기 오류: {e}")
        return {"records": []}


def save_data(data: dict) -> None:
    _ensure_file()
    dump(data, _DATA_FILE, indent=2, ensure_ascii=False)
