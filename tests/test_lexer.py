import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from src.lexer import Lexer

def test_print():
    lexer = Lexer()
    tokens = lexer.tokenize('अस्ति "Hello"')
    assert len(tokens) == 2
    assert tokens[0].type == 'PRINT'
    assert tokens[1].type == 'STRING'
    assert tokens[1].value == 'Hello'

def test_number():
    lexer = Lexer()
    tokens = lexer.tokenize('अस्ति 42')
    assert tokens[1].type == 'NUMBER'
    assert tokens[1].value == 42

def test_syntax_error():
    lexer = Lexer()
    try:
        lexer.tokenize('अस्ति "незакрытая')
        assert False
    except SyntaxError:
        pass

test_print()
test_number()
test_syntax_error()
print("Тесты лексера пройдены!")
