"""Unicode-aware lexer for PythonSanskrit (.pai)."""

from __future__ import annotations

import unicodedata
from typing import List

from .diagnostics import SanskritSyntaxError
from .tokens import KEYWORDS, Token


class LexerError(SanskritSyntaxError):
    """Raised when the lexer encounters invalid source text."""

    kind = "LexerError"


def _is_ident_start(ch: str) -> bool:
    if ch == "_":
        return True
    cat = unicodedata.category(ch)
    return cat.startswith("L")


def _is_ident_part(ch: str) -> bool:
    if ch == "_":
        return True
    cat = unicodedata.category(ch)
    # Include Unicode letters, digits, and Devanagari combining marks (Mn/Mc)
    return cat.startswith(("L", "N", "M"))


# Sort single-word and multi-word keywords by length descending for longest-match
_MULTI_WORD_KEYWORDS = sorted(
    ((k, v) for k, v in KEYWORDS.items() if " " in k),
    key=lambda kv: len(kv[0]),
    reverse=True,
)
_SINGLE_WORD_KEYWORDS = {k: v for k, v in KEYWORDS.items() if " " not in k}

_TWO_CHAR_OPS = {
    "==": "EQ",
    "!=": "NEQ",
    ">=": "GTE",
    "<=": "LTE",
    "//": "FLOORDIV",
}

_ONE_CHAR_TOKENS = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "STAR",
    "/": "SLASH",
    "%": "PERCENT",
    "=": "EQUAL",
    ">": "GT",
    "<": "LT",
    "(": "LPAREN",
    ")": "RPAREN",
    "{": "LBRACE",
    "}": "RBRACE",
    "[": "LBRACKET",
    "]": "RBRACKET",
    ",": "COMMA",
    ":": "COLON",
    ".": "DOT",
    ";": "NEWLINE",
}


class Lexer:
    """Converts PythonSanskrit source code into a flat list of tokens."""

    def __init__(self, source: str) -> None:
        # Strip optional UTF-8 BOM (common on Windows PowerShell)
        if source.startswith("\ufeff"):
            source = source[1:]
        self.source = source
        self.length = len(source)
        self.pos = 0
        self.line = 1
        self.col = 1

    def _peek(self, offset: int = 0) -> str:
        idx = self.pos + offset
        if 0 <= idx < self.length:
            return self.source[idx]
        return ""

    def _advance(self, count: int = 1) -> str:
        chunk = self.source[self.pos : self.pos + count]
        for ch in chunk:
            if ch == "\n":
                self.line += 1
                self.col = 1
            else:
                self.col += 1
        self.pos += count
        return chunk

    def tokenize(self) -> List[Token]:
        try:
            return self._tokenize()
        except LexerError as exc:
            raise exc.attach(self.source)

    def _tokenize(self) -> List[Token]:
        tokens: List[Token] = []
        while self.pos < self.length:
            ch = self._peek()

            # Horizontal whitespace
            if ch in (" ", "\t", "\r"):
                self._advance()
                continue

            # Newline
            if ch == "\n":
                tok = Token("NEWLINE", "\n", self.line, self.col)
                self._advance()
                if tokens and tokens[-1].type != "NEWLINE":
                    tokens.append(tok)
                continue

            # Comments (# ...)
            if ch == "#":
                while self.pos < self.length and self._peek() != "\n":
                    self._advance()
                continue

            # String literals ("..." or '...')
            if ch in ('"', "'"):
                tokens.append(self._read_string())
                continue

            # Numeric literals
            if ch.isdigit():
                tokens.append(self._read_number())
                continue

            # Two-character operators
            two = self.source[self.pos : self.pos + 2]
            if two in _TWO_CHAR_OPS:
                tokens.append(Token(_TWO_CHAR_OPS[two], two, self.line, self.col))
                self._advance(2)
                continue

            # Single-character operators and punctuation
            if ch in _ONE_CHAR_TOKENS:
                ttype = _ONE_CHAR_TOKENS[ch]
                tok = Token(ttype, ch, self.line, self.col)
                self._advance()
                if ttype == "NEWLINE":
                    if tokens and tokens[-1].type != "NEWLINE":
                        tokens.append(tok)
                else:
                    tokens.append(tok)
                continue

            # Multi-word Sanskrit keywords (e.g. "इति उद्घोषय")
            matched_multi = False
            for kw, ttype in _MULTI_WORD_KEYWORDS:
                if self.source.startswith(kw, self.pos):
                    after = self._peek(len(kw))
                    if not after or not _is_ident_part(after):
                        tokens.append(Token(ttype, kw, self.line, self.col))
                        self._advance(len(kw))
                        matched_multi = True
                        break
            if matched_multi:
                continue

            # Identifiers and single-word Sanskrit keywords
            if _is_ident_start(ch):
                tokens.append(self._read_identifier_or_keyword())
                continue

            raise LexerError(
                f"Неизвестный символ {ch!r} в строке {self.line}, столбец {self.col}"
            )

        tokens.append(Token("EOF", None, self.line, self.col))
        return tokens

    def _read_string(self) -> Token:
        start_line, start_col = self.line, self.col
        quote = self._advance()
        chars: list[str] = []
        escapes = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"', "'": "'"}
        while self.pos < self.length:
            ch = self._advance()
            if ch == quote:
                return Token("STRING", "".join(chars), start_line, start_col)
            if ch == "\\":
                if self.pos >= self.length:
                    raise LexerError(f"Незавершённая escape-последовательность в строке {start_line}")
                nxt = self._advance()
                chars.append(escapes.get(nxt, "\\" + nxt))
            elif ch == "\n":
                raise LexerError(f"Незакрытая строка в строке {start_line}, столбец {start_col}")
            else:
                chars.append(ch)
        raise LexerError(f"Незакрытая строка в строке {start_line}, столбец {start_col}")

    def _read_number(self) -> Token:
        start_line, start_col = self.line, self.col
        buf: list[str] = []
        has_dot = False
        while self.pos < self.length:
            ch = self._peek()
            if ch.isdigit():
                buf.append(self._advance())
            elif ch == "." and not has_dot and self._peek(1).isdigit():
                has_dot = True
                buf.append(self._advance())
            else:
                break
        raw = "".join(buf)
        val: int | float = float(raw) if has_dot else int(raw)
        return Token("NUMBER", val, start_line, start_col)

    def _read_identifier_or_keyword(self) -> Token:
        start_line, start_col = self.line, self.col
        buf: list[str] = [self._advance()]
        while self.pos < self.length and _is_ident_part(self._peek()):
            buf.append(self._advance())
        word = "".join(buf)
        ttype = _SINGLE_WORD_KEYWORDS.get(word, "IDENT")
        return Token(ttype, word, start_line, start_col)
