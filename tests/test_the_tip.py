r"""The tip carries the current physics, its evidence and how to run it.

The PI's streamlining of 15 December 2026, made a check in
`scripts/check_release_hygiene.py` (`check_the_tip_is_current`) with the register
`provenance/RETIRED-v1.md`. These tests read the real tree for the parts that are
read from it, and plant a file for each kind of clutter the check must refuse:
a generator the harness does not run, a record with no live generator, and an
older release's notes at the root. Each planted file is removed after.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_release_hygiene as gate  # noqa: E402


def _tip_failures() -> list[str]:
    failures: list[str] = []
    gate.check_the_tip_is_current(failures)
    return failures


def test_the_live_tags_are_read_from_the_harness_whatever_the_script_is_called():
    live = gate.live_tags()
    assert "scripts/derive_ell_range.py" in live["D0"]
    assert "scripts/measure_frame_invariance.py" in live["D6"]
    assert "scripts/figure_f10_formation_surface.py" in live["F11"], (
        "F11 is F10's script with the radiation era solved")
    assert "D38" not in live


def test_the_register_is_read_as_tags_and_paths():
    retired = gate.retired_items()
    assert {"D3", "D38", "D39", "D40", "SUPPLEMENTARY-MATERIAL-v" + "1.2.0.tex"} <= retired
    assert not any(i.startswith("RELEASE-NOTES") for i in retired), (
        "earlier releases' notes are kept in release-notes/, not retired")
    assert "item" not in retired and not any(set(i) <= set("-: ") for i in retired)


def test_cited_tags_are_whole_tags():
    assert gate.cited_tags("D42 and F9, not D420 or ID3 or DF9") == {"D42", "F9"}


def test_the_real_tip_is_current():
    assert _tip_failures() == []


def test_no_ruling_is_left_pending_at_a_release(monkeypatch):
    monkeypatch.setattr(gate, "PENDING_RULING", {"D99": "planted by the test"})
    # On a development tree a pending ruling is allowed; the tree itself may be a release.
    monkeypatch.setattr(gate, "tree_version", lambda root: "9.9.9-dev")
    assert not any(f.startswith("D99:") for f in _tip_failures())
    monkeypatch.setattr(gate, "tree_version", lambda root: "9.9.9")
    assert any(f.startswith("D99: still awaiting a ruling") for f in _tip_failures())


@pytest.mark.parametrize("planted, said", [
    ("scripts/diagnostic_d99_tip_control.py", "a generator the harness does not run"),
    ("diagnostics/d98-tip-control.csv", "a record whose generator the harness does not run"),
    ("RELEASE-NOTES-v0.9.0.md", "an earlier release's notes at the root"),
    ("release-notes/stray.md", "holds earlier releases' notes and nothing else"),
])
def test_clutter_is_refused(planted, said):
    path = ROOT / planted
    assert not path.exists(), f"{planted} is already in the tree"
    path.write_text("# planted by tests/test_the_tip.py\n", encoding="utf-8")
    try:
        failures = _tip_failures()
        assert any(f.startswith(planted) and said in f for f in failures), failures
    finally:
        path.unlink()


def test_earlier_notes_are_kept_in_their_folder_and_the_current_at_the_root():
    from _versions import released_version

    current = f"RELEASE-NOTES-v{released_version(ROOT)}.md"
    assert (ROOT / current).is_file()
    assert sorted(p.name for p in ROOT.glob("RELEASE-NOTES-v*.md")) == [current]
    kept = sorted(p.name for p in (ROOT / "release-notes").glob("*.md"))
    assert kept and current not in kept
    assert "RELEASE-NOTES-v1.0.0.md" in kept
