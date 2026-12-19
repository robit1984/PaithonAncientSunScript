"""AST-to-Python transpiler for PythonSanskrit."""

from __future__ import annotations

from typing import List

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
from .lexer import Lexer
from .parser import Parser


class Transpiler:
    """Translates a PythonSanskrit AST into clean Python 3 code."""

    def transpile(self, program: Program) -> str:
        lines: List[str] = []
        for stmt in program.statements:
            lines.extend(self._emit_stmt(stmt, indent=0))
        return "\n".join(lines)

    def _pad(self, indent: int) -> str:
        return "    " * indent

    def _emit_block(self, stmts: List[ASTNode], indent: int) -> List[str]:
        if not stmts:
            return [f"{self._pad(indent)}pass"]
        out: List[str] = []
        for s in stmts:
            out.extend(self._emit_stmt(s, indent))
        return out

    def _emit_stmt(self, node: ASTNode, indent: int) -> List[str]:
        p = self._pad(indent)
        if isinstance(node, PrintStmt):
            return [f"{p}print({self._emit_expr(node.expr)})"]
        if isinstance(node, AssignStmt):
            return [f"{p}{self._emit_expr(node.target)} = {self._emit_expr(node.value)}"]
        if isinstance(node, ExprStmt):
            return [f"{p}{self._emit_expr(node.expr)}"]
        if isinstance(node, ReturnStmt):
            if node.value is None:
                return [f"{p}return"]
            return [f"{p}return {self._emit_expr(node.value)}"]
        if isinstance(node, BreakStmt):
            return [f"{p}break"]
        if isinstance(node, ContinueStmt):
            return [f"{p}continue"]
        if isinstance(node, ImportStmt):
            if node.alias:
                return [f"{p}import {node.module} as {node.alias}"]
            return [f"{p}import {node.module}"]
        if isinstance(node, FromImportStmt):
            parts = [f"{n} as {a}" if a else n for n, a in node.names]
            return [f"{p}from {node.module} import {', '.join(parts)}"]
        if isinstance(node, IfStmt):
            out = [f"{p}if {self._emit_expr(node.condition)}:"]
            out.extend(self._emit_block(node.body, indent + 1))
            for econd, ebody in node.elifs:
                out.append(f"{p}elif {self._emit_expr(econd)}:")
                out.extend(self._emit_block(ebody, indent + 1))
            if node.else_body is not None:
                out.append(f"{p}else:")
                out.extend(self._emit_block(node.else_body, indent + 1))
            return out
        if isinstance(node, WhileStmt):
            out = [f"{p}while {self._emit_expr(node.condition)}:"]
            out.extend(self._emit_block(node.body, indent + 1))
            return out
        if isinstance(node, ForRangeStmt):
            args = [self._emit_expr(node.start), self._emit_expr(node.end)]
            if node.step is not None:
                args.append(self._emit_expr(node.step))
            out = [f"{p}for {node.var_name} in range({', '.join(args)}):"]
            out.extend(self._emit_block(node.body, indent + 1))
            return out
        if isinstance(node, ForEachStmt):
            out = [f"{p}for {node.var_name} in {self._emit_expr(node.iterable)}:"]
            out.extend(self._emit_block(node.body, indent + 1))
            return out
        if isinstance(node, FuncDefStmt):
            out = [f"{p}def {node.name}({', '.join(node.params)}):"]
            out.extend(self._emit_block(node.body, indent + 1))
            return out
        raise TypeError(f"Неизвестный узел оператора: {type(node).__name__}")

    def _emit_expr(self, node: ASTNode) -> str:
        if isinstance(node, LiteralExpr):
            return repr(node.value)
        if isinstance(node, VarExpr):
            return node.name
        if isinstance(node, UnaryOpExpr):
            if node.op == "not":
                return f"(not {self._emit_expr(node.operand)})"
            return f"({node.op}{self._emit_expr(node.operand)})"
        if isinstance(node, BinOpExpr):
            return f"({self._emit_expr(node.left)} {node.op} {self._emit_expr(node.right)})"
        if isinstance(node, ListExpr):
            return "[" + ", ".join(self._emit_expr(e) for e in node.elements) + "]"
        if isinstance(node, DictExpr):
            items = [f"{self._emit_expr(k)}: {self._emit_expr(v)}" for k, v in node.pairs]
            return "{" + ", ".join(items) + "}"
        if isinstance(node, CallExpr):
            parts = [self._emit_expr(a) for a in node.args]
            parts.extend(f"{k}={self._emit_expr(v)}" for k, v in node.kwargs)
            return f"{self._emit_expr(node.callee)}({', '.join(parts)})"
        if isinstance(node, AttrExpr):
            return f"{self._emit_expr(node.obj)}.{node.attr}"
        if isinstance(node, IndexExpr):
            return f"{self._emit_expr(node.obj)}[{self._emit_expr(node.index)}]"
        raise TypeError(f"Неизвестный узел выражения: {type(node).__name__}")


def transpile(source: str, filename: str | None = None) -> str:
    """Convenience helper: source (.pai) -> Python 3 source code.

    Lexer/parser errors carry the source, so str(err) shows the line, a caret and a typo hint.
    """
    try:
        tokens = Lexer(source).tokenize()
        ast_tree = Parser(tokens).parse()
    except SanskritSyntaxError as exc:
        raise exc.attach(source, filename)
    return Transpiler().transpile(ast_tree)
