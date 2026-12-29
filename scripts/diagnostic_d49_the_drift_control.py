r"""D49: v1.6.0's Step 1, the seamless control, scored on the pairs named before the run.

For each pair (`functions.spectra.drift_control.PAIRS`: $k_T\in\{15,30\}$, $k_L\in\{3,10,30\}$,
angles $0^\circ,60^\circ,90^\circ$) the hierarchy's drift, from Table I's aberration rows, is
integrated along the background ray and set against (q)'s target, each source lensed by its own
$\psi_s$ with the aberration at emission. Everything is compared by the angular amplitude
$A_\ell=[\sum_m|a_{\ell m}|^2/(2\ell+1)]^{1/2}$ over the control's range of $\ell$, from 2 to where the
drift's $A_\ell$ falls below $10^{-3}$ of its largest, as a fraction of the drift's largest:

- **(q)** the drift against its target, the gradient through the source's position: below 1%;
  beside it the registered second form, the whole sky's gradient with
  $-(\Delta\mathbf e_\perp-\boldsymbol\alpha_s)$, and the reading v1.6.9 withdrew, the whole
  sky's gradient with $-\Delta\mathbf e_\perp$;
- **the negative control**, the deflection counted twice: must miss by the drift's own size;
- **(r)** $\mathcal D_A$ from $\Phi_A$ and $\mathcal D_H$ from $-\Phi_H$, each against its own target,
  and their sum against the drift of $\Phi_A-\Phi_H$;
- **(p)** zero when either factor is zero, to the last bit; $\lambda\mu$ under scaling;
- **(v)** the rows' truncation doubled: below 1%;
- the rows themselves: their $(G\cdot\mathbf e)$ part zero, their transverse part $\partial_\mu F$.

Every pair is scored in both orderings: as named, and with the roles swapped
(`drift_control.PAIRS_SECOND`), the temperature mode's $G$ on the lens mode's $\partial_e\tau$.
(q) and (r) are registered on the first; the second is recommended, and is the drift's second
ordering the remainder is compared with.

USAGE
    python scripts/diagnostic_d49_the_drift_control.py --pair 4    one pair, cached (run package)
    python scripts/diagnostic_d49_the_drift_control.py             every pair, then the record
    python scripts/diagnostic_d49_the_drift_control.py --replot    the report from the stamped CSV
    ... --model LCDM | EdS                                          another background (v1.7.0)
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import _backgrounds as bgs  # noqa: E402
from _fingerprint import source_fingerprint as _digest  # noqa: E402

from functions.spectra import drift_control as dc  # noqa: E402
from functions.spectra import interface as s24  # noqa: E402
from functions.spectra import two_frame  # noqa: E402
from functions.spectra.decoupling import F2_DEFAULT  # noqa: E402
from functions.spectra.transfer import shape_parameter  # noqa: E402

CSV_REL = ("diagnostics", "d49-the-drift-control.csv")
TXT_REL = ("diagnostics", "d49-the-drift-control-v1.6.0.txt")
#: The environment's grid resolves the second-order phase at |k_T + k_L| <= 60.
ENV_K_MAX = 64.0
#: As registered: (q), (r) and (v) at 1% of the drift's largest amplitude.
TOLERANCE = 1e-2
#: The control's range of l ends where the drift's amplitude falls below this share of its largest.
RANGE_FLOOR = 1e-3
COLUMNS = ("k_t", "k_l", "angle", "ell_top", "n_theta", "rows_max", "drift_max", "q_position",
           "q_second", "q_full", "ordering", "negative", "r_a", "r_h", "r_sum", "halves_ratio",
           "part_a", "part_h", "p_zero", "p_scale", "v_rows", "rows_a", "rows_b")
#: The background, set by `--model` (`_backgrounds`); Planck's records keep v1.6.0's names.
MODEL = "PLANCK"


def environment(k_max: float = ENV_K_MAX):
    model = s24.MODELS[MODEL]
    bg = model.background
    return two_frame.build_environment(
        k_max, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda, omega_r=bg.omega_r, nu_fraction=bg.nu_fraction,
        omega_b_h2=model.omega_b_h2, transfer_gamma=shape_parameter(bg.omega_m, model.hubble_h),
        hubble_h=model.hubble_h, f_2=F2_DEFAULT, line_of_sight_weight="printed",
        acoustic_start="radiation era", potential="solved", transition="a5")


def _rows(pair, env, bracket, grid, top):
    x, w = np.polynomial.legendre.leggauss(top + 40)
    field, _ = dc.field_at_ray_time(pair.k_t, x, env, bracket)
    return dc.drift_rows(dc.legendre_coefficients(field, x, w, top), -grid.cos_theta,
                         legendre=True)


ALL_PAIRS = dc.PAIRS + dc.PAIRS_SECOND


def pairs() -> list:
    """Both role orders on Planck; one on the other backgrounds (sec:v170-construction): the swap
    tests the operator's symmetry, which is the code's and not the background's."""
    return list(ALL_PAIRS) if MODEL == "PLANCK" else list(dc.PAIRS)


