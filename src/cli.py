import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.lexer import Lexer
from src.parser import Parser
from src.transpiler import Transpiler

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
        # utf-8-sig удаляет BOM автоматически
        with open(filename, 'r', encoding='utf-8-sig') as f:
            code = f.read()
        run_code(code)
    else:
        print("Пайтон Древний Сан Скрипт REPL (Ctrl+C для выхода)")
        while True:
            try:
                line = input(">> ")
                if line.strip():
                    run_code(line)
            except EOFError:
                break
            except Exception as e:
                print(f"Ошибка: {e}")

if __name__ == '__main__':
    main()
