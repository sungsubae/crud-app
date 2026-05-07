from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import Iterator

from json_parser.exceptions import JSONParseError


class TokenType(Enum):
    LBRACE = auto()
    RBRACE = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    COLON = auto()
    COMMA = auto()
    STRING = auto()
    NUMBER = auto()
    TRUE = auto()
    FALSE = auto()
    NULL = auto()
    EOF = auto()


@dataclass(frozen=True)
class Token:
    type: TokenType
    value: str
    line: int
    column: int


_SINGLE_CHAR: dict[str, TokenType] = {
    "{": TokenType.LBRACE,
    "}": TokenType.RBRACE,
    "[": TokenType.LBRACKET,
    "]": TokenType.RBRACKET,
    ":": TokenType.COLON,
    ",": TokenType.COMMA,
}

_KEYWORDS: dict[str, TokenType] = {
    "true": TokenType.TRUE,
    "false": TokenType.FALSE,
    "null": TokenType.NULL,
}

_ESCAPE_MAP: dict[str, str] = {
    '"': '"',
    "\\": "\\",
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}


class Lexer:
    def __init__(self, text: str) -> None:
        self._text = text
        self._pos = 0
        self._line = 1
        self._col = 1

    def tokens(self) -> Iterator[Token]:
        while self._pos < len(self._text):
            ch = self._text[self._pos]

            if ch in " \t\r\n":
                self._advance()
                continue

            if ch in _SINGLE_CHAR:
                yield Token(_SINGLE_CHAR[ch], ch, self._line, self._col)
                self._advance()
                continue

            if ch == '"':
                yield self._read_string()
                continue

            if ch == "-" or ch.isdigit():
                yield self._read_number()
                continue

            if ch.isalpha():
                yield self._read_keyword()
                continue

            raise JSONParseError(
                f"Unexpected character '{ch}'", self._line, self._col
            )

        yield Token(TokenType.EOF, "", self._line, self._col)

    def _advance(self) -> str:
        ch = self._text[self._pos]
        self._pos += 1
        if ch == "\n":
            self._line += 1
            self._col = 1
        else:
            self._col += 1
        return ch

    def _read_string(self) -> Token:
        line, col = self._line, self._col
        self._advance()  # opening "
        chars: list[str] = []

        while self._pos < len(self._text):
            ch = self._text[self._pos]

            if ch == '"':
                self._advance()
                return Token(TokenType.STRING, "".join(chars), line, col)

            if ch == "\\":
                self._advance()
                if self._pos >= len(self._text):
                    break
                esc = self._text[self._pos]
                if esc in _ESCAPE_MAP:
                    chars.append(_ESCAPE_MAP[esc])
                    self._advance()
                elif esc == "u":
                    self._advance()
                    chars.append(self._read_unicode_escape(line, col))
                else:
                    raise JSONParseError(
                        f"Invalid escape sequence '\\{esc}'", self._line, self._col
                    )
                continue

            if ord(ch) < 0x20:
                raise JSONParseError(
                    "Unescaped control character in string", self._line, self._col
                )

            chars.append(ch)
            self._advance()

        raise JSONParseError("Unterminated string", line, col)

    def _read_unicode_escape(self, err_line: int, err_col: int) -> str:
        hex_chars = self._text[self._pos : self._pos + 4]
        if len(hex_chars) < 4 or not all(c in "0123456789abcdefABCDEF" for c in hex_chars):
            raise JSONParseError(
                f"Invalid unicode escape '\\u{hex_chars}'", err_line, err_col
            )
        code_point = int(hex_chars, 16)
        for _ in range(4):
            self._advance()

        # surrogate pair
        if 0xD800 <= code_point <= 0xDBFF:
            if self._text[self._pos : self._pos + 2] != "\\u":
                raise JSONParseError(
                    "Missing low surrogate in surrogate pair", err_line, err_col
                )
            self._advance()
            self._advance()
            low_hex = self._text[self._pos : self._pos + 4]
            if len(low_hex) < 4 or not all(c in "0123456789abcdefABCDEF" for c in low_hex):
                raise JSONParseError(
                    f"Invalid low surrogate '\\u{low_hex}'", err_line, err_col
                )
            low = int(low_hex, 16)
            if not (0xDC00 <= low <= 0xDFFF):
                raise JSONParseError(
                    "Invalid low surrogate value", err_line, err_col
                )
            for _ in range(4):
                self._advance()
            code_point = 0x10000 + ((code_point - 0xD800) << 10) + (low - 0xDC00)

        return chr(code_point)

    def _read_number(self) -> Token:
        line, col = self._line, self._col
        start = self._pos

        if self._text[self._pos] == "-":
            self._advance()

        if self._pos >= len(self._text) or not self._text[self._pos].isdigit():
            raise JSONParseError("Invalid number", line, col)

        if self._text[self._pos] == "0":
            self._advance()
        else:
            while self._pos < len(self._text) and self._text[self._pos].isdigit():
                self._advance()

        if self._pos < len(self._text) and self._text[self._pos] == ".":
            self._advance()
            if self._pos >= len(self._text) or not self._text[self._pos].isdigit():
                raise JSONParseError("Invalid number: expected digit after '.'", line, col)
            while self._pos < len(self._text) and self._text[self._pos].isdigit():
                self._advance()

        if self._pos < len(self._text) and self._text[self._pos] in "eE":
            self._advance()
            if self._pos < len(self._text) and self._text[self._pos] in "+-":
                self._advance()
            if self._pos >= len(self._text) or not self._text[self._pos].isdigit():
                raise JSONParseError("Invalid number: expected digit in exponent", line, col)
            while self._pos < len(self._text) and self._text[self._pos].isdigit():
                self._advance()

        return Token(TokenType.NUMBER, self._text[start : self._pos], line, col)

    def _read_keyword(self) -> Token:
        line, col = self._line, self._col
        start = self._pos
        while self._pos < len(self._text) and self._text[self._pos].isalpha():
            self._advance()
        word = self._text[start : self._pos]
        if word not in _KEYWORDS:
            raise JSONParseError(f"Unknown keyword '{word}'", line, col)
        return Token(_KEYWORDS[word], word, line, col)


def tokenize(text: str) -> Iterator[Token]:
    return Lexer(text).tokens()
