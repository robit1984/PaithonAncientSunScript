from .lexer import Token

class PrintNode:
    def __init__(self, value):
        self.value = value
    def __repr__(self):
        return f"Print({self.value})"

class AssignNode:
    def __init__(self, var_name, value):
        self.var_name = var_name
        self.value = value
    def __repr__(self):
        return f"Assign({self.var_name} = {self.value})"

class Parser:
    def __init__(self):
        self.tokens = []
        self.pos = 0
    def parse(self, tokens):
        self.tokens = tokens
        self.pos = 0
        statements = []
        while self.pos < len(self.tokens):
            statements.append(self.statement())
        return statements
    def statement(self):
        token = self.tokens[self.pos]
        if token.type == 'PRINT':
            self.pos += 1
            value = self.expression()
            return PrintNode(value)
        elif token.type == 'ASSIGN':
            self.pos += 1
            var_token = self.tokens[self.pos]
            if var_token.type != 'STRING':
                raise SyntaxError("Ожидается имя переменной")
            var_name = var_token.value
            self.pos += 1
            value = self.expression()
            return AssignNode(var_name, value)
        else:
            raise SyntaxError(f"Неизвестный токен: {token}")
    def expression(self):
        token = self.tokens[self.pos]
        if token.type in ('STRING', 'NUMBER'):
            self.pos += 1
            return token.value
        else:
            raise SyntaxError(f"Ожидается выражение, получено {token}")
