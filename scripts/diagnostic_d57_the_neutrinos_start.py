#!/usr/bin/env python3
r"""D57: the neutrinos' start and the constraints they enter, G-39 to G-42 (sec:v180-test).

On the released route (the solved potential through A-5) of Planck and $\Lambda$CDM, with the
neutrinos free-streaming at $N_{\rm eff}=3.044$:

- **G-39**, the start. The lowest mode started at $\eta_i$, $\eta_i/2$ and $\eta_i/4$ agrees at
  $\eta_*$ to $10^{-5}$, field by field ($\Phi_A$, $\Phi_H$, $\delta_c$, $v_c$, $\delta_b$, $v_b$,
  $\delta T$, $\tau_1$), each against its own value from $\eta_i$.
- **G-40a**, every mode's start: $(\Phi_A+\Phi_H)/\Phi_A=-\tfrac25f_\nu$ to $10^{-2}$ of
  $\tfrac25f_\nu$. **G-40b**, the lowest mode at $a=3a_i$, to the same. **G-40c**, every mode's
  start: $\mathcal R=-\tfrac53$ to $10^{-6}$. The start is read from the solve's own fields
  (`transition.start_readings`), not constructed again.
- **G-41**, the lowest mode: $\mathcal R$ at $a=30a_{\rm eq}$ equals $\mathcal R$ at the start to
  $10^{-3}$ of itself; the reading is recorded, with $\Phi_A$ across equality beside
  $\tfrac9{10}(1+\tfrac4{15}f_\nu)$.
- **G-42**, the energy constraint with the neutrinos' monopole and dipole in it, at $\eta_*$ on
  every mode, "to the level it holds at v1.7.0", as registered: no tolerance of its own. The
  constraint is $E=k^2\Phi_H-\sum_iW_i\Delta_i$ over the sum of its terms' magnitudes
  (`transition._Mode.energy_residual`), the neutrinos' terms in both. With the neutrinos its
  largest over the production's modes is D52's certificate, so the production's own solve. The
  level at v1.7.0 is the same quantity over the same grid of modes on v1.7.0's photons-only
  backgrounds, computed here (`--chunk`). G-38 shows these solves are v1.7.0's code bit for bit.
  On Planck it is checked against D60's photons-only certificate, the same quantity from
  another record. G-42 passes where the neutrinos' largest is at or below v1.7.0's. Beside it,
  on a sample of modes, both, mode by mode.

Recorded beside them: $(\Phi_A+\Phi_H)/\Phi_A$ at the start, $a_{\rm eq}$, $\eta_*$ and
$30a_{\rm eq}$ on three modes, with the neutrinos and with the photons alone.

USAGE
    python scripts/diagnostic_d57_the_neutrinos_start.py --chunk 0 --chunks 6   (run package)
    python scripts/diagnostic_d57_the_neutrinos_start.py            compute, write, report
    python scripts/diagnostic_d57_the_neutrinos_start.py --replot   the report from the CSV
"""

from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import math
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _fingerprint import source_fingerprint as _digest  # noqa: E402
from diagnostic_d52_the_lensed_spectrum import K_MAXES  # noqa: E402

from functions.spectra import interface as s24  # noqa: E402
from functions.spectra import two_frame  # noqa: E402
from functions.spectra.transition import comoving_curvature  # noqa: E402

CSV_REL = ("diagnostics", "d57-the-neutrinos-start.csv")
TXT_REL = ("diagnostics", "d57-the-neutrinos-start-v1.8.0.txt")
#: The backgrounds with the neutrinos, and their photons-only controls.
MODELS = {"PLANCK": "PLANCK_PHOTONS", "LCDM": "LCDM_PHOTONS"}
#: D52's records, whose transfer certificates carry G-42 on every mode.
D52_RECORDS = {"PLANCK": "d52-the-lensed-spectrum.csv", "LCDM": "d52-the-lensed-spectrum-lcdm.csv"}
EARLIER = (2.0, 4.0)
FIELDS = ("phi_a", "phi_h", "delta_c", "v_c", "delta_b", "v_b", "delta_t", "tau_1")
#: The recorded stress ratio's modes beside the lowest, and G-42's sample (nearest grid modes).
STRESS_K = (30.0, 300.0)
ENERGY_K = (30.0, 100.0, 300.0, 600.0, 1000.0, 1500.0)
TOLERANCE = {"G-39": 1e-5, "G-40a": 1e-2, "G-40b": 1e-2, "G-40c": 1e-6, "G-41": 1e-3}
CHUNKS = 6
COLUMNS = ("model", "quantity", "k", "value")


