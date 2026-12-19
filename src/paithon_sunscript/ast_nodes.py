"""Abstract Syntax Tree (AST) node definitions for PaithonAncientSunScript."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List, Optional, Tuple


class ASTNode:
    """Base class for all AST nodes."""


# --- Program & Statements ---

@dataclass
class Program(ASTNode):
    statements: List[ASTNode]


@dataclass
class PrintStmt(ASTNode):
    expr: ASTNode


@dataclass
class AssignStmt(ASTNode):
    target: ASTNode  # VarExpr, AttrExpr, or IndexExpr
    value: ASTNode


@dataclass
class ExprStmt(ASTNode):
    expr: ASTNode


@dataclass
class ReturnStmt(ASTNode):
    value: Optional[ASTNode]


@dataclass
class BreakStmt(ASTNode):
    pass


@dataclass
class ContinueStmt(ASTNode):
    pass


@dataclass
class ImportStmt(ASTNode):
    module: str
    alias: Optional[str] = None


@dataclass
class FromImportStmt(ASTNode):
    module: str
    names: List[Tuple[str, Optional[str]]]


@dataclass
class IfStmt(ASTNode):
    condition: ASTNode
    body: List[ASTNode]
    elifs: List[Tuple[ASTNode, List[ASTNode]]] = field(default_factory=list)
    else_body: Optional[List[ASTNode]] = None


@dataclass
class WhileStmt(ASTNode):
    condition: ASTNode
    body: List[ASTNode]


@dataclass
class ForRangeStmt(ASTNode):
    var_name: str
    start: ASTNode
    end: ASTNode
    step: Optional[ASTNode]
    body: List[ASTNode]


@dataclass
class ForEachStmt(ASTNode):
    var_name: str
    iterable: ASTNode
    body: List[ASTNode]


@dataclass
class FuncDefStmt(ASTNode):
    name: str
    params: List[str]
    body: List[ASTNode]


# --- Expressions ---

@dataclass
class LiteralExpr(ASTNode):
    value: Any


@dataclass
class VarExpr(ASTNode):
    name: str


@dataclass
class UnaryOpExpr(ASTNode):
    op: str  # "-", "+", "not"
    operand: ASTNode


@dataclass
class BinOpExpr(ASTNode):
    op: str
    left: ASTNode
    right: ASTNode


@dataclass
class ListExpr(ASTNode):
    elements: List[ASTNode]


@dataclass
class DictExpr(ASTNode):
    pairs: List[Tuple[ASTNode, ASTNode]]


@dataclass
class CallExpr(ASTNode):
    callee: ASTNode
    args: List[ASTNode]
    kwargs: List[Tuple[str, ASTNode]] = field(default_factory=list)


@dataclass
class AttrExpr(ASTNode):
    obj: ASTNode
    attr: str


@dataclass
class IndexExpr(ASTNode):
    obj: ASTNode
    index: ASTNode
