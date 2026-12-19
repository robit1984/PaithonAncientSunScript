"""Tests for friendly diagnostics (v3.1) and the VS Code / Cursor syntax package."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from python_sanskrit import SanskritSyntaxError, suggest_keyword, transpile
from python_sanskrit.lexer import LexerError
from python_sanskrit.parser import ParserError
from python_sanskrit.tokens import KEYWORDS

ROOT = Path(__file__).resolve().parents[1]
EDITOR = ROOT / "editors" / "vscode"


def test_lexer_error_has_line_col_and_caret():
    with pytest.raises(LexerError) as info:
        transpile("भवतु x = 5\nभवतु y = 7 @\n")
    err = info.value
    assert isinstance(err, SanskritSyntaxError) and isinstance(err, SyntaxError)
    assert err.lineno == 2 and err.col == 12
    lines = str(err).splitlines()
    assert "line 2, col 12" in lines[1]
    src_idx = lines.index(" 2 | भवतु y = 7 @")
    caret = lines[src_idx + 1]
    assert caret.endswith("^")
    # caret sits under '@' in display columns (Devanagari vowel signs take no column)
    assert caret.index("^") == len(" 2 | ") + 10


def test_parser_error_has_context():
    with pytest.raises(ParserError) as info:
        transpile("भवतु x = \n")
    text = str(info.value)
    assert text.startswith("ParserError:")
    assert "line 1" in text or "line 2" in text


@pytest.mark.parametrize(
    "typo, expected",
    [
        ("yady", "यदि"),
        ("bhavat", "भवतु"),
        ("karym", "कार्यम्"),
        ("anyath", "अन्यथा"),
        ("pratyavarta", "प्रत्यावर्तय"),
        ("satya", "सत्यम्"),
        ("यदी", "यदि"),
        ("भवत", "भवतु"),
    ],
)
def test_typo_hints(typo, expected):
    assert suggest_keyword(typo) == expected


@pytest.mark.parametrize("word", ["total", "name", "bot", "msg", "result", "यदि", "yadi"])
def test_no_false_hints(word):
    assert suggest_keyword(word) is None


def test_hint_in_error_message():
    with pytest.raises(SanskritSyntaxError) as info:
        transpile("भवतु x = 5\nयदी (x अधिकम् 2) {\n    अस्ति x\n}\n")
    assert "Hint (line 2): did you mean 'यदि' (yadi)?" in str(info.value)


def test_cli_prints_friendly_error_without_traceback(tmp_path):
    bad = tmp_path / "bad.pai"
    bad.write_text("bhavatu x = 5\nyady (x > 2) {\n", encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, "-m", "python_sanskrit.cli", "run", str(bad)],
        capture_output=True, text=True, encoding="utf-8",
        env={"PYTHONPATH": str(ROOT / "src"), "PYTHONIOENCODING": "utf-8"},
    )
    assert proc.returncode != 0
    assert "Traceback" not in proc.stderr
    assert "ParserError:" in proc.stderr
    assert "did you mean 'यदि' (yadi)?" in proc.stderr


def test_editor_json_files_are_valid():
    files = sorted(EDITOR.rglob("*.json"))
    assert len(files) == 3
    for f in files:
        json.loads(f.read_text(encoding="utf-8"))
    pkg = json.loads((EDITOR / "package.json").read_text(encoding="utf-8"))
    assert pkg["name"] == "python-sanskrit" and pkg["publisher"] == "sined-ecosystem"
    assert pkg["license"] == "MIT" and pkg["version"] == "3.1.0"
    assert pkg["contributes"]["languages"][0]["extensions"] == [".pai"]


def test_grammar_covers_all_keywords():
    raw = (EDITOR / "syntaxes" / "python-sanskrit.tmLanguage.json").read_text(encoding="utf-8")
    grammar = json.loads(raw)
    assert grammar["scopeName"] == "source.python-sanskrit"
    patterns = " ".join(r.get("match", "") for r in grammar["repository"].values())
    for kw in KEYWORDS:
        assert kw.replace(" ", r"\s+") in patterns, kw