def _nearest(grid: np.ndarray, ks) -> list[float]:
    return [float(grid[int(np.argmin(np.abs(grid - k)))]) for k in ks]


def _epochs(env) -> dict[str, float]:
    """The readings' conformal times: 3a_i, a_eq, eta_* and 30 a_eq."""
    b = env.background
    a_i, a_eq = float(b.a_of_eta(env.eta_i)), b.omega_r / b.omega_m
    return {"3a_i": float(b.eta_of_a(3.0 * a_i)), "a_eq": float(b.eta_of_a(a_eq)),
            "eta_*": float(env.eta_star), "30a_eq": float(b.eta_of_a(30.0 * a_eq))}


def _stress(m, i: int) -> float:
    return float((m.phi_a[i] + m.phi_h[i]) / m.phi_a[i])


def record(model: str) -> list[tuple]:
    rows: list[tuple] = []
    env = s24.environment(model, s24.RELEASED, K_MAXES[model])
    b = env.background
    target = -0.4 * b.nu_fraction
    grid = s24.mode_grid(env, K_MAXES[model])
    rows.append((model, "f_nu", 0.0, b.nu_fraction))

    # G-40a and G-40c on every mode's start.
    starts = [two_frame.start_readings(float(k), env) for k in grid]
    stress = np.array([abs(s.stress - target) / abs(target) for s in starts])
    curv = np.array([abs(s.curvature + 5.0 / 3.0) / (5.0 / 3.0) for s in starts])
    rows += [(model, "modes", 0.0, float(grid.size)),
             (model, "G-40a worst", float(grid[int(np.argmax(stress))]), float(stress.max())),
             (model, "G-40c worst", float(grid[int(np.argmax(curv))]), float(curv.max()))]

    # G-39, G-40b and G-41 on the lowest mode.
    k0 = float(grid[0])
    epochs = _epochs(env)
    eta = np.array(sorted(epochs.values()))
    at = {name: int(np.searchsorted(eta, value)) for name, value in epochs.items()}
    first = two_frame.solved_mode(k0, env, eta)
    later = [two_frame.solved_mode(k0, env, eta, eta_i=env.eta_i / d) for d in EARLIER]
    i_star = at["eta_*"]
    for name in FIELDS:
        ref = float(getattr(first, name)[i_star])
        spread = max(abs(float(getattr(m, name)[i_star]) - ref) for m in later) / abs(ref)
        rows.append((model, f"G-39 {name}", k0, spread))
    rows.append((model, "G-40b", k0, abs(_stress(first, at["3a_i"]) - target) / abs(target)))
    start = starts[0]
    i30 = at["30a_eq"]
    a30 = float(b.a_of_eta(eta[i30]))
    r30 = float(comoving_curvature(b, a30, first.phi_a[i30], first.phi_h[i30],
                                   first.phi_h_prime[i30]))
    rows += [(model, "G-41", k0, abs(r30 - start.curvature) / abs(start.curvature)),
             (model, "R at the start", k0, start.curvature), (model, "R at 30a_eq", k0, r30),
             (model, "Phi_A across equality", k0, float(first.phi_a[i30]) / start.phi_a),
             (model, "Phi_A across equality, expected", k0,
              0.9 * (1.0 + 4.0 / 15.0 * b.nu_fraction))]

    # Recorded: the stress ratio, with the neutrinos and with the photons alone.
    control = s24.environment(MODELS[model], s24.RELEASED, K_MAXES[model])
    for k in [k0] + _nearest(grid, STRESS_K):
        for label, e in (("neutrinos", env), ("photons", control)):
            m = first if (k == k0 and e is env) else two_frame.solved_mode(k, e, eta)
            if e is env:
                rows.append((model, f"stress {label} start", k,
                             start.stress if k == k0 else two_frame.start_readings(k, e).stress))
            for name in ("a_eq", "eta_*", "30a_eq"):
                rows.append((model, f"stress {label} {name}", k, _stress(m, at[name])))

    # G-42's sample: the energy constraint at eta_*, with the neutrinos and with the photons alone.
    for k in [k0] + _nearest(grid, ENERGY_K):
        for label, e in (("neutrinos", env), ("photons", control)):
            m = two_frame.mode_history(k, e).solved
            rows.append((model, f"energy {label}", k, abs(float(m.energy_residual_star))))
    return rows


