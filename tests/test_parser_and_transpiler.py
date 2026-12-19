"""Tests for parser and AST-to-Python transpiler (v1, v2, v3)."""

import pytest

from paithon_sunscript.parser import ParserError
from paithon_sunscript.transpiler import transpile


def test_v1_backwards_compatibility():
    py = transpile('अस्मि "x" 5\nअस्ति "नमस्ते विश्व"')
    assert py == "x = 5\nprint('नमस्ते विश्व')"


def test_v2_if_elif_else_and_arithmetic():
    src = """
    अस्मि x = 10 + 5 * 2
    यदि (x अधिकम् 15) {
        अस्ति "big" इति उद्घोषय
    } अन्यथायदि (x समम् 15) {
        अस्ति "exact" इति उद्घोषय
    } अन्यथा {
        अस्ति "small" इति उद्घोषय
    }
    """
    py = transpile(src)
    assert "x = (10 + (5 * 2))" in py
    assert "if (x > 15):" in py
    assert "elif (x == 15):" in py
    assert "else:" in py
    assert "print('big')" in py


def test_v2_loops_while_and_for_range():
    src = """
    भवतु s = 0
    पुनःपर्यन्तम् (i = 1, 5) {
        भवतु s = s + i
    }
    पुनः (s अधिकम् 0) {
        भवतु s = s - 1
    }
    """
    py = transpile(src)
    assert "for i in range(1, 5):" in py
    assert "while (s > 0):" in py


def test_v3_functions_imports_collections_and_methods():
    src = """
    आनय math यथा m
    ततः paithon_sunscript.tokens आनय KEYWORDS

    कार्यम् greet(name) {
        भवतु items = [1, 2, 3]
        भवतु info = {"name": name, "count": len(items)}
        प्रत्यावर्तय info.get("name", "world")
    }
    """
    py = transpile(src)
    assert "import math as m" in py
    assert "from paithon_sunscript.tokens import KEYWORDS" in py
    assert "def greet(name):" in py
    assert "return info.get('name', 'world')" in py


def test_foreach_and_logical_ops():
    src = """
    प्रत्येकम् item अन्तः [1, 2, 3] {
        यदि (item अधिकम् 1 च न (item समम् 3)) {
            अस्ति item
        }
    }
    """
    py = transpile(src)
    assert "for item in [1, 2, 3]:" in py
    assert "and" in py and "not" in py


def test_parser_error_on_missing_brace():
    with pytest.raises(ParserError):
        transpile("यदि (सत्यम्) { अस्ति 1")
