class Token:
    def __init__(self, type, value):
        self.type = type
        self.value = value
    def __repr__(self):
        return f"Token({self.type}, {self.value})"

class Lexer:
    def __init__(self):
        self.keywords = {'अस्ति': 'PRINT', 'अस्मि': 'ASSIGN'}
    def tokenize(self, code):
        # Удаляем BOM, если есть
        if len(code) > 0 and code[0] == '\ufeff':
            code = code[1:]
        tokens = []
        i = 0
        while i < len(code):
            if code[i] in ' \n\r\t':
                i += 1
                continue
            matched = False
            for kw, ttype in self.keywords.items():
                if code[i:i+len(kw)] == kw:
                    tokens.append(Token(ttype, kw))
                    i += len(kw)
                    matched = True
                    break
            if matched:
                continue
            if code[i] in '"\'':
                quote = code[i]
                i += 1
                start = i
                while i < len(code) and code[i] != quote:
                    i += 1
                if i >= len(code):
                    raise SyntaxError("Незакрытая строка")
                value = code[start:i]
                tokens.append(Token('STRING', value))
                i += 1
                continue
            if code[i].isdigit() or (code[i] == '-' and i+1 < len(code) and code[i+1].isdigit()):
                start = i
                while i < len(code) and (code[i].isdigit() or code[i] == '.'):
                    i += 1
                num_str = code[start:i]
                tokens.append(Token('NUMBER', float(num_str) if '.' in num_str else int(num_str)))
                continue
            raise SyntaxError(f"Неизвестный символ: {repr(code[i])} (код {ord(code[i])})")
        return tokens
