"""Recursive-descent parser for PythonSanskrit (v1, v2, and v3)."""

from __future__ import annotations

from typing import List, Optional, Tuple

from .ast_nodes import (
    ASTNode,
    AssignStmt,
    AttrExpr,
    BinOpExpr,
    BreakStmt,
    CallExpr,
    ContinueStmt,
    DictExpr,
    ExprStmt,
    ForEachStmt,
    ForRangeStmt,
    FromImportStmt,
    FuncDefStmt,
    IfStmt,
    ImportStmt,
    IndexExpr,
    ListExpr,
    LiteralExpr,
    PrintStmt,
    Program,
    ReturnStmt,
    UnaryOpExpr,
    VarExpr,
    WhileStmt,
)
from .diagnostics import SanskritSyntaxError
from .tokens import Token


class ParserError(SanskritSyntaxError):
    """Raised when the parser encounters a syntax error."""

    kind = "ParserError"


class Parser:
    def __init__(self, tokens: List[Token]) -> None:
        self.tokens = tokens
        self.pos = 0

    def _cur(self) -> Token:
        return self.tokens[self.pos]

    def _peek(self, offset: int = 1) -> Token:
        idx = self.pos + offset
        if idx < len(self.tokens):
            return self.tokens[idx]
        return self.tokens[-1]

    def _match(self, *types: str) -> Optional[Token]:
        if self._cur().type in types:
            tok = self._cur()
            self.pos += 1
            return tok
        return None

    def _expect(self, ttype: str, msg: str | None = None) -> Token:
        tok = self._cur()
        if tok.type != ttype:
            detail = msg or f"Ожидался токен {ttype}, получено {tok.type} ({tok.value!r})"
            raise ParserError(f"{detail} в строке {tok.line}, столбец {tok.column}")
        self.pos += 1
        return tok

    def _skip_newlines(self) -> None:
        while self._cur().type == "NEWLINE":
            self.pos += 1

    def parse(self) -> Program:
        stmts: List[ASTNode] = []
        self._skip_newlines()
        while self._cur().type != "EOF":
            stmts.append(self._parse_statement())
            self._skip_newlines()
        return Program(stmts)

    def _parse_block(self) -> List[ASTNode]:
        self._skip_newlines()
        self._expect("LBRACE", "Ожидалась открывающая скобка '{' для блока")
        stmts: List[ASTNode] = []
        self._skip_newlines()
        while self._cur().type not in ("RBRACE", "EOF"):
            stmts.append(self._parse_statement())
            self._skip_newlines()
        self._expect("RBRACE", "Ожидалась закрывающая скобка '}' для блока")
        return stmts

    def _parse_statement(self) -> ASTNode:
        t = self._cur().type
        if t == "PRINT":
            return self._parse_print()
        if t == "ASSIGN":
            return self._parse_assign()
        if t == "IF":
            return self._parse_if()
        if t == "WHILE":
            return self._parse_while()
        if t == "FOR":
            return self._parse_for_range()
        if t == "FOREACH":
            return self._parse_foreach()
        if t == "DEF":
            return self._parse_func_def()
        if t == "RETURN":
            return self._parse_return()
        if t == "IMPORT":
            return self._parse_import()
        if t == "FROM":
            return self._parse_from_import()
        if t == "BREAK":
            self.pos += 1
            return BreakStmt()
        if t == "CONTINUE":
            self.pos += 1
            return ContinueStmt()

        # Expression statement or bare assignment (x = expr, obj.attr = expr, arr[i] = expr)
        expr = self._parse_expression()
        if self._match("EQUAL"):
            if not isinstance(expr, (VarExpr, AttrExpr, IndexExpr)):
                raise ParserError(
                    f"Недопустимая цель присваивания в строке {self._cur().line}"
                )
            val = self._parse_expression()
            return AssignStmt(expr, val)
        return ExprStmt(expr)

    def _parse_print(self) -> PrintStmt:
        self._expect("PRINT")
        expr = self._parse_expression()
        # Optional v2 terminator "इति उद्घोषय"
        self._match("PRINT_END")
        return PrintStmt(expr)

    def _parse_assign(self) -> AssignStmt:
        self._expect("ASSIGN")
        # Legacy v1 form: अस्मि "x" 5
        if self._cur().type == "STRING" and self._peek().type != "EQUAL":
            name_tok = self._expect("STRING")
            val = self._parse_expression()
            return AssignStmt(VarExpr(str(name_tok.value)), val)

        # Standard v2/v3 form: भवतु x = expr  |  अस्मि obj.attr = expr  |  भवतु d["k"] = expr
        target = self._parse_postfix()
        if not isinstance(target, (VarExpr, AttrExpr, IndexExpr)):
            raise ParserError(
                f"Ожидалось имя переменной после присваивания в строке {self._cur().line}"
            )
        self._expect("EQUAL", "Ожидался знак '=' в присваивании")
        val = self._parse_expression()
        return AssignStmt(target, val)

    def _parse_condition(self) -> ASTNode:
        if self._match("LPAREN"):
            cond = self._parse_expression()
            self._expect("RPAREN", "Ожидалась ')' после условия")
            return cond
        return self._parse_expression()

    def _parse_if(self) -> IfStmt:
        self._expect("IF")
        cond = self._parse_condition()
        body = self._parse_block()
        elifs: List[Tuple[ASTNode, List[ASTNode]]] = []
        else_body: Optional[List[ASTNode]] = None

        while True:
            self._skip_newlines()
            if self._match("ELIF"):
                econd = self._parse_condition()
                ebody = self._parse_block()
                elifs.append((econd, ebody))
            elif self._match("ELSE"):
                else_body = self._parse_block()
                break
            else:
                break
        return IfStmt(cond, body, elifs, else_body)

    def _parse_while(self) -> WhileStmt:
        self._expect("WHILE")
        cond = self._parse_condition()
        body = self._parse_block()
        return WhileStmt(cond, body)

    def _parse_for_range(self) -> ForRangeStmt:
        self._expect("FOR")
        has_paren = bool(self._match("LPAREN"))
        var_tok = self._expect("IDENT", "Ожидалось имя переменной цикла")
        self._expect("EQUAL", "Ожидался '=' в цикле पुनःपर्यन्तम्")
        start = self._parse_expression()
        self._expect("COMMA", "Ожидалась запятая ',' после начального значения диапазона")
        end = self._parse_expression()
        step: Optional[ASTNode] = None
        if self._match("COMMA"):
            step = self._parse_expression()
        if has_paren:
            self._expect("RPAREN", "Ожидалась ')' в заголовке цикла")
        body = self._parse_block()
        return ForRangeStmt(str(var_tok.value), start, end, step, body)

    def _parse_foreach(self) -> ForEachStmt:
        self._expect("FOREACH")
        has_paren = bool(self._match("LPAREN"))
        var_tok = self._expect("IDENT", "Ожидалось имя переменной в цикле प्रत्येकम्")
        self._expect("IN", "Ожидалось ключевое слово 'अन्तः' (внутри коллекции)")
        iterable = self._parse_expression()
        if has_paren:
            self._expect("RPAREN", "Ожидалась ')' в заголовке цикла प्रत्येकम्")
        body = self._parse_block()
        return ForEachStmt(str(var_tok.value), iterable, body)

    def _parse_func_def(self) -> FuncDefStmt:
        self._expect("DEF")
        name_tok = self._expect("IDENT", "Ожидалось имя функции после कार्यम्")
        self._expect("LPAREN", "Ожидалась '(' после имени функции")
        params: List[str] = []
        if self._cur().type != "RPAREN":
            params.append(str(self._expect("IDENT", "Ожидалось имя параметра").value))
            while self._match("COMMA"):
                params.append(str(self._expect("IDENT", "Ожидалось имя параметра").value))
        self._expect("RPAREN", "Ожидалась ')' после параметров функции")
        body = self._parse_block()
        return FuncDefStmt(str(name_tok.value), params, body)

    def _parse_return(self) -> ReturnStmt:
        self._expect("RETURN")
        if self._cur().type in ("NEWLINE", "RBRACE", "EOF"):
            return ReturnStmt(None)
        return ReturnStmt(self._parse_expression())

    def _parse_dotted_name(self) -> str:
        parts = [str(self._expect("IDENT", "Ожидалось имя модуля").value)]
        while self._match("DOT"):
            parts.append(str(self._expect("IDENT", "Ожидалось имя подмодуля после '.'").value))
        return ".".join(parts)

    def _parse_import(self) -> ImportStmt:
        self._expect("IMPORT")
        module = self._parse_dotted_name()
        alias: Optional[str] = None
        if self._match("AS"):
            alias = str(self._expect("IDENT", "Ожидался псевдоним после यथा").value)
        return ImportStmt(module, alias)

    def _parse_from_import(self) -> FromImportStmt:
        self._expect("FROM")
        module = self._parse_dotted_name()
        self._expect("IMPORT", "Ожидалось 'आनय' в конструкции 'ततः <модуль> आनय ...'")
        names: List[Tuple[str, Optional[str]]] = []
        while True:
            name = str(self._expect("IDENT", "Ожидалось импортируемое имя").value)
            alias = None
            if self._match("AS"):
                alias = str(self._expect("IDENT", "Ожидался псевдоним после यथा").value)
            names.append((name, alias))
            if not self._match("COMMA"):
                break
        return FromImportStmt(module, names)

    # --- Expressions (precedence climbing) ---

    def _parse_expression(self) -> ASTNode:
        return self._parse_or()

    def _parse_or(self) -> ASTNode:
        left = self._parse_and()
        while self._match("OR"):
            right = self._parse_and()
            left = BinOpExpr("or", left, right)
        return left

    def _parse_and(self) -> ASTNode:
        left = self._parse_not()
        while self._match("AND"):
            right = self._parse_not()
            left = BinOpExpr("and", left, right)
        return left

    def _parse_not(self) -> ASTNode:
        if self._match("NOT"):
            return UnaryOpExpr("not", self._parse_not())
        return self._parse_comparison()

    def _parse_comparison(self) -> ASTNode:
        left = self._parse_additive()
        op_map = {
            "EQ": "==",
            "NEQ": "!=",
            "GT": ">",
            "LT": "<",
            "GTE": ">=",
            "LTE": "<=",
            "IN": "in",
        }
        while self._cur().type in op_map:
            tok = self._cur()
            self.pos += 1
            right = self._parse_additive()
            left = BinOpExpr(op_map[tok.type], left, right)
        return left

    def _parse_additive(self) -> ASTNode:
        left = self._parse_multiplicative()
        while self._cur().type in ("PLUS", "MINUS"):
            op = "+" if self._cur().type == "PLUS" else "-"
            self.pos += 1
            right = self._parse_multiplicative()
            left = BinOpExpr(op, left, right)
        return left

    def _parse_multiplicative(self) -> ASTNode:
        left = self._parse_unary()
        op_map = {"STAR": "*", "SLASH": "/", "FLOORDIV": "//", "PERCENT": "%"}
        while self._cur().type in op_map:
            op = op_map[self._cur().type]
            self.pos += 1
            right = self._parse_unary()
            left = BinOpExpr(op, left, right)
        return left

    def _parse_unary(self) -> ASTNode:
        if self._match("MINUS"):
            return UnaryOpExpr("-", self._parse_unary())
        if self._match("PLUS"):
            return UnaryOpExpr("+", self._parse_unary())
        return self._parse_postfix()

    def _parse_postfix(self) -> ASTNode:
        node = self._parse_primary()
        while True:
            if self._match("LPAREN"):
                args, kwargs = self._parse_call_args()
                node = CallExpr(node, args, kwargs)
            elif self._match("DOT"):
                attr_tok = self._expect("IDENT", "Ожидалось имя атрибута после '.'")
                node = AttrExpr(node, str(attr_tok.value))
            elif self._match("LBRACKET"):
                idx = self._parse_expression()
                self._expect("RBRACKET", "Ожидалась ']'")
                node = IndexExpr(node, idx)
            else:
                break
        return node

    def _parse_call_args(self) -> Tuple[List[ASTNode], List[Tuple[str, ASTNode]]]:
        args: List[ASTNode] = []
        kwargs: List[Tuple[str, ASTNode]] = []
        self._skip_newlines()
        if self._cur().type != "RPAREN":
            while True:
                self._skip_newlines()
                if self._cur().type == "IDENT" and self._peek().type == "EQUAL":
                    k = str(self._expect("IDENT").value)
                    self._expect("EQUAL")
                    v = self._parse_expression()
                    kwargs.append((k, v))
                else:
                    args.append(self._parse_expression())
                self._skip_newlines()
                if not self._match("COMMA"):
                    break
                self._skip_newlines()
                if self._cur().type == "RPAREN":
                    break
        self._expect("RPAREN", "Ожидалась ')' после аргументов вызова")
        return args, kwargs

    def _parse_primary(self) -> ASTNode:
        tok = self._cur()
        if tok.type == "NUMBER":
            self.pos += 1
            return LiteralExpr(tok.value)
        if tok.type == "STRING":
            self.pos += 1
            return LiteralExpr(tok.value)
        if tok.type == "TRUE":
            self.pos += 1
            return LiteralExpr(True)
        if tok.type == "FALSE":
            self.pos += 1
            return LiteralExpr(False)
        if tok.type == "NONE":
            self.pos += 1
            return LiteralExpr(None)
        if tok.type == "IDENT":
            self.pos += 1
            return VarExpr(str(tok.value))
        if tok.type == "LPAREN":
            self.pos += 1
            self._skip_newlines()
            expr = self._parse_expression()
            self._skip_newlines()
            self._expect("RPAREN", "Ожидалась ')'")
            return expr
        if tok.type == "LBRACKET":
            return self._parse_list()
        if tok.type == "LBRACE":
            return self._parse_dict()
        raise ParserError(
            f"Неожиданный токен {tok.type} ({tok.value!r}) в строке {tok.line}, столбец {tok.column}"
        )

    def _parse_list(self) -> ListExpr:
        self._expect("LBRACKET")
        elems: List[ASTNode] = []
        self._skip_newlines()
        if self._cur().type != "RBRACKET":
            while True:
                self._skip_newlines()
                elems.append(self._parse_expression())
                self._skip_newlines()
                if not self._match("COMMA"):
                    break
                self._skip_newlines()
                if self._cur().type == "RBRACKET":
                    break
        self._expect("RBRACKET", "Ожидалась ']' в списке")
        return ListExpr(elems)

    def _parse_dict(self) -> DictExpr:
        self._expect("LBRACE")
        pairs: List[Tuple[ASTNode, ASTNode]] = []
        self._skip_newlines()
        if self._cur().type != "RBRACE":
            while True:
                self._skip_newlines()
                key = self._parse_expression()
                self._expect("COLON", "Ожидалось ':' в словаре")
                val = self._parse_expression()
                pairs.append((key, val))
                self._skip_newlines()
                if not self._match("COMMA"):
                    break
                self._skip_newlines()
                if self._cur().type == "RBRACE":
                    break
        self._expect("RBRACE", "Ожидалась '}' в словаре")
        return DictExpr(pairs)