def score_pair(index: int) -> dict:
    return score(ALL_PAIRS[index], ordering=1.0 if index < len(dc.PAIRS) else 2.0)


def grid_for(pair, eta_0: float) -> tuple[int, int]:
    """The sky's rows in cos(theta), and the drift rows' truncation."""
    return int((pair.k_t + pair.k_l) * eta_0) + 40, int(pair.k_t * eta_0) + 60


def skies(pair, env, *, part: int = 0, parts: int = 1) -> dict:
    """Every sky a pair's scores read, on every `parts`-th row of the sky from `part`: the ladder's
    long rungs (D55) are computed in parts and assembled; D49's pairs in one."""
    eta_0 = float(env.background.eta_0)
    n_theta, top = grid_for(pair, eta_0)
    whole = dc.sky(n_theta, 2 * n_theta)
    picked = np.arange(part, n_theta, parts)
    grid = dc.Sky(whole.cos_theta[picked], whole.weight[picked], whole.phi)
    bracket = dc.field_bracket(pair.k_t, env)
    lens = {h: dc.lens_potential(pair.k_l, env, h) for h in ("both", "A", "H")}
    rows = _rows(pair, env, bracket, grid, top)
    rows_doubled = _rows(pair, env, bracket, grid, 2 * top)
    _, derivative = dc.field_at_ray_time(pair.k_t, -grid.cos_theta, env, bracket)

    def drift(potential, which=rows):
        return dc.second_order_sky(pair, grid, env, lens=potential, rows=which)

    def target(potential, gradient="position"):
        return dc.target_sky(pair, grid, env, lens=potential, bracket=bracket, gradient=gradient)

    return {
        "rows_index": picked,
        "d": drift(lens["both"]), "t_pos": target(lens["both"]),
        "t_full": target(lens["both"], "full"), "t_second": target(lens["both"], "second"),
        "d_a": drift(lens["A"]), "d_h": drift(lens["H"]),
        "t_a": target(lens["A"]), "t_h": target(lens["H"]),
        "scaled": drift(2.5 * lens["both"], (-0.4 * rows[0], -0.4 * rows[1])),
        "d_doubled": drift(lens["both"], rows_doubled),
        "zero": np.array(not np.any(drift(0.0 * lens["both"]))
                         and not np.any(drift(lens["both"], (0.0 * rows[0], 0.0 * rows[1])))),
        "rows_a": np.array(np.max(np.abs(rows[0]))),
        "rows_b": np.array(np.max(np.abs(rows[1] - derivative))),
        "derivative": np.array(np.max(np.abs(derivative))),
    }


SKIES = ("d", "t_pos", "t_full", "t_second", "d_a", "d_h", "t_a", "t_h", "scaled", "d_doubled")


