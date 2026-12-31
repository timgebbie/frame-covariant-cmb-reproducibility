r"""The README-numbers gate: it passes on this tree, and it bites where it should.

Each mutation below is a defect the gate exists for, made on a copy of the README or the register
and never on the files: a stale reading, a reading attached to a comparison its instrument does not
make (criterion 5b's figure against the two routes to $C_\ell$ was this), a number on a covered row
that nothing accounts for, and a pending entry put right but still listed.
"""

from __future__ import annotations

import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_readme_numbers as gate  # noqa: E402

README = (ROOT / "README.md").read_text(encoding="utf-8")
REGISTER = tomllib.loads((ROOT / "config" / "readme-numbers.toml").read_text(encoding="utf-8"))


def _row(opening: str) -> str:
    return next(line for line in README.split("\n") if line.startswith(opening))


def test_the_gate_passes_on_this_tree():
    out = subprocess.run([sys.executable, str(ROOT / "scripts" / "check_readme_numbers.py")],
                         cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr


def test_a_stale_reading_fails():
    row = _row("| **D57**")
    mutated = README.replace(row, row.replace(r"4.6\times10^{-11}", r"4.7\times10^{-11}"))
    _, problems = gate.judge(mutated, REGISTER)
    assert any(p.startswith("d57-g39:") for p in problems), problems


def test_a_reading_on_another_comparison_fails():
    row = _row("| **D8**")
    mutated = README.replace(row, row.replace("(102) against (177)–(179)",
                                              "the mode route against the covariant route"))
    _, problems = gate.judge(mutated, REGISTER)
    assert any(p.startswith("d8-worst:") and "does not name" in p for p in problems), problems


def test_an_unaccounted_number_fails():
    row = _row("| **D60**")
    mutated = README.replace(row, row.replace(" |", r" and $9.9\times10^{-9}$ |", 1))
    _, problems = gate.judge(mutated, REGISTER)
    assert any("9.9\\times10^{-9}" in p for p in problems), problems


def test_pending_is_a_ratchet():
    register = dict(REGISTER, pending=[*REGISTER["pending"], "d60-g43"])
    _, problems = gate.judge(README, register)
    assert any(p.startswith("d60-g43:") and "strike it" in p for p in problems), problems
