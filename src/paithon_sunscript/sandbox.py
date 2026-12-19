"""Safe sandboxed execution for PaithonAncientSunScript snippets (e.g. Telegram /run)."""

from __future__ import annotations

import ast
import io
from contextlib import redirect_stdout
from dataclasses import dataclass
from typing import Any, Dict

from .transpiler import transpile


class SandboxError(RuntimeError):
    """Raised when user code violates sandbox rules or fails at runtime."""


SAFE_BUILTINS: Dict[str, Any] = {
    "abs": abs,
    "all": all,
    "any": any,
    "bool": bool,
    "dict": dict,
    "enumerate": enumerate,
    "float": float,
    "int": int,
    "len": len,
    "list": list,
    "max": max,
    "min": min,
    "print": print,
    "range": range,
    "reversed": reversed,
    "round": round,
    "set": set,
    "sorted": sorted,
    "str": str,
    "sum": sum,
    "tuple": tuple,
    "zip": zip,
}

_FORBIDDEN_AST_NODES = (
    ast.Import,
    ast.ImportFrom,
    ast.Global,
    ast.Nonlocal,
)


@dataclass
class SandboxResult:
    python_code: str
    stdout: str


def _validate_python_ast(python_code: str) -> ast.AST:
    tree = ast.parse(python_code, mode="exec")
    for node in ast.walk(tree):
        if isinstance(node, _FORBIDDEN_AST_NODES):
            raise SandboxError("Импорт модулей запрещён в режиме песочницы (/run).")
        if isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            raise SandboxError(f"Доступ к служебному атрибуту {node.attr!r} запрещён в песочнице.")
        if isinstance(node, ast.Name) and node.id.startswith("__"):
            raise SandboxError(f"Использование служебного имени {node.id!r} запрещено в песочнице.")
    return tree


def run_safe(source: str, *, max_output_chars: int = 2000) -> SandboxResult:
    """Transpile and run a .pai snippet with restricted builtins and no imports."""
    if len(source) > 4000:
        raise SandboxError("Код слишком длинный (максимум 4000 символов).")

    python_code = transpile(source)
    tree = _validate_python_ast(python_code)
    compiled = compile(tree, "<paithon_sandbox>", "exec")

    buf = io.StringIO()
    env: Dict[str, Any] = {"__builtins__": dict(SAFE_BUILTINS)}
    try:
        with redirect_stdout(buf):
            exec(compiled, env, env)  # noqa: S102 - AST & builtins are restricted above
    except Exception as exc:
        raise SandboxError(f"Ошибка выполнения: {type(exc).__name__}: {exc}") from exc

    output = buf.getvalue()
    if len(output) > max_output_chars:
        output = output[:max_output_chars] + "\n... (вывод обрезан)"
    return SandboxResult(python_code=python_code, stdout=output)
