from __future__ import annotations

from typing import Any, Iterator

from json_parser.exceptions import JSONFileError
from json_parser.lexer import tokenize
from json_parser.parser import Parser, parse
from json_parser.serializer import serialize


def load(path: str, *, encoding: str = "utf-8") -> Any:
    text = _read_file(path, encoding)
    return parse(text)


def dump(
    obj: Any,
    path: str,
    *,
    encoding: str = "utf-8",
    indent: int | None = None,
    ensure_ascii: bool = True,
) -> None:
    text = serialize(obj, indent=indent, ensure_ascii=ensure_ascii)
    try:
        with open(path, "w", encoding=encoding) as f:
            f.write(text)
    except OSError as e:
        raise JSONFileError(str(e), path=path) from e


def stream(path: str, *, encoding: str = "utf-8") -> Iterator[Any]:
    text = _read_file(path, encoding)
    yield from Parser(tokenize(text)).stream_array()


def _read_file(path: str, encoding: str) -> str:
    try:
        with open(path, encoding=encoding) as f:
            return f.read()
    except OSError as e:
        raise JSONFileError(str(e), path=path) from e
