"""T-223: every text the bundle writes is written with LF, on Windows too.

`Path.write_text` and `open(..., "w")` translate "\n" to the platform's line
ending unless `newline` is given. A report written on Windows with CRLF changes
its checksum, and the manifests taken before git normalises it are wrong.
"""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _mode(call: ast.Call) -> str | None:
    if len(call.args) >= 2 and isinstance(call.args[1], ast.Constant):
        return call.args[1].value
    for kw in call.keywords:
        if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
            return kw.value.value
    return None


def _offenders():
    for path in sorted([*ROOT.glob("scripts/*.py"), *ROOT.glob("functions/**/*.py")]):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            keywords = {kw.arg for kw in node.keywords}
            func = node.func
            if isinstance(func, ast.Attribute) and func.attr == "write_text":
                if "newline" not in keywords:
                    yield f"{path.relative_to(ROOT)}:{node.lineno}"
            elif (isinstance(func, ast.Name) and func.id == "open") or (
                    isinstance(func, ast.Attribute) and func.attr == "open"):
                mode = _mode(node) if isinstance(func, ast.Name) else (
                    node.args[0].value if node.args and isinstance(node.args[0], ast.Constant)
                    else None)
                if isinstance(mode, str) and ("w" in mode or "a" in mode) and "b" not in mode \
                        and "newline" not in keywords:
                    yield f"{path.relative_to(ROOT)}:{node.lineno}"


def test_every_text_writer_fixes_its_line_ending():
    offenders = list(_offenders())
    assert not offenders, offenders
