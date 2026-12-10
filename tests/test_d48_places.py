"""D48's place rule: which neighbouring modes lie on different crossings (sec:release-v151, (i-b)).

The rule reads only the exit epochs, so it is scored here on epochs whose places
are known: a smooth, steep fall like the exit's at low k, which is no place; a
smooth stretch with three jumps, two of them side by side; and jumps below the
size the rule names, which are not places.
"""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import diagnostic_d48_the_photons_exit as d48  # noqa: E402


def test_a_steep_smooth_fall_is_no_place():
    ks = np.linspace(0.05, 20.0, 60)
    exits = 3.2 * np.exp(-ks / 4.0) + 0.5
    assert d48.places(ks, exits) == []


def test_jumps_are_found_and_neighbouring_jumps_are_both_found():
    ks = np.linspace(800.0, 900.0, 301)
    exits = 0.40 - 1e-4 * (ks - 800.0)
    exits[100:] += 0.05            # one jump, between modes 99 and 100
    exits[200:] -= 0.03            # two side by side: 199|200 and 200|201
    exits[201:] += 0.02
    found = d48.places(ks, exits)
    assert [(round(lo, 3), round(mv, 3)) for lo, _, mv in found] == [
        (round(ks[99], 3), 0.05), (round(ks[199], 3), -0.03), (round(ks[200], 3), 0.02)]


def test_a_move_below_the_named_size_is_no_place():
    ks = np.linspace(800.0, 900.0, 301)
    exits = 0.40 - 1e-4 * (ks - 800.0)
    exits[150:] += 0.8 * d48.MOVE
    assert d48.places(ks, exits) == []


def test_the_register_names_both_paths():
    register = tomllib.loads((ROOT / "config" / "photon-exit.toml").read_text(encoding="utf-8"))
    assert set(register["places"]) == set(d48.PATHS)
