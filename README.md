import sys
from .lexer import Lexer
from .parser import Parser
from .transpiler import Transpiler

def run_code(code):
    lexer = Lexer()
    tokens = lexer.tokenize(code)
    parser = Parser()
    ast = parser.parse(tokens)
    transpiler = Transpiler()
    python_code = transpiler.transpile(ast)
    exec(python_code)

def main():
    if len(sys.argv) > 1:
        filename = sys.argv[1]
        with open(filename, 'r', encoding='utf-8') as f:
            code = f.read()
        run_code(code)
    else:
        print("Пайтон Древний СанСкрипт REPL (Ctrl+C для выхода)")
        while True:
            try:
                line = input(">> ")
                if line.strip():
                    run_code(line)
            except EOFError:
                break
            except Exception as e:
                print(f"Ошибка: e}")

if __name__ == '__main__':
    main()
