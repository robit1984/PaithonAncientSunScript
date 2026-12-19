"""Unit tests for PaithonAncientSunScript lexer."""

import pytest

from paithon_sunscript.lexer import Lexer, LexerError


def test_v1_print_and_assign_tokens():
    tokens = Lexer('अस्मि "x" 42\nअस्ति "नमस्ते"').tokenize()
    types = [t.type for t in tokens]
    assert types == ["ASSIGN", "STRING", "NUMBER", "NEWLINE", "PRINT", "STRING", "EOF"]


def test_v2_longest_match_keywords():
    # Verifies the v2 bugs are fixed:
    # 1) इति उद्घोषय must be PRINT_END (not IDENT)
    # 2) पुनःपर्यन्तम् must be FOR (not WHILE + IDENT)
    # 3) अन्यथायदि must be ELIF (not ELSE + IF)
    src = """
    अस्ति "ok" इति उद्घोषय
    पुनःपर्यन्तम् (i = 1, 4) { }
    पुनः (x अधिकम् 0) { }
    अन्यथायदि (x समम् 0) { }
    """
    tokens = Lexer(src).tokenize()
    types = [t.type for t in tokens if t.type not in ("NEWLINE", "EOF")]
    assert "PRINT_END" in types
    assert "FOR" in types
    assert "WHILE" in types
    assert "ELIF" in types


def test_bhavatu_alias_and_comments_and_bom():
    src = "\ufeff# comment\nभवतु name = 'SINED'  # inline comment"
    tokens = Lexer(src).tokenize()
    assert [(t.type, t.value) for t in tokens] == [
        ("ASSIGN", "भवतु"),
        ("IDENT", "name"),
        ("EQUAL", "="),
        ("STRING", "SINED"),
        ("EOF", None),
    ]


def test_unterminated_string_raises():
    with pytest.raises(LexerError):
        Lexer('अस्ति "unclosed').tokenize()


def test_unknown_character_raises():
    with pytest.raises(LexerError):
        Lexer("भवतु x = @").tokenize()
