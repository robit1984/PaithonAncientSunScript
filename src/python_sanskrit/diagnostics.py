"""Friendly diagnostics for PythonSanskrit: source context, caret pointer and typo hints.

Pure standard library (difflib), no external dependencies.
"""

from __future__ import annotations

import re
import unicodedata
from difflib import get_close_matches
from typing import Optional

from .tokens import KEYWORDS

# Latin transliterations (ASCII, without diacritics) of every Sanskrit keyword,
# so that a typo typed on a Latin keyboard still gets a helpful hint.
TRANSLITERATIONS: dict[str, str] = {
    "iti udghoshaya": "इति उद्घोषय",
    "punahparyantam": "पुनःपर्यन्तम्",
    "pratyavartaya": "प्रत्यावर्तय",
    "anyathayadi": "अन्यथायदि",
    "adhikasamam": "अधिकसमम्",
    "nyunasamam": "न्यूनसमम्",
    "pratyekam": "प्रत्येकम्",
    "anuvartaya": "अनुवर्तय",
    "asti": "अस्ति",
    "bhavatu": "भवतु",
    "asmi": "अस्मि",
    "karyam": "कार्यम्",
    "anyatha": "अन्यथा",
    "adhikam": "अधिकम्",
    "nyunam": "न्यूनम्",
    "asamam": "असमम्",
    "asatyam": "असत्यम्",
    "shunyam": "शून्यम्",
    "viramah": "विरामः",
    "satyam": "सत्यम्",
    "yadi": "यदि",
    "punah": "पुनः",
    "samam": "समम्",
    "anaya": "आनय",
    "tatah": "ततः",
    "yatha": "यथा",
    "antah": "अन्तः",
}

_KEYWORD_TO_TRANSLIT = {v: k for k, v in TRANSLITERATIONS.items()}
_POS_RE = re.compile(r"\s*в строке (\d+)(?:, столбец (\d+))?")
_WORD_RE = re.compile(r"[^\W\d][\w\u0900-\u097F]*")


def suggest_keyword(word: str) -> Optional[str]:
    """Return the closest Sanskrit keyword for a misspelled word, or None."""
    if not word or word in KEYWORDS or word.lower() in TRANSLITERATIONS or len(word) < 3:
        return None
    hit = get_close_matches(word, [k for k in KEYWORDS if len(k) > 1], n=1, cutoff=0.6)
    if hit:
        return hit[0]
    hit = get_close_matches(word.lower(), list(TRANSLITERATIONS), n=1, cutoff=0.75)
    if hit:
        return TRANSLITERATIONS[hit[0]]
    return None


def keyword_label(keyword: str) -> str:
    tr = _KEYWORD_TO_TRANSLIT.get(keyword)
    return f"'{keyword}' ({tr})" if tr else f"'{keyword}'"


def split_position(message: str) -> tuple[str, Optional[int], Optional[int]]:
    """Strip a trailing 'в строке N, столбец M' from a message and return the parsed position."""
    m = _POS_RE.search(message)
    if not m:
        return message, None, None
    clean = (message[: m.start()] + message[m.end():]).strip()
    return clean, int(m.group(1)), int(m.group(2)) if m.group(2) else None


def find_hint(line_text: str, col: Optional[int]) -> Optional[str]:
    """Look for a misspelled keyword on the line, preferring words nearest the error column."""
    words = [(m.start() + 1, m.group()) for m in _WORD_RE.finditer(line_text)]
    if col is not None:
        words.sort(key=lambda w: abs(w[0] - col))
    for _, w in words:
        kw = suggest_keyword(w)
        if kw:
            return f"Hint: did you mean {keyword_label(kw)}?"
    return None


def display_width(text: str) -> int:
    """Terminal width of text: combining marks (Devanagari matras, virama) take no column."""
    return sum(0 if unicodedata.combining(ch) or unicodedata.category(ch) in ("Mn", "Me") else 1
               for ch in text)


def search_hint(lines: list[str], line: int, col: Optional[int], lookback: int = 3) -> Optional[str]:
    """Hint from the error line first, then from up to lookback previous lines."""
    if 1 <= line <= len(lines):
        hint = find_hint(lines[line - 1], col)
        if hint:
            return hint
    for n in range(min(line - 1, len(lines)), max(0, line - 1 - lookback), -1):
        hint = find_hint(lines[n - 1], None)
        if hint:
            return hint.replace("Hint: ", f"Hint (line {n}): ", 1)
    return None


def format_diagnostic(message: str, source: Optional[str], line: Optional[int],
                      col: Optional[int], filename: Optional[str] = None,
                      kind: str = "SyntaxError") -> str:
    head = f"{kind}: {message}"
    if line is None:
        return head
    parts = [head, f"  --> {filename or '<source>'}, line {line}" + (f", col {col}" if col else "")]
    lines = (source or "").lstrip("\ufeff").splitlines()
    if 1 <= line <= len(lines):
        text = lines[line - 1].replace("\t", " ")
        gutter = str(line)
        pad = " " * len(gutter)
        parts.append(f" {pad} |")
        parts.append(f" {gutter} | {text}")
        if col:
            parts.append(f" {pad} | " + " " * display_width(text[: col - 1]) + "^")
    hint = search_hint(lines, line, col)
    if hint:
        parts.append(hint)
    return "\n".join(parts)


class SanskritSyntaxError(SyntaxError):
    """Base class for lexer and parser errors with friendly formatting."""

    kind = "SyntaxError"

    def __init__(self, message: str, line: Optional[int] = None, col: Optional[int] = None,
                 source: Optional[str] = None, filename: Optional[str] = None) -> None:
        clean, pline, pcol = split_position(str(message))
        super().__init__(clean)
        self.message = clean
        self.lineno = line if line is not None else pline
        self.col = col if col is not None else pcol
        self.offset = self.col
        self.source = source
        self.filename = filename

    def attach(self, source: str, filename: Optional[str] = None) -> "SanskritSyntaxError":
        if self.source is None:
            self.source = source
        if filename and not self.filename:
            self.filename = filename
        return self

    @property
    def hint(self) -> Optional[str]:
        if self.source is None or self.lineno is None:
            return None
        return search_hint(self.source.lstrip("\ufeff").splitlines(), self.lineno, self.col)

    def __str__(self) -> str:
        return format_diagnostic(self.message, self.source, self.lineno, self.col,
                                 self.filename, self.kind)
