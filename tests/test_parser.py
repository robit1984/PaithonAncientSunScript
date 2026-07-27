import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from src.lexer import Lexer
from src.parser import Parser, PrintNode

lexer = Lexer()
parser = Parser()

def test_print():
    tokens = lexer.tokenize('अस्ति "Привет"')
    ast = parser.parse(tokens)
    assert len(ast) == 1
    assert isinstance(ast[0], PrintNode)
    assert ast[0].value == 'Привет'

test_print()
print("Тесты парсера пройдены!")
