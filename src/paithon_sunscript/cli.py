"""Command-line interface for PaithonAncientSunScript (.pai)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import __version__
from .lexer import LexerError
from .parser import ParserError
from .telegram_runtime import format_keywords_table
from .transpiler import transpile


def run_file(path: Path, *, extra_globals: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Read, transpile, and execute a .pai file."""
    source = path.read_text(encoding="utf-8")
    py_code = transpile(source)
    env: Dict[str, Any] = {"__name__": "__main__", "__file__": str(path)}
    if extra_globals:
        env.update(extra_globals)
    exec(compile(py_code, str(path), "exec"), env, env)  # noqa: S102
    return env


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="paithon-sunscript",
        description="PaithonAncientSunScript — транспайлер санскритского диалекта Python (.pai)",
    )
    p.add_argument("--version", action="version", version=f"PaithonAncientSunScript {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="Выполнить .pai файл")
    p_run.add_argument("file", type=Path, help="Путь к .pai файлу")

    p_tr = sub.add_parser("transpile", help="Показать сгенерированный Python-код")
    p_tr.add_argument("file", type=Path, help="Путь к .pai файлу")
    p_tr.add_argument("-o", "--output", type=Path, default=None, help="Сохранить .py в файл")

    p_bot = sub.add_parser("bot", help="Запустить Telegram-бота на санскрите (.pai)")
    p_bot.add_argument(
        "file",
        type=Path,
        nargs="?",
        default=Path("examples/telegram_bot.pai"),
        help="Путь к .pai файлу бота (по умолчанию examples/telegram_bot.pai)",
    )

    sub.add_parser("keywords", help="Показать таблицу санскритских ключевых слов")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "keywords":
        print(format_keywords_table())
        return 0

    file_path: Path = args.file
    if not file_path.is_file():
        print(f"Файл не найден: {file_path}", file=sys.stderr)
        return 2

    try:
        if args.command == "transpile":
            py_code = transpile(file_path.read_text(encoding="utf-8"))
            if args.output:
                args.output.write_text(py_code + "\n", encoding="utf-8")
                print(f"Сохранено в {args.output}")
            else:
                print(py_code)
            return 0

        if args.command in ("run", "bot"):
            run_file(file_path)
            return 0
    except (LexerError, ParserError) as exc:
        print(f"Синтаксическая ошибка: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