def _baseline_key() -> str:
    """What the baseline's solves depend on: `functions/` alone, not this report."""
    digest = hashlib.sha256()
    for path in sorted((ROOT / "functions").rglob("*.py")):
        digest.update(path.relative_to(ROOT).as_posix().encode("utf-8"))
        digest.update(path.read_bytes())
    return digest.hexdigest()[:16]


def _baseline_path(model: str, chunk: int, chunks: int) -> Path:
    base = Path(os.environ.get("D57_CACHE", Path(tempfile.gettempdir()) / "fccmb-d57"))
    base.mkdir(parents=True, exist_ok=True)
    return base / f"d57-{_baseline_key()}-{model}-{chunk}-of-{chunks}.npz"


def run_chunk(chunk: int, chunks: int) -> None:
    """G-42's level at v1.7.0: |E(eta_*)| on every chunks-th mode of each photons-only grid."""
    for model, control in MODELS.items():
        path = _baseline_path(model, chunk, chunks)
        if path.exists():
            continue
        env = s24.environment(control, s24.RELEASED, K_MAXES[model])
        ks = s24.mode_grid(env, K_MAXES[model])[chunk::chunks]
        values = np.array([abs(float(two_frame.mode_history(float(k), env).solved.energy_residual_star))
                           for k in ks])
        tmp = path.with_name(path.name + ".partial.npz")
        np.savez(tmp, k=ks, energy=values)
        os.replace(tmp, path)


def baseline(chunks: int) -> list[tuple]:
    rows = []
    for model in MODELS:
        ks, values = [], []
        for chunk in range(chunks):
            run_chunk(chunk, chunks)
            with np.load(_baseline_path(model, chunk, chunks)) as z:
                ks.append(z["k"])
                values.append(z["energy"])
        k, v = np.concatenate(ks), np.concatenate(values)
        rows += [(model, "G-42 photons-only modes", 0.0, float(k.size)),
                 (model, "G-42 photons-only worst", float(k[int(np.argmax(v))]), float(v.max()))]
    return rows


def compute(chunks: int = CHUNKS) -> list[tuple]:
    return [row for model in MODELS for row in record(model)] + baseline(chunks)


def _write_csv(rows: list[tuple], stamp: str) -> None:
    with ROOT.joinpath(*CSV_REL).open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"# sources: {stamp}\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        for model, quantity, k, value in rows:
            w.writerow([model, quantity, repr(float(k)), repr(float(value))])


def _from_csv() -> tuple[list[tuple], str] | None:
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
    return [(m, q, float(k), float(v)) for m, q, k, v in table[1:]], here


def certified_energy(record: str, setting: str | None = None) -> tuple[float, int] | None:
    """A record's certified largest energy constraint and its count of modes, if it has one.

    D52's record carries the released transfer's certificate in its summary line; D60's carries
    one per setting.
    """
    path = ROOT / "diagnostics" / record
    if not path.exists():
        return None
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if setting is None and line.startswith("# summary: "):
                cert = ast.literal_eval(line.removeprefix("# summary: ").strip()).get("certificate", {})
                break
            if setting is not None and line.startswith("# certificates: "):
                cert = ast.literal_eval(line.removeprefix("# certificates: ").strip()).get(setting, {})
                break
        else:
            return None
    value = cert.get("energy_constraint")
    return None if value is None else (float(value), int(cert["n_k"]))