def assemble(pair, eta_0: float, pieces: list[dict], *, ordering: float = 1.0) -> dict:
    """A pair's scores from its skies, computed whole or in parts."""
    n_theta, top = grid_for(pair, eta_0)
    grid = dc.sky(n_theta, 2 * n_theta)
    order = np.concatenate([p["rows_index"] for p in pieces])
    if not np.array_equal(np.sort(order), np.arange(n_theta)):
        raise ValueError("the parts do not cover the sky's rows once each")
    where = np.argsort(order, kind="stable")
    sky_of = {name: np.concatenate([p[name] for p in pieces])[where] for name in SKIES}
    d, t_pos = sky_of["d"], sky_of["t_pos"]
    d_a, d_h = sky_of["d_a"], sky_of["d_h"]
    ell_max = n_theta - 1

    def amplitude(f):
        return dc.harmonic_amplitude(f, grid, ell_max)

    a_d = amplitude(d)
    big = float(a_d[2:].max())
    ell_top = int(np.max(np.nonzero(a_d > RANGE_FLOOR * big)))
    window = slice(2, ell_top + 1)

    def share(f):
        return float(amplitude(f)[window].max() / big)

    return {
        "k_t": pair.k_t, "k_l": pair.k_l, "angle": pair.angle_deg, "ell_top": ell_top,
        "n_theta": n_theta, "rows_max": top, "drift_max": big,
        "q_position": share(d - t_pos), "q_full": share(d - sky_of["t_full"]),
        "q_second": share(d - sky_of["t_second"]),
        "ordering": ordering,
        "negative": share((d + t_pos) - t_pos),
        "r_a": share(d_a - sky_of["t_a"]), "r_h": share(d_h - sky_of["t_h"]),
        "r_sum": share(d_a + d_h - d),
        "halves_ratio": float(amplitude(d_a)[window].max() / amplitude(d_h)[window].max()),
        "part_a": share(d_a), "part_h": share(d_h),
        "p_zero": 1.0 if all(bool(p["zero"]) for p in pieces) else 0.0,
        "p_scale": float(np.max(np.abs(sky_of["scaled"] + d)) / np.max(np.abs(d))),
        "v_rows": share(sky_of["d_doubled"] - d),
        "rows_a": float(max(float(p["rows_a"]) for p in pieces)),
        "rows_b": float(max(float(p["rows_b"]) for p in pieces)
                        / max(float(p["derivative"]) for p in pieces)),
    }


def score(pair, *, ordering: float = 1.0, env=None) -> dict:
    """One pair's scores, its sky in one part."""
    env = environment() if env is None else env
    return assemble(pair, float(env.background.eta_0), [skies(pair, env)], ordering=ordering)


def _cache() -> Path:
    return Path(os.environ.get("D49_CACHE", Path(tempfile.gettempdir()) / "d49-cache"))


def _cached(index: int, stamp: str) -> Path:
    return _cache() / f"{bgs.cache_tag(MODEL)}pair-{index:02d}-{stamp}.json"


def run_pair(index: int) -> None:
    stamp = _digest(__file__)
    path = _cached(index, stamp)
    if path.exists():
        return
    found = score_pair(index)
    _cache().mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(".partial")
    partial.write_text(json.dumps(found), encoding="utf-8", newline="\n")
    os.replace(partial, path)


def compute() -> list[dict]:
    stamp = _digest(__file__)
    found = []
    for index in range(len(pairs())):
        run_pair(index)
        found.append(json.loads(_cached(index, stamp).read_text(encoding="utf-8")))
    return found


def _write_csv(found: list[dict], stamp: str) -> None:
    path = ROOT.joinpath(*bgs.csv_rel(CSV_REL, MODEL))
    with path.open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"# sources: {stamp}\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        for row in found:
            w.writerow([repr(float(row[c])) for c in COLUMNS])


def _from_csv() -> tuple[list[dict], str] | None:
    path = ROOT.joinpath(*bgs.csv_rel(CSV_REL, MODEL))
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
        rows = [r for r in csv.reader(fh) if r and not r[0].startswith("#")]
    return [dict(zip(rows[0], map(float, r))) for r in rows[1:]], here


