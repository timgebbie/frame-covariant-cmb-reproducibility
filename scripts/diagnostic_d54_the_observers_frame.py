r"""D54: v1.7.0's observer's own frame on the key figure's patch, recorded and not gated.

Two four-velocities at the receiver see one photon distribution, related exactly by
$\Pi_C(\mathbf e_C)=\mathcal D^4\Pi_N(\mathbf e_N)$, $\mathcal D=\gamma(1-v_ae^a)$, with the directions
related by the exact aberration (Paper 1 v1.2.5, Sec. VI B): the operation that makes the
threadings agree. The observer's motion relative to the threading is carried by the same
operation (`functions.spectra.patch.aberrated`). It is applied as an exact remapping to paired
realisations of the key figure's 10-degree patch, simulated from the bundle's own lensed spectrum
(D52's record on Planck, at Planck's $(A_s,n_s)$), at $\beta=1.2\times10^{-3}$ and the patch's centre
at 0, 45, 90, 135 and 180 degrees from the motion. Recorded at each angle:

- **the local angular scale**, read from the remapping's own Jacobian at the patch's centre,
  against $\beta\cos\theta$ (registered: it changes by $\beta\cos\theta$);
- **the Doppler factor** at the centre, against $\gamma(1+\beta\cos\theta)$;
- **the modes' decorrelation**, $1-r$ in annuli of $\ell$, $r$ the paired realisations' Fourier
  correlation: how far the remapping mixes the patch's modes, of order $(\beta\ell)$ against the
  patch's resolution $2\pi/\text{side}=36$. The observed patch is pointed at the image of the
  threading's centre, so the aberration's bulk shift, $\beta\sin\theta$ (4 arcminutes at 90
  degrees), a translation of the whole patch, is left out, and the kinematic dipole $\mathcal D-1$,
  whose gradient across the patch is ten times the fluctuations, is removed as an observer
  removes it;
- **the control**: at $\beta=0$ the remapping is the identity, to the cubic spline's own rounding.

In the full-sky spectrum the change is second order in $\beta$ and is not computed here.

USAGE
    python scripts/diagnostic_d54_the_observers_frame.py            the record and its report
    python scripts/diagnostic_d54_the_observers_frame.py --replot   the report from the stamped CSV
"""

from __future__ import annotations

import argparse
import ast
import csv
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _fingerprint import source_fingerprint as _digest  # noqa: E402

from functions.spectra import interface as s24  # noqa: E402
from functions.spectra import patch as sky  # noqa: E402
from functions.spectra.lensing import remap  # noqa: E402

CSV_REL = ("diagnostics", "d54-the-observers-frame.csv")
TXT_REL = ("diagnostics", "d54-the-observers-frame-v1.7.0.txt")
D52_SCRIPT = ROOT / "scripts" / "diagnostic_d52_the_lensed_spectrum.py"
D52_CSV = ROOT / "diagnostics" / "d52-the-lensed-spectrum.csv"
#: The observer's speed relative to the threading, observationally about this.
BETA = 1.2e-3
ANGLES = (0.0, 45.0, 90.0, 135.0, 180.0)
#: The key figure's patch: 512 pixels over 10 degrees.
N, SIDE = 512, math.radians(10.0)
SEEDS = (20261216, 20261217, 20261218, 20261219)
#: Bands of l to D52's production top, 2000, where the patch's spectrum ends.
BANDS = ((200, 500), (500, 1000), (1000, 1500), (1500, 2000))
TOP = s24.REMAPPING_TOP
COLUMNS = ("angle", "beta_cos", "scale", "doppler", "doppler_expected") + tuple(
    f"decorrelation_{lo}_{hi}" for lo, hi in BANDS)


def _d52_spectrum() -> np.ndarray:
    """D52's lensed $C_\\ell$ on Planck, at every multipole to `TOP`, checked current (T-54)."""
    with D52_CSV.open(encoding="utf-8") as fh:
        stamp = fh.readline().strip().removeprefix("# sources: ")
        if stamp != _digest(D52_SCRIPT):
            raise SystemExit(f"REFUSED: D52's record carries {stamp} and its sources are "
                             f"{_digest(D52_SCRIPT)}: run D52 first (T-54).")
        fh.readline()
        rows = [r for r in csv.reader(fh) if r and r[0] != "spectrum"]

    def picked(kind):
        pairs = [(int(float(r[2])), float(r[3])) for r in rows
                 if r[0] == kind and r[1] == "released" and float(r[2]) <= TOP]
        ell_, values = zip(*pairs)
        return np.array(ell_), np.array(values)

    cl, cpsi = s24._remapping_inputs(*picked("T"), *picked("psi"))
    change, _ = remap(cl, cpsi)
    return cl + change


def _correlation(a: np.ndarray, b: np.ndarray, patch: sky.Patch) -> dict:
    window = np.outer(*(2 * [np.hanning(patch.n)]))
    fa = np.fft.fft2((a - a.mean()) * window)
    fb = np.fft.fft2((b - b.mean()) * window)
    ell = patch.multipole
    out = {}
    for lo, hi in BANDS:
        band = (ell >= lo) & (ell < hi)
        cross = np.real(np.sum(fa[band] * np.conj(fb[band])))
        out[(lo, hi)] = 1.0 - cross / math.sqrt(np.sum(np.abs(fa[band]) ** 2)
                                                * np.sum(np.abs(fb[band]) ** 2))
    return out


