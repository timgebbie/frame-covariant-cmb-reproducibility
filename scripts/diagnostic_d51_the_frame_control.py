r"""D51: v1.6.0's Step 3, gate (s): the CDM threading's drift, relabelled at the receiver.

On Step 1's pairs in both orderings (`drift_control.PAIRS` and `PAIRS_SECOND`), the CDM
threading's drift is built from its three parts (`functions.spectra.frame_control`: the shear
from Eq. (61)'s rows, the sections' conformal factor from Eq. (42)'s rows with
$A\to-\nabla\Phi_C$, the tilt against the chart) on the same first-order input as Step 1, and
integrated along the ray. Everything is compared by the angular amplitude over the pair's range
of $\ell$, from 3 (output ranks up to two lie outside) to where the Newtonian drift falls below
$10^{-3}$ of its largest, as a share of the Newtonian drift's largest:

- **(s)** $\tau^C_{\rm drift}-R_{\rm obs}$ against $\tau^N_{\rm drift}-E_{\rm emit}$: below 1%; beside it
  the residual without $E_{\rm emit}$;
- **the control**, the relabelling switched off: must miss by $R_{\rm obs}-E_{\rm emit}$;
- **recorded**, each showing one part is needed: the tilt switched off; the Newtonian sections
  in the CDM threading ($\Phi_C=\Phi_H$); and the CDM drift on the temperature mode's CDM dipole,
  $-\mathbf v_T\cdot\mathbf e$, which v1.6.0 leaves to the remainder;
- **the pre-checks**: the solve's $v_c$ against the CDM's equation by finite differences; Eq.
  (61)'s rows against their direction-space form; Eq. (64)'s rows against theirs;
- **the quadrature**: one pair with the time grid halved, where the residual must fall.

USAGE
    python scripts/diagnostic_d51_the_frame_control.py --pair 4     one pair, cached (run package)
    python scripts/diagnostic_d51_the_frame_control.py --refined    the halved grid's pair, cached
    python scripts/diagnostic_d51_the_frame_control.py              every pair, then the record
    python scripts/diagnostic_d51_the_frame_control.py --replot     the report from the stamped CSV
    ... --model LCDM | EdS                                           another background (v1.7.0)
"""

from __future__ import annotations

import argparse
import csv
import json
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
from functions.spectra import frame_control as fc  # noqa: E402
from functions.spectra import interface as s24  # noqa: E402
from functions.spectra import two_frame  # noqa: E402
from functions.spectra.decoupling import F2_DEFAULT  # noqa: E402
from functions.spectra.transfer import shape_parameter  # noqa: E402

CSV_REL = ("diagnostics", "d51-the-frame-control.csv")
TXT_REL = ("diagnostics", "d51-the-frame-control-v1.6.0.txt")
#: Step 1's environment (D49): the grid resolves the second-order phase at |k_T + k_L| <= 60.
ENV_K_MAX = 64.0
#: As registered: (s) at 1% of the drift's largest amplitude.
TOLERANCE = 1e-2
RANGE_FLOOR = 1e-3
#: Output ranks up to two lie outside the comparison (P1-T's Step 3 page, section 2).
FIRST_RANK = 3
#: The pair the quadrature is checked on, k_T = k_L = 30 at 60 degrees, and the halved grid.
REFINED_PAIR = 16
REFINED_N_ETA = 16000
#: The rows against their direction-space forms, as Step 1's.
ROWS = 1e-6
ALL_PAIRS = dc.PAIRS + dc.PAIRS_SECOND
COLUMNS = ("index", "ordering", "k_t", "k_l", "angle", "ell_top", "n_eta", "drift_max", "s",
           "s_without_emission", "control", "relabelling", "emission", "tilt_off",
           "newtonian_sections", "dipole", "cdm_equation", "rows_ee", "rows_kk", "rows_ek",
           "relabelling_rows", "part_sections", "part_shear", "part_tilt")
#: The background, set by `--model` (`_backgrounds`); Planck's records keep v1.6.0's names.
MODEL = "PLANCK"


def pairs() -> list:
    """Both role orders on Planck; one on the other backgrounds (sec:v170-construction)."""
    return list(ALL_PAIRS) if MODEL == "PLANCK" else list(dc.PAIRS)


def environment(n_eta: int | None = None):
    model = s24.MODELS[MODEL]
    bg = model.background
    return two_frame.build_environment(
        ENV_K_MAX, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda, omega_r=bg.omega_r, nu_fraction=bg.nu_fraction,
        omega_b_h2=model.omega_b_h2, transfer_gamma=shape_parameter(bg.omega_m, model.hubble_h),
        hubble_h=model.hubble_h, f_2=F2_DEFAULT, line_of_sight_weight="printed",
        acoustic_start="radiation era", potential="solved", transition="a5", n_eta=n_eta)


