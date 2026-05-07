from __future__ import annotations

from typing import Any, Iterator

from json_parser.exceptions import JSONParseError
from json_parser.lexer import Token, TokenType, tokenize


class Parser:
    def __init__(self, tokens: Iterator[Token]) -> None:
        self._tokens = tokens
        self._current: Token = next(self._tokens)

    def parse(self) -> Any:
        value = self._parse_value()
        if self._current.type != TokenType.EOF:
            raise JSONParseError(
                f"Unexpected token '{self._current.value}' after value",
                self._current.line,
                self._current.column,
            )
        return value

    # --- value dispatch ---

    def _parse_value(self) -> Any:
        t = self._current
        match t.type:
            case TokenType.LBRACE:
                return self._parse_object()
            case TokenType.LBRACKET:
                return self._parse_array()
            case TokenType.STRING:
                self._advance()
                return t.value
            case TokenType.NUMBER:
                self._advance()
                return _coerce_number(t.value, t.line, t.column)
            case TokenType.TRUE:
                self._advance()
                return True
            case TokenType.FALSE:
                self._advance()
                return False
            case TokenType.NULL:
                self._advance()
                return None
            case _:
                raise JSONParseError(
                    f"Unexpected token '{t.value}'", t.line, t.column
                )

    # --- object ---

    def _parse_object(self) -> dict[str, Any]:
        self._advance()  # consume {
        obj: dict[str, Any] = {}

        if self._current.type == TokenType.RBRACE:
            self._advance()
            return obj

        while True:
            key = self._expect(TokenType.STRING)
            self._expect(TokenType.COLON)
            obj[key.value] = self._parse_value()

            if self._current.type == TokenType.RBRACE:
                self._advance()
                return obj

            self._expect(TokenType.COMMA)

            if self._current.type == TokenType.RBRACE:
                raise JSONParseError(
                    "Trailing comma in object",
                    self._current.line,
                    self._current.column,
                )

    # --- array ---

    def _parse_array(self) -> list[Any]:
        self._advance()  # consume [
        arr: list[Any] = []

        if self._current.type == TokenType.RBRACKET:
            self._advance()
            return arr

        while True:
            arr.append(self._parse_value())

            if self._current.type == TokenType.RBRACKET:
                self._advance()
                return arr

            self._expect(TokenType.COMMA)

            if self._current.type == TokenType.RBRACKET:
                raise JSONParseError(
                    "Trailing comma in array",
                    self._current.line,
                    self._current.column,
                )

    # --- streaming ---

    def stream_array(self) -> Iterator[Any]:
        t = self._current
        if t.type != TokenType.LBRACKET:
            raise JSONParseError(
                f"stream() requires a top-level JSON array, got '{t.value}'",
                t.line,
                t.column,
            )
        self._advance()  # consume [

        if self._current.type == TokenType.RBRACKET:
            return

        while True:
            yield self._parse_value()

            if self._current.type == TokenType.RBRACKET:
                break

            self._expect(TokenType.COMMA)

            if self._current.type == TokenType.RBRACKET:
                raise JSONParseError(
                    "Trailing comma in array",
                    self._current.line,
                    self._current.column,
                )

    # --- helpers ---

    def _advance(self) -> Token:
        token = self._current
        self._current = next(self._tokens)
        return token

    def _expect(self, expected: TokenType) -> Token:
        t = self._current
        if t.type != expected:
            raise JSONParseError(
                f"Expected {expected.name}, got '{t.value}'", t.line, t.column
            )
        return self._advance()


def _coerce_number(value: str, line: int, column: int) -> int | float:
    try:
        if "." in value or "e" in value or "E" in value:
            return float(value)
        return int(value)
    except ValueError:  # pragma: no cover  — Lexer가 숫자 형식을 보장하므로 도달 불가
        raise JSONParseError(f"Invalid number '{value}'", line, column)


# --- public API ---

def parse(text: str) -> Any:
    return Parser(tokenize(text)).parse()


def dumps(obj: Any, *, indent: int | None = None, ensure_ascii: bool = True) -> str:
    from json_parser.serializer import serialize
    return serialize(obj, indent=indent, ensure_ascii=ensure_ascii)