def _jacobian_scale(angle: float, patch: sky.Patch) -> float:
    """One observed pixel across the centre is $J$ of the threading's: the observed angular scale
    is the threading's over $J$, so multipoles grow by $J$. Returns $J-1$."""
    rows, _, _ = sky.aberration_map(patch, beta=BETA, angle=math.radians(angle), centred=True)
    c = patch.n // 2
    return 0.5 * (rows[c + 1, c] - rows[c - 1, c]) - 1.0


def compute() -> tuple[list[list[float]], dict]:
    cl = _d52_spectrum()
    patch = sky.Patch(N, SIDE)
    rows = []
    for angle in ANGLES:
        bands = {b: 0.0 for b in BANDS}
        for seed in SEEDS:
            rest = sky.real_map(sky.gaussian_field(patch, cl, np.random.default_rng(seed)))
            seen, doppler = sky.aberrated(rest, patch, beta=BETA, angle=math.radians(angle),
                                          centred=True)
            # The kinematic dipole, D - 1, is removed as an observer removes it; what is left is
            # the fluctuations, remapped and modulated by D.
            for b, v in _correlation(rest, seen - (doppler - 1.0), patch).items():
                bands[b] += v / len(SEEDS)
        c = N // 2
        cos_a = math.cos(math.radians(angle))
        gamma = 1.0 / math.sqrt(1.0 - BETA**2)
        rows.append([angle, BETA * cos_a, _jacobian_scale(angle, patch), float(doppler[c, c]),
                     gamma * (1.0 + BETA * cos_a)] + [bands[b] for b in BANDS])
    rest = sky.real_map(sky.gaussian_field(patch, cl, np.random.default_rng(SEEDS[0])))
    same, doppler = sky.aberrated(rest, patch, beta=0.0, angle=math.radians(45.0), centred=True)
    found = {"control": float(np.max(np.abs(same - rest)) / np.max(np.abs(rest))),
             "control_doppler": float(np.max(np.abs(doppler - 1.0))),
             "resolution": 2.0 * math.pi / SIDE, "beta": BETA, "pixel_arcmin": math.degrees(SIDE / N) * 60}
    return rows, found


def _write_csv(rows, found, stamp: str) -> None:
    path = ROOT.joinpath(*CSV_REL)
    with path.open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"# sources: {stamp}\n")
        fh.write(f"# summary: {found!r}\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        for row in rows:
            w.writerow([repr(float(v)) for v in row])


def _from_csv():
    path = ROOT.joinpath(*CSV_REL)
    here = _digest(__file__)
    if not path.exists():
        print("REFUSED: no record to replot; run without --replot.")
        return None
    with path.open(encoding="utf-8") as fh:
        stamp = fh.readline().strip().removeprefix("# sources: ")
        found = ast.literal_eval(fh.readline().strip().removeprefix("# summary: "))
        table = [r for r in csv.reader(fh) if r]
    if stamp != here:
        print(f"REFUSED: the CSV carries {stamp or 'nothing'} and this tree's sources are "
              f"{here}. --replot draws only numbers this code computed (T-54); run without it.")
        return None
    return [dict(zip(table[0], map(float, r))) for r in table[1:]], found, here


def report(rows, found, stamp: str) -> int:
    lines: list[str] = []

    def say(text: str = "") -> None:
        print(text)
        lines.append(text)

    say(__doc__.split("USAGE")[0].rstrip())
    say()
    say(f"sources: {stamp}")
    say(f"beta = {found['beta']:.1e}; patch 10 degrees, pixel {found['pixel_arcmin']:.2f} arcmin, "
        f"resolution 2 pi / side = {found['resolution']:.0f}; {len(SEEDS)} paired realisations")
    say()
    say("angle  beta cos   scale      Doppler-1  expected   1-r by band of l: "
        + "  ".join(f"{lo}-{hi}" for lo, hi in BANDS))
    for r in rows:
        say(f"{r['angle']:5.0f}  {r['beta_cos']:+.2e}  {r['scale']:+.3e}  "
            f"{r['doppler'] - 1.0:+.3e}  {r['doppler_expected'] - 1.0:+.3e}   "
            + "  ".join(f"{r[f'decorrelation_{lo}_{hi}']:.1e}" for lo, hi in BANDS))
    worst_scale = max(abs(r["scale"] - r["beta_cos"]) for r in rows)
    worst_doppler = max(abs(r["doppler"] - r["doppler_expected"]) for r in rows)
    say()
    say(f"RECORDED  the local angular scale changes by beta cos(theta), to {worst_scale:.1e} "
        f"(beta^2 is {BETA**2:.1e}); the Doppler factor at the centre is gamma(1 + beta cos), to "
        f"{worst_doppler:.1e}")
    say("RECORDED  the modes' decorrelation grows with l and with |cos theta|: the remapping "
        "mixes the patch's modes at order beta l against its resolution")
    sound = found["control"] < 1e-9 and found["control_doppler"] == 0.0
    say(f"{'PASS' if sound else 'FAIL'}  the control: at beta = 0 the remapping is the identity, "
        f"to {found['control']:.1e}")
    ROOT.joinpath(*TXT_REL).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return 0 if sound else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--replot", action="store_true",
                    help="write the report from the stamped CSV alone")
    args = ap.parse_args()
    if not args.replot:
        rows, found = compute()
        _write_csv(rows, found, _digest(__file__))
    loaded = _from_csv()
    if loaded is None:
        return 1
    return report(*loaded)


if __name__ == "__main__":
    raise SystemExit(main())
