"""**T-211.** A stamp covers the sibling scripts its generator imports."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import _fingerprint  # noqa: E402


DIAGNOSTICS_ON_THE_SCALES = (
    "diagnostic_d42_does_the_source_oscillate_in_k.py",
    "diagnostic_d44_the_line_of_sight_in_invariant_slots.py",
    "diagnostic_d45_the_slots_sum_back.py",
)


def test_d42_d44_and_d45_see_the_scales_they_take_r_s_from():
    for name in DIAGNOSTICS_ON_THE_SCALES:
        siblings = {p.name for p in _fingerprint.sibling_imports(ROOT / "scripts" / name)}
        assert "_model_scales.py" in siblings, (name, sorted(siblings))


def test_the_model_tables_notes_do_not_move_the_diagnostics_stamps():
    """**T-216.** The scales live apart from the table that renders them, so a
    change to a note moves the table's stamp and no diagnostic's."""
    for name in DIAGNOSTICS_ON_THE_SCALES:
        siblings = {p.name for p in _fingerprint.sibling_imports(ROOT / "scripts" / name)}
        assert "make_model_table.py" not in siblings, (name, sorted(siblings))
    table = {p.name for p in _fingerprint.sibling_imports(ROOT / "scripts" / "make_model_table.py")}
    assert "_model_scales.py" in table, sorted(table)


def test_f9_sees_the_peak_finder_it_reports_with():
    siblings = {p.name for p in _fingerprint.sibling_imports(
        ROOT / "scripts" / "figure_f9_acoustic_spectrum.py")}
    assert {"_peak.py", "_fingerprint.py"} <= siblings, sorted(siblings)


def test_a_change_to_an_imported_sibling_changes_the_stamp(tmp_path, monkeypatch):
    (tmp_path / "functions").mkdir()
    (tmp_path / "functions" / "physics.py").write_text("X = 1\n", encoding="utf-8")
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    (scripts / "helper.py").write_text("def r_s():\n    return 0.0368\n", encoding="utf-8")
    caller = scripts / "generator.py"
    caller.write_text("from helper import r_s\n", encoding="utf-8")
    monkeypatch.setattr(_fingerprint, "ROOT", tmp_path)
    before = _fingerprint.source_fingerprint(caller)
    (scripts / "helper.py").write_text("def r_s():\n    return 0.0369\n", encoding="utf-8")
    assert _fingerprint.source_fingerprint(caller) != before, (
        "a generator's stamp did not move when the sibling it imports changed")