def score_pair(index: int, n_eta: int | None = None) -> dict:
    pair = ALL_PAIRS[index]
    env = environment(n_eta)
    eta_0 = float(env.background.eta_0)
    n_theta = int((pair.k_t + pair.k_l) * eta_0) + 40
    grid = dc.sky(n_theta, 2 * n_theta)
    top = int(pair.k_t * eta_0) + 60
    mu = -grid.cos_theta
    bracket = dc.field_bracket(pair.k_t, env)
    x, w = np.polynomial.legendre.leggauss(top + 40)
    nodes, _ = dc.field_at_ray_time(pair.k_t, x, env, bracket)
    t = dc.multipole_amplitudes(nodes, x, w, top)
    rows = dc.drift_rows(t, mu)
    shear = fc.shear_rows(t, mu)
    field, derivative = dc.field_at_ray_time(pair.k_t, mu, env, bracket)
    lens = fc.lens_mode(pair.k_l, env)

    def cdm(**options):
        return fc.cdm_second_order_sky(pair, grid, env, lens=lens, rows=rows, shear=shear,
                                       field=field, **options)

    newtonian = dc.second_order_sky(pair, grid, env, lens=lens.phi_a - lens.phi_h, rows=rows)
    carried = cdm()
    relabel = fc.relabelling(pair, grid, env, lens=lens, rows=rows)
    emit = fc.emission(pair, grid, env, lens=lens, bracket=bracket)

    dipole_t = np.zeros_like(t)
    v_t = fc.lens_mode(pair.k_t, env).v
    dipole_t[1] = -1j * v_t                       # -v_T . e = -i v_T mu_T, beta_1 = 1
    dipole = fc.cdm_second_order_sky(
        pair, grid, env, lens=lens, rows=dc.drift_rows(dipole_t, mu),
        shear=fc.shear_rows(dipole_t, mu), field=-1j * mu[:, None] * v_t[None, :])

    ell_max = n_theta - 1

    def amplitude(f):
        return dc.harmonic_amplitude(f, grid, ell_max)

    a_n = amplitude(newtonian)
    big = float(a_n[2:].max())
    ell_top = int(np.max(np.nonzero(a_n > RANGE_FLOOR * big)))
    window = slice(FIRST_RANK, ell_top + 1)

    def share(f):
        return float(amplitude(f)[window].max() / big)

    scale = float(np.max(np.abs(derivative)))
    direct = np.array([(np.cos(np.radians(pair.angle_deg))
                        - mu[i] * dc._geometry(pair, float(ct), grid.phi)[1]) * derivative[i][-1]
                       for i, ct in enumerate(grid.cos_theta)]) * (1j * lens.v[-1])
    return {
        "index": index, "ordering": 1.0 if index < len(dc.PAIRS) else 2.0,
        "k_t": pair.k_t, "k_l": pair.k_l, "angle": pair.angle_deg, "ell_top": ell_top,
        "n_eta": int(env.eta.size), "drift_max": big,
        "s": share((carried - relabel) - (newtonian - emit)),
        "s_without_emission": share((carried - relabel) - newtonian),
        "control": share(carried - (newtonian - emit)),
        "relabelling": share(relabel), "emission": share(emit),
        "tilt_off": share((cdm(tilt=False) - relabel) - (newtonian - emit)),
        "newtonian_sections": share((cdm(sections="newtonian") - relabel) - (newtonian - emit)),
        "dipole": share(dipole),
        "cdm_equation": fc.cdm_equation(lens, env),
        "rows_ee": float(np.max(np.abs(shear["ee"])) / scale),
        "rows_kk": float(np.max(np.abs(shear["kk"])) / scale),
        "rows_ek": float(np.max(np.abs(shear["ek"] - derivative)) / scale),
        "relabelling_rows": float(np.max(np.abs(relabel - direct)) / np.max(np.abs(relabel))),
        "part_sections": share(cdm(parts=("sections",))), "part_shear": share(cdm(parts=("shear",))),
        "part_tilt": share(cdm(parts=("tilt",))),
    }


def _cache() -> Path:
    return Path(os.environ.get("D51_CACHE", Path(tempfile.gettempdir()) / "d51-cache"))


def _cached(name: str, stamp: str) -> Path:
    return _cache() / f"{bgs.cache_tag(MODEL)}{name}-{stamp}.json"


def run(name: str, index: int, n_eta: int | None = None) -> dict:
    stamp = _digest(__file__)
    path = _cached(name, stamp)
    if not path.exists():
        found = score_pair(index, n_eta)
        _cache().mkdir(parents=True, exist_ok=True)
        partial = path.with_suffix(".partial")
        partial.write_text(json.dumps(found), encoding="utf-8", newline="\n")
        os.replace(partial, path)
    return json.loads(path.read_text(encoding="utf-8"))


