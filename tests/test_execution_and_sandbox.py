"""Execution tests for .pai examples and sandbox security."""

from pathlib import Path
import pytest

from paithon_sunscript.sandbox import SandboxError, run_safe
from paithon_sunscript.cli import main as cli_main

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"


def test_run_hello_example():
    src = (EXAMPLES_DIR / "hello.pai").read_text(encoding="utf-8")
    res = run_safe(src)
    assert "नमस्ते विश्व" in res.stdout


def test_run_basics_v2_example():
    src = (EXAMPLES_DIR / "basics_v2.pai").read_text(encoding="utf-8")
    res = run_safe(src)
    lines = res.stdout.strip().splitlines()
    assert lines[0] == "x положительно"
    assert lines[1:6] == ["5", "4", "3", "2", "1"]
    assert lines[-1] == "15"


def test_run_fibonacci_example():
    src = (EXAMPLES_DIR / "fibonacci.pai").read_text(encoding="utf-8")
    res = run_safe(src)
    assert res.stdout.strip() == "[0, 1, 1, 2, 3, 5, 8, 13]"


def test_sandbox_blocks_imports_and_dunder():
    with pytest.raises(SandboxError):
        run_safe("आनय os\nअस्ति os.listdir('.')")

    with pytest.raises(SandboxError):
        run_safe('भवतु x = "".__class__')


def test_cli_transpile_and_run_and_keywords(capsys):
    rc = cli_main(["keywords"])
    assert rc == 0
    assert "अस्ति" in capsys.readouterr().out

    rc = cli_main(["run", str(EXAMPLES_DIR / "fibonacci.pai")])
    assert rc == 0
    assert "[0, 1, 1, 2, 3, 5, 8, 13]" in capsys.readouterr().out

    rc = cli_main(["transpile", str(EXAMPLES_DIR / "hello.pai")])
    assert rc == 0
    assert "print(" in capsys.readouterr().out
