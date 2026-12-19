"""PythonSanskrit — Python dialect with Sanskrit (Devanagari) keywords."""

from .lexer import Lexer, LexerError
from .parser import Parser, ParserError
from .transpiler import Transpiler, transpile
from .diagnostics import SanskritSyntaxError, suggest_keyword
from .sandbox import run_safe, SandboxError

__version__ = "3.1.0"

__all__ = [
    "__version__",
    "Lexer",
    "LexerError",
    "Parser",
    "ParserError",
    "Transpiler",
    "transpile",
    "run_safe",
    "SandboxError",
    "SanskritSyntaxError",
    "suggest_keyword",
]
