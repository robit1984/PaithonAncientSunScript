import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from src.transpiler import Transpiler
from src.parser import PrintNode

transpiler = Transpiler()

def test_print():
    ast = [PrintNode("Мир")]
    code = transpiler.transpile(ast)
    assert code == "print('Мир')"

test_print()
print("Тесты транспайлера пройдены!")