def compute() -> list[dict]:
    found = [run(f"pair-{i:02d}", i) for i in range(len(pairs()))]
    refined = dict(run("refined", REFINED_PAIR, REFINED_N_ETA))
    refined["index"] = -1.0
    return found + [refined]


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
    pairs = [r for r in found if r["index"] >= 0]
    refined = [r for r in found if r["index"] < 0]
    say("ord  k_T  k_L  angle  l top    (s)      no E     control  R_obs    E_emit   no tilt  "
        "N sect.  dipole   CDM eq.")
    for r in pairs:
        say(f"{r['ordering']:3.0f} {r['k_t']:4.0f} {r['k_l']:4.0f} {r['angle']:5.0f}  "
            f"{r['ell_top']:5.0f}  {r['s']:.1e}  {r['s_without_emission']:.1e}  "
            f"{r['control']:.3f}    {r['relabelling']:.3f}    {r['emission']:.1e}  "
            f"{r['tilt_off']:.3f}    {r['newtonian_sections']:.3f}    {r['dipole']:.2f}     "
            f"{r['cdm_equation']:.1e}")
    say()
    by = {i: [r for r in pairs if r["ordering"] == float(i)] for i in (1, 2)}
    base = [r for r in pairs if r["index"] == REFINED_PAIR]
    gates = {
        "G-30 (s) the CDM drift, relabelled at the receiver, is the Newtonian one less E_emit": all(
            r["s"] < TOLERANCE for r in by[1]),
        "G-30 (s) on the second ordering, the roles swapped": (MODEL != "PLANCK" or bool(by[2])) and all(
            r["s"] < TOLERANCE for r in by[2]),
        "the control: unrelabelled, it misses by the relabelling": all(
            r["control"] > 10.0 * TOLERANCE for r in pairs),
        "the rows: Eq. (61)'s and Eq. (64)'s against direction space": all(
            max(r["rows_ee"], r["rows_kk"], r["rows_ek"], r["relabelling_rows"]) < ROWS
            for r in pairs),
        "the quadrature: the residual falls with the time grid halved": bool(refined and base)
        and refined[0]["s"] < base[0]["s"],
    }
    say(f"recorded: without E_emit (s) misses by up to "
        f"{max(r['s_without_emission'] for r in pairs):.1e}; E_emit is up to "
        f"{max(r['emission'] for r in pairs):.1e} of the drift")
    say(f"recorded: the tilt switched off misses by {min(r['tilt_off'] for r in pairs):.2f} to "
        f"{max(r['tilt_off'] for r in pairs):.2f}; the Newtonian sections by "
        f"{min(r['newtonian_sections'] for r in pairs):.2f} to "
        f"{max(r['newtonian_sections'] for r in pairs):.2f}")
    say("recorded, each threading's attribution: the CDM drift's parts as shares of the Newtonian "
        f"drift, the sections' conformal factor {min(r['part_sections'] for r in pairs):.3f} to "
        f"{max(r['part_sections'] for r in pairs):.3f}, the shear's aberration "
        f"{min(r['part_shear'] for r in pairs):.3f} to {max(r['part_shear'] for r in pairs):.3f}, "
        f"the tilt {min(r['part_tilt'] for r in pairs):.3f} to {max(r['part_tilt'] for r in pairs):.3f}")
    say(f"recorded: the CDM drift on the temperature mode's CDM dipole, up to "
        f"{max(r['dipole'] for r in pairs):.2f} of the drift (the remainder's)")
    say(f"pre-check: the solve's v_c against the CDM's equation, up to "
        f"{max(r['cdm_equation'] for r in pairs):.1e} of |k Phi_A|: second-order central "
        "differences on the ray's interior, eta > 2 eta_* and the last point left out")
    short = [r for r in pairs if r["control"] <= 10.0 * TOLERANCE]
    say("the control, each pair's unrelabelled miss beside its R_obs: in the table's "
        "'control' and 'R_obs' columns")
    for r in short:
        say(f"FLAGGED: ordering {r['ordering']:.0f}, k_T = {r['k_t']:.0f}, k_L = {r['k_l']:.0f}, "
            f"{r['angle']:.0f} degrees: unrelabelled miss {r['control']:.3f}, below ten times "
            f"the tolerance; R_obs {r['relabelling']:.3f}")
    if refined and base:
        say(f"quadrature: (s) on pair {REFINED_PAIR}, {base[0]['s']:.1e} on {base[0]['n_eta']:.0f} "
            f"times, {refined[0]['s']:.1e} on {refined[0]['n_eta']:.0f}")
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
    ap.add_argument("--refined", action="store_true")
    ap.add_argument("--replot", action="store_true",
                    help="write the report from the stamped CSV alone")
    args = ap.parse_args()
    MODEL = bgs.key(args.model)
    if args.pair is not None:
        if args.pair >= len(pairs()):
            ap.error(f"{bgs.NAME[MODEL]} runs pairs 0 to {len(pairs()) - 1}")
        run(f"pair-{args.pair:02d}", args.pair)
        return 0
    if args.refined:
        run("refined", REFINED_PAIR, REFINED_N_ETA)
        return 0
    if not args.replot:
        _write_csv(compute(), _digest(__file__))
    loaded = _from_csv()
    if loaded is None:
        return 1
    return report(*loaded)


if __name__ == "__main__":
    raise SystemExit(main())
