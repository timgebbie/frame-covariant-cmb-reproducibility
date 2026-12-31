r"""D61, the TT feature ledger: its estimator is the shared one, and its record is current.

The ledger reads extrema by `_peak`'s prominence rule and refines them with the Lagrange vertex
`_peak.first_acoustic_peak` uses; the late share is F10's. Each is held here to the instrument it
restates, so neither can drift from its source. The record itself is replotted, which refuses a
stamp this tree did not compute and inputs that have moved since the ledger read them.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))

import diagnostic_d61_the_tt_features as d61  # noqa: E402
from _peak import first_acoustic_peak  # noqa: E402

from functions.spectra import interface as s24  # noqa: E402


def _current_planck() -> np.ndarray:
    rec = d61._d52((ROOT / d61.D52["PLANCK"]).read_text(encoding="utf-8"))
    return d61.d_ell(s24._every_multipole(rec["ell"], rec["cl"], 1, 1, d61.TOP))


def test_the_vertex_is_the_first_peaks_vertex():
    d = _current_planck()
    ell = np.arange(2, d.size, dtype=float)
    position, _ = first_acoustic_peak(ell, d[2:])
    at = float(ell[int(np.argmin(np.abs(ell - position)))])
    vertex, height = d61.vertex(ell, d[2:], at)
    assert vertex == pytest.approx(position, abs=1e-9)
    assert height >= float(d[int(at)])


def test_the_late_share_is_f10s():
    import figure_f10_formation_surface as f10

    text = (ROOT / d61.F11).read_text(encoding="utf-8")
    share = d61.late_share(text)
    lines = text.split("\n")
    meta = lines[1].split()
    eta_star, eta_0 = float(meta[2]), float(meta[4])
    import csv
    import io
    rows = [r for r in csv.DictReader(io.StringIO("\n".join(lines[2:]))) if r["frame"] == "cdm"]
    ells = sorted({int(r["ell"]) for r in rows})
    sl = np.array(sorted({float(r["eta"]) for r in rows}))
    acc = np.zeros((len(ells), sl.size))
    for r in rows:
        acc[ells.index(int(r["ell"])), int(np.nonzero(sl == float(r["eta"]))[0][0])] = float(r["c_ell"])
    theirs = f10._late_share(acc, sl, eta_star, eta_0)
    assert np.allclose([share[l] for l in ells], theirs, rtol=0, atol=1e-15)


def test_the_scales_are_the_registered_backgrounds():
    """Equality at z = 5756 with the photons alone and 3403 with the neutrinos (P1-T's ledger)."""
    photons, neutrinos = d61.scales("PLANCK_PHOTONS"), d61.scales("PLANCK")
    assert round(photons["z_eq"]) == 5756 and round(neutrinos["z_eq"]) == 3403
    assert neutrinos["ell_A"] > photons["ell_A"] and neutrinos["ell_eq"] < photons["ell_eq"]


def test_the_record_replots():
    out = subprocess.run([sys.executable, str(ROOT / "scripts" / "diagnostic_d61_the_tt_features.py"),
                          "--replot"], cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "sign(s) the other way" in out.stdout
