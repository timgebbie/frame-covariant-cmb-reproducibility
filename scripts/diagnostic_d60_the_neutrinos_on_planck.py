#!/usr/bin/env python3
r"""D60: the neutrinos' closure (G-43) and what they do, in two recorded steps on Planck (sec:v180-test).

Four production transfers of Planck's temperature (S24's released route, every mode of F9's grid
to $k=1500$, the temperature and lensing samples to $\ell=2000$), in the same chunks and code:

- `photons`: v1.7.0's background, the photons alone (`PLANCK_PHOTONS`; G-38 shows it is v1.7.0's);
- `fluid`: the neutrinos at $N_{\rm eff}=3.044$ as a perfect fluid, their rows for $\ell\ge2$ absent;
- `free`: the neutrinos free-streaming, the release, their hierarchy closed at $\ell_{\max}=32$;
- `free48`: the same closed at $\ell_{\max}=48$.

**G-43**: from `free` to `free48`, $|\Delta C_\ell|/C_\ell$ below $10^{-4}$ at every sampled
$\ell\le1000$, on the production's grid, which includes its highest $k$.

**Recorded, not gated**: the two steps, `photons` to `fluid` (the density: equality later, the
sound horizon and the damping scale moved) and `fluid` to `free` (one background, so the
acoustic scale does not move and the step isolates the free streaming). Each step's
$\Delta C_\ell/C_\ell$, its accumulated $\Delta\chi^2=\sum\tfrac12(2\ell+1)(\Delta C_\ell/C_\ell)^2$ to
$\ell=1000$ and 2000, and the acoustic maxima of $D_\ell$ read by one estimator (`_peak.acoustic_maxima`
on the spectrum splined to every $\ell$ as the remapping splines it), positions and heights. The
registered signs for the second step: the maxima fall, and move to lower $\ell$.

USAGE
    python scripts/diagnostic_d60_the_neutrinos_on_planck.py --setting free --chunk 0 --chunks 6
    python scripts/diagnostic_d60_the_neutrinos_on_planck.py            the record
    python scripts/diagnostic_d60_the_neutrinos_on_planck.py --replot   its report
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import math
import os
import pickle
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _fingerprint import source_fingerprint as _digest  # noqa: E402
from _peak import acoustic_maxima  # noqa: E402

from functions.background.flrw import PLANCK_A_S, PLANCK_N_S  # noqa: E402
from functions.spectra import interface as s24  # noqa: E402
from functions.spectra.source_distance import accumulated_chi2  # noqa: E402

CSV_REL = ("diagnostics", "d60-the-neutrinos-on-planck.csv")
TXT_REL = ("diagnostics", "d60-the-neutrinos-on-planck-v1.8.0.txt")
K_MAX = 1500.0
CHUNKS = 6
#: Each setting's background and configuration.
SETTINGS = {
    "photons": ("PLANCK_PHOTONS", s24.RELEASED),
    "fluid": ("PLANCK", dataclasses.replace(s24.RELEASED, neutrinos="fluid")),
    "free": ("PLANCK", s24.RELEASED),
    "free48": ("PLANCK", dataclasses.replace(s24.RELEASED, nu_ell_max=48)),
}
G43_TOP = 1000
TOLERANCE = 1e-4
CHI2_TOPS = (1000, 2000)
MAXIMA = 6
COLUMNS = ("setting", "ell", "cl")


def _cache() -> Path:
    return Path(os.environ.get("D60_CACHE", Path(tempfile.gettempdir()) / "fccmb-d60"))


def _chunk_path(setting: str, chunk: int, chunks: int) -> Path:
    return _cache() / f"d60-{_digest(__file__)}-{setting}-{chunk}-of-{chunks}.pkl"


def run_chunk(setting: str, chunk: int, chunks: int) -> Path:
    path = _chunk_path(setting, chunk, chunks)
    if not path.exists():
        model, configuration = SETTINGS[setting]
        part = s24.transfer_chunk(model, configuration=configuration, ells=s24.TEMPERATURE_SAMPLE,
                                  k_max=K_MAX, lensing_ells=s24.LENSING_SAMPLE, chunk=chunk,
                                  chunks=chunks)
        _cache().mkdir(parents=True, exist_ok=True)
        partial = path.with_name(path.name + ".partial")
        partial.write_bytes(pickle.dumps(part))
        os.replace(partial, path)
    return path


def spectrum(setting: str, chunks: int) -> tuple[np.ndarray, np.ndarray, dict]:
    parts = []
    for chunk in range(chunks):
        run_chunk(setting, chunk, chunks)
        parts.append(pickle.loads(_chunk_path(setting, chunk, chunks).read_bytes()))
    model, configuration = SETTINGS[setting]
    tr = s24.transfer(model, configuration=configuration, ells=s24.TEMPERATURE_SAMPLE,
                      k_max=K_MAX, lensing_ells=s24.LENSING_SAMPLE, chunks=parts)
    # C_l at every sampled multipole to 2000, as D52 forms its record's: the transfer's
    # quadrature against the primordial power, at Planck's (A_s, n_s).
    power = s24.primordial_power(tr.k, n_s=PLANCK_N_S, amplitude=s24.primordial_amplitude(
        PLANCK_A_S, PLANCK_N_S, s24.model_spec(model).hubble_h))
    cl = s24._quadrature(tr.ell, tr.k, tr.values, power)
    return np.asarray(tr.ell, dtype=int), np.asarray(cl, dtype=float), \
        dataclasses.asdict(tr.certificate)


def compute(chunks: int) -> tuple[list[list], dict]:
    rows, certificates = [], {}
    for setting in SETTINGS:
        ell, cl, certificates[setting] = spectrum(setting, chunks)
        rows += [[setting, int(l), float(c)] for l, c in zip(ell, cl)]
    return rows, certificates


def _write_csv(rows, certificates, stamp: str) -> None:
    with ROOT.joinpath(*CSV_REL).open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"# sources: {stamp}\n")
        fh.write(f"# certificates: {certificates!r}\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        for setting, ell, cl in rows:
            w.writerow([setting, int(ell), repr(float(cl))])


def _from_csv():
    path = ROOT.joinpath(*CSV_REL)
    here = _digest(__file__)
    stamp = ""
    if path.exists():
        with path.open(encoding="utf-8") as fh:
            stamp = fh.readline().strip().removeprefix("# sources: ")
    if stamp != here:
        print(f"REFUSED: the CSV carries {stamp or 'nothing'} and this tree's sources are "
              f"{here}. --replot draws only numbers this code computed (T-54); run without it.")
        return None
    with path.open(encoding="utf-8") as fh:
        table = [r for r in csv.reader(fh) if r and not r[0].startswith("#")]
    spectra: dict[str, tuple[list, list]] = {}
    for setting, ell, cl in table[1:]:
        spectra.setdefault(setting, ([], []))
        spectra[setting][0].append(int(ell))
        spectra[setting][1].append(float(cl))
    return {s: (np.array(e), np.array(c)) for s, (e, c) in spectra.items()}, here


def maxima(ell: np.ndarray, cl: np.ndarray) -> list[tuple[float, float]]:
    """The acoustic maxima of $D_\\ell$, splined to every multipole as the remapping splines it."""
    every = s24._every_multipole(ell, cl, 1, 1, int(ell[-1]))
    multipole = np.arange(2, int(ell[-1]) + 1)
    d_ell = multipole * (multipole + 1.0) * every[2:] / (2.0 * math.pi)
    found = acoustic_maxima(multipole, d_ell)[:MAXIMA]
    return [(float(p), float(d_ell[int(p) - 2])) for p in found]


def report(spectra: dict, stamp: str) -> int:
    lines: list[str] = []

    def say(text: str = "") -> None:
        print(text)
        lines.append(text)

    say(__doc__.split("USAGE")[0].rstrip())
    say()
    say(f"sources: {stamp}")
    ell = spectra["free"][0]
    for setting in SETTINGS:
        if not np.array_equal(spectra[setting][0], ell):
            raise SystemExit(f"REFUSED: {setting}'s multipoles differ from the release's")
    low = ell <= G43_TOP
    closure = np.abs(spectra["free48"][1] - spectra["free"][1]) / np.abs(spectra["free"][1])
    worst = float(np.max(closure[low]))
    at = int(ell[low][int(np.argmax(closure[low]))])
    say()
    say(f"G-43, the closure from l_max 32 to 48: |dC_l|/C_l up to {worst:.1e} at l = {at} "
        f"(to l = {G43_TOP}); beyond, up to {float(np.max(closure[~low])):.1e}")
    for before, after, name in (("photons", "fluid", "the density: the photons alone to the "
                                                     "neutrinos as a fluid"),
                                ("fluid", "free", "the free streaming: the fluid to the release")):
        share = (spectra[after][1] - spectra[before][1]) / spectra[before][1]
        say()
        say(f"STEP {name}")
        say("  dC_l/C_l at l = " + ", ".join(
            f"{int(l)}: {s:+.3e}" for l, s in zip(ell, share) if int(l) in (2, 10, 30, 100, 220, 500,
                                                                           800, 1000, 1500, 2000)))
        for top in CHI2_TOPS:
            keep = ell <= top
            # The samples stand for every multipole between them: spline the share.
            every = np.interp(np.arange(2, top + 1), ell[keep], share[keep])
            say(f"  accumulated delta chi^2 to l = {top}: "
                f"{accumulated_chi2(np.arange(2, top + 1), every):.4g}")
        m_before, m_after = maxima(ell, spectra[before][1]), maxima(ell, spectra[after][1])
        say("  maxima of D_l:  l before -> after (shift)    height before -> after (ratio)")
        for (lb, hb), (la, ha) in zip(m_before, m_after):
            say(f"    {lb:6.0f} -> {la:6.0f} ({la - lb:+4.0f})      {hb:.4e} -> {ha:.4e} ({ha / hb:.4f})")
    say()
    fall = [ha < hb for (_, hb), (_, ha) in zip(maxima(ell, spectra["fluid"][1]),
                                                maxima(ell, spectra["free"][1]))]
    lower = [la < lb for (lb, _), (la, _) in zip(maxima(ell, spectra["fluid"][1]),
                                                 maxima(ell, spectra["free"][1]))]
    say(f"recorded: the second step's registered signs, maxima falling {sum(fall)} of {len(fall)}, "
        f"moving to lower l {sum(lower)} of {len(lower)}")
    ok = math.isfinite(worst) and worst < TOLERANCE
    say(f"{'PASS' if ok else 'FAIL'}  G-43 l_max 32 -> 48 moves Planck's C_l at l <= {G43_TOP} by "
        f"{worst:.1e} of C_l against {TOLERANCE:.0e}, on the production's grid to k = {K_MAX:.0f}")
    ROOT.joinpath(*TXT_REL).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--setting", choices=sorted(SETTINGS))
    ap.add_argument("--chunk", type=int)
    ap.add_argument("--chunks", type=int, default=CHUNKS)
    ap.add_argument("--replot", action="store_true")
    args = ap.parse_args()
    if args.chunk is not None:
        if not args.setting:
            ap.error("--chunk needs --setting")
        run_chunk(args.setting, args.chunk, args.chunks)
        return 0
    if not args.replot:
        _write_csv(*compute(args.chunks), _digest(__file__))
    loaded = _from_csv()
    if loaded is None:
        return 1
    return report(*loaded)


if __name__ == "__main__":
    raise SystemExit(main())