def report(found: list[dict], stamp: str) -> int:
    lines: list[str] = []

    def say(text: str = "") -> None:
        print(text)
        lines.append(text)

    say(__doc__.split("USAGE")[0].rstrip())
    say()
    say(f"sources: {stamp}")
    say(f"background: {bgs.NAME[MODEL]}" + ("" if MODEL == "PLANCK" else
        " (v1.7.0: the 18 pairs in one role order, as registered)"))
    say()
    say("ord  k_T  k_L  angle  l top    (q)      second   withdrawn twice    (r) A    (r) H    "
        "A+H      (v)      rows B")
    for r in found:
        say(f"{r['ordering']:3.0f} {r['k_t']:4.0f} {r['k_l']:4.0f} {r['angle']:5.0f}  "
            f"{r['ell_top']:5.0f}  {r['q_position']:.1e}  {r['q_second']:.1e}  {r['q_full']:.1e}  "
            f"{r['negative']:.2f}     {r['r_a']:.1e}  {r['r_h']:.1e}  {r['r_sum']:.1e}  "
            f"{r['v_rows']:.1e}  {r['rows_b']:.1e}")
    first = [r for r in found if r["ordering"] == 1.0]
    second = [r for r in found if r["ordering"] == 2.0]
    gates = {
        "G-28 (q) the drift is its target, the gradient through position": all(
            r["q_position"] < TOLERANCE for r in first),
        "the negative control, counted twice, misses by the drift's size": all(
            r["negative"] > 1.0 - TOLERANCE for r in found),
        "G-29 (r) each half is its own target, and the halves sum": all(
            max(r["r_a"], r["r_h"], r["r_sum"]) < TOLERANCE for r in first),
        "G-28 and G-29, (q) and (r), on the second ordering, the roles swapped (recommended)": (
            MODEL != "PLANCK" or bool(second)) and all(
            max(r["q_position"], r["r_a"], r["r_h"], r["r_sum"]) < TOLERANCE for r in second),
        "G-27 (p) zero when a factor is zero; bilinear under scaling": all(
            r["p_zero"] == 1.0 and r["p_scale"] < 1e-12 for r in found),
        "G-33 (v) the rows' truncation doubled": all(r["v_rows"] < TOLERANCE for r in found),
        "the rows: (G.e) part zero, transverse part dF/dmu": all(
            r["rows_a"] == 0.0 and r["rows_b"] < 1e-6 for r in found),
    }
    say()
    worst_full = max(r["q_full"] for r in found)
    worst_second = max(abs(r["q_second"] - r["q_position"]) for r in found)
    say(f"recorded: the registered second form, the whole sky's gradient with -(De_perp - alpha_s), "
        f"scores as the first to {worst_second:.1e}")
    say(f"recorded: the whole-sky gradient with -De_perp, withdrawn, misses by up to {worst_full:.1e}")
    say("recorded, each threading's attribution: the Newtonian halves' skies as shares of the drift, "
        f"Phi_A's {min(r['part_a'] for r in first):.3f} to {max(r['part_a'] for r in first):.3f}, "
        f"-Phi_H's {min(r['part_h'] for r in first):.3f} to {max(r['part_h'] for r in first):.3f}")
    for name, ok in gates.items():
        say(f"{'PASS' if ok else 'FAIL'}  {name}")
    ROOT.joinpath(*bgs.txt_rel(TXT_REL, MODEL)).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return 0 if all(gates.values()) else 1


def main() -> int:
    global MODEL
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", default="PLANCK", choices=bgs.CHOICES,
                    help="the background (v1.7.0); Planck's records keep their names")
    ap.add_argument("--pair", type=int, choices=range(len(ALL_PAIRS)))
    ap.add_argument("--replot", action="store_true",
                    help="write the report from the stamped CSV alone")
    args = ap.parse_args()
    MODEL = bgs.key(args.model)
    if args.pair is not None:
        if args.pair >= len(pairs()):
            ap.error(f"{bgs.NAME[MODEL]} runs pairs 0 to {len(pairs()) - 1}")
        run_pair(args.pair)
        return 0
    if not args.replot:
        _write_csv(compute(), _digest(__file__))
    loaded = _from_csv()
    if loaded is None:
        return 1
    return report(*loaded)


if __name__ == "__main__":
    raise SystemExit(main())
