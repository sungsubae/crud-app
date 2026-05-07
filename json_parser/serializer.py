from __future__ import annotations

import math
from typing import Any

from json_parser.exceptions import JSONParseError

_ESCAPE_TABLE: dict[int, str] = {
    ord('"'): '\\"',
    ord("\\"): "\\\\",
    ord("\b"): "\\b",
    ord("\f"): "\\f",
    ord("\n"): "\\n",
    ord("\r"): "\\r",
    ord("\t"): "\\t",
}


def serialize(obj: Any, *, indent: int | None = None, ensure_ascii: bool = True) -> str:
    out: list[str] = []
    _write_value(obj, out, indent=indent, ensure_ascii=ensure_ascii, level=0)
    return "".join(out)


def _write_value(
    obj: Any,
    out: list[str],
    *,
    indent: int | None,
    ensure_ascii: bool,
    level: int,
) -> None:
    if obj is None:
        out.append("null")
    elif isinstance(obj, bool):
        out.append("true" if obj else "false")
    elif isinstance(obj, int):
        out.append(str(obj))
    elif isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            raise JSONParseError(f"Cannot serialize float value '{obj}'")
        out.append(repr(obj))
    elif isinstance(obj, str):
        out.append(_encode_string(obj, ensure_ascii))
    elif isinstance(obj, dict):
        _write_object(obj, out, indent=indent, ensure_ascii=ensure_ascii, level=level)
    elif isinstance(obj, list):
        _write_array(obj, out, indent=indent, ensure_ascii=ensure_ascii, level=level)
    else:
        raise JSONParseError(f"Type '{type(obj).__name__}' is not JSON serializable")


def _write_object(
    obj: dict[Any, Any],
    out: list[str],
    *,
    indent: int | None,
    ensure_ascii: bool,
    level: int,
) -> None:
    if not obj:
        out.append("{}")
        return

    out.append("{")
    for i, (key, value) in enumerate(obj.items()):
        if not isinstance(key, str):
            raise JSONParseError(
                f"Object keys must be strings, got '{type(key).__name__}'"
            )
        if i > 0:
            out.append(",")
        if indent is not None:
            out.append("\n" + " " * (indent * (level + 1)))
        out.append(_encode_string(key, ensure_ascii))
        out.append(": " if indent is not None else ":")
        _write_value(value, out, indent=indent, ensure_ascii=ensure_ascii, level=level + 1)

    if indent is not None:
        out.append("\n" + " " * (indent * level))
    out.append("}")


def _write_array(
    obj: list[Any],
    out: list[str],
    *,
    indent: int | None,
    ensure_ascii: bool,
    level: int,
) -> None:
    if not obj:
        out.append("[]")
        return

    out.append("[")
    for i, item in enumerate(obj):
        if i > 0:
            out.append(",")
        if indent is not None:
            out.append("\n" + " " * (indent * (level + 1)))
        _write_value(item, out, indent=indent, ensure_ascii=ensure_ascii, level=level + 1)

    if indent is not None:
        out.append("\n" + " " * (indent * level))
    out.append("]")


def _encode_string(s: str, ensure_ascii: bool) -> str:
    parts = ['"']
    for ch in s:
        code = ord(ch)
        if code in _ESCAPE_TABLE:
            parts.append(_ESCAPE_TABLE[code])
        elif code < 0x20:
            parts.append(f"\\u{code:04x}")
        elif ensure_ascii and code > 0x7F:
            if code > 0xFFFF:
                # 보조 평면 문자 → surrogate pair
                code -= 0x10000
                high = 0xD800 + (code >> 10)
                low = 0xDC00 + (code & 0x3FF)
                parts.append(f"\\u{high:04x}\\u{low:04x}")
            else:
                parts.append(f"\\u{code:04x}")
        else:
            parts.append(ch)
    parts.append('"')
    return "".join(parts)