def report(rows: list[tuple], stamp: str) -> int:
    lines: list[str] = []

    def say(text: str = "") -> None:
        print(text)
        lines.append(text)

    say(__doc__.split("USAGE")[0].rstrip())
    say()
    say(f"sources: {stamp}")
    verdicts: dict[str, bool] = {}
    for model in MODELS:
        get = {q: (k, v) for m, q, k, v in rows if m == model}
        say()
        say(f"{model}: f_nu = {get['f_nu'][1]:.6f}, {int(get['modes'][1])} modes, "
            f"the lowest at k = {get['G-41'][0]:.3f}")
        spreads = {name: get[f"G-39 {name}"][1] for name in FIELDS}
        worst = max(spreads, key=spreads.get)
        checks = {
            "G-39": (spreads[worst], f"the lowest mode from eta_i/2 and eta_i/4, at eta_*, worst "
                                     f"field {worst}"),
            "G-40a": (get["G-40a worst"][1], f"every mode's start, worst at k = "
                                             f"{get['G-40a worst'][0]:.3f}, of 2/5 f_nu"),
            "G-40b": (get["G-40b"][1], "the lowest mode at a = 3a_i, of 2/5 f_nu"),
            "G-40c": (get["G-40c worst"][1], f"every mode's start, R = -5/3, worst at k = "
                                             f"{get['G-40c worst'][0]:.3f}"),
            "G-41": (get["G-41"][1], f"the lowest mode, R at 30 a_eq "
                                     f"({get['R at 30a_eq'][1]:.8f}) against the start "
                                     f"({get['R at the start'][1]:.8f})"),
        }
        for gate, (value, text) in checks.items():
            ok = math.isfinite(value) and value < TOLERANCE[gate]
            verdicts[f"{gate} {model}"] = ok
            say(f"{'PASS' if ok else 'FAIL'}  {gate} {text}: {value:.1e} against {TOLERANCE[gate]:.0e}")
        every = certified_energy(D52_RECORDS[model])
        level = get["G-42 photons-only worst"]
        ok = every is not None and every[0] <= level[1]
        verdicts[f"G-42 {model}"] = ok
        say(f"{'PASS' if ok else 'FAIL'}  G-42 the energy constraint at eta_* on every production "
            "mode, with the neutrinos (D52's certificate) against v1.7.0's level (the photons "
            "alone, the same grid): "
            + ("not read: D52's record carries no certificate from this code" if every is None
               else f"{every[0]:.2e} on {every[1]} modes against {level[1]:.2e} on "
                    f"{int(get['G-42 photons-only modes'][1])} (worst at k = {level[0]:.3f})"))
        if model == "PLANCK":
            check = certified_energy("d60-the-neutrinos-on-planck.csv", "photons")
            say("  the level against D60's photons-only certificate, the same quantity: "
                + ("not read" if check is None else
                   f"{check[0]:.2e} on {check[1]} modes, "
                   f"{'equal' if check[0] == level[1] else 'NOT EQUAL'}"))
        say("  beside it, the sample, |E(eta_*)| with the neutrinos and with the photons alone:")
        for m, q, k, v in rows:
            if m == model and q == "energy neutrinos":
                photons = next(v2 for m2, q2, k2, v2 in rows
                               if m2 == model and q2 == "energy photons" and k2 == k)
                say(f"    k = {k:9.3f}   {v:.1e}   {photons:.1e}")
        say(f"  recorded: Phi_A across equality {get['Phi_A across equality'][1]:.6f}, against "
            f"9/10 (1 + 4/15 f_nu) = {get['Phi_A across equality, expected'][1]:.6f} in the "
            "matter era's limit")
        say("  recorded: (Phi_A + Phi_H)/Phi_A, with the neutrinos | with the photons alone:")
        say("  (the photons alone start without stress: their quadrupole is zero in tight coupling)")
        say("        k        start      a_eq       eta_*      30 a_eq")
        for k in sorted({k for m, q, k, v in rows if m == model and q.startswith("stress neutrinos")}):
            for label in ("neutrinos", "photons"):
                vals = [next((f"{v:+.2e}" for m, q, kk, v in rows if m == model and kk == k
                              and q == f"stress {label} {e}"), "    --   ")
                        for e in ("start", "a_eq", "eta_*", "30a_eq")]
                say(f"  {k:9.3f}  " + "  ".join(vals) + f"   {label}")
    say()
    sound = all(verdicts.values())
    say(f"{'PASS' if sound else 'FAIL'}  G-39 to G-42 on Planck and LCDM"
        + ("" if sound else f"; not {', '.join(k for k, ok in verdicts.items() if not ok)}"))
    ROOT.joinpath(*TXT_REL).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return 0 if sound else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--chunk", type=int, help="one chunk of G-42's level at v1.7.0")
    ap.add_argument("--chunks", type=int, default=CHUNKS)
    ap.add_argument("--replot", action="store_true",
                    help="write the report from the stamped CSV alone")
    args = ap.parse_args()
    if args.chunk is not None:
        run_chunk(args.chunk, args.chunks)
        return 0
    if not args.replot:
        _write_csv(compute(args.chunks), _digest(__file__))
    loaded = _from_csv()
    if loaded is None:
        return 1
    return report(*loaded)


if __name__ == "__main__":
    raise SystemExit(main())
