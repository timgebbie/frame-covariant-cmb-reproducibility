#!/usr/bin/env python3
r"""D59: G-44, both species' exits on the released route with the neutrinos (sec:v180-test).

On Planck with the neutrinos free-streaming, the released route (the solved potential through
A-5), on D48's sample (both modes of every A-5 place D48 lists, F9's modes nearest k = 850, ...,
920, and every mode below k = 30), the three-slot transfer at D48's multipoles, both frames:

- **G-44, as registered**: the neutrinos' exit against the neutrinos kept to $\eta_0$, the photons
  leaving by their rule (`nu_exit_fraction=0`): below $10^{-4}$ of the transfer's largest value.
- **Recorded, not gated** (P1-T's ruling of 30 December): both species' exits against both kept
  to $\eta_0$ (`exit_fraction=0`, the neutrinos following), the released route's check of the
  photons' exit, which D48 reads on the photons-only backgrounds. Where it passes $10^{-4}$, at
  the band edge of T-222, it is N-229's, a limit of this release repaired at v1.9.0.

D48 reads the photons' exit on v1.7.0's photons-only backgrounds; this record reads it where
the neutrinos are carried.

USAGE
    python scripts/diagnostic_d59_the_neutrinos_exit.py --chunk 0 --chunks 6   (run package)
    python scripts/diagnostic_d59_the_neutrinos_exit.py                        the record
    python scripts/diagnostic_d59_the_neutrinos_exit.py --replot               its report
"""

from __future__ import annotations

import argparse
import csv
import math
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import diagnostic_d48_the_photons_exit as d48  # noqa: E402
from _fingerprint import source_fingerprint as _digest  # noqa: E402

from functions.spectra import interface as s24  # noqa: E402
from functions.spectra import two_frame  # noqa: E402
from functions.spectra.line_of_sight import kernel_set, three_slots  # noqa: E402

CSV_REL = ("diagnostics", "d59-the-neutrinos-exit.csv")
TXT_REL = ("diagnostics", "d59-the-neutrinos-exit-v1.8.0.txt")
MODEL = "PLANCK"
K_MAX = d48.K_MAX
CHUNKS = 6
TOLERANCE = 1e-4
COLUMNS = ("k", "exit_photons", "exit_neutrinos", "both_newtonian", "both_cdm",
           "neutrinos_newtonian", "neutrinos_cdm")


def environment():
    return s24.environment(MODEL, s24.RELEASED, K_MAX)


def _transfers(k: float, env, history) -> list[np.ndarray]:
    kern = kernel_set(d48.ELLS, k, eta=env.eta, eta_0=float(env.background.eta_0))
    found = []
    for cs in two_frame.coefficient_sets(k, env, source="paper 1", history=history):
        sources, damping = two_frame.line_of_sight_inputs(k, cs, env)
        found.append(three_slots(kern, sources).transfer(damping))
    return found


def _gap(got, ref) -> list[float]:
    return [float(np.max(np.abs(g - r)) / np.max(np.abs(r))) for g, r in zip(got, ref)]


def one_mode(k: float) -> list[float]:
    env = environment()
    released = two_frame.mode_history(k, env)
    got = _transfers(k, env, released)
    both_kept = _transfers(k, env, two_frame.mode_history(k, env, exit_fraction=0.0))
    nu_kept = _transfers(k, env, two_frame.mode_history(k, env, nu_exit_fraction=0.0))
    return [k, float(released.solved.eta_exit), float(released.solved.eta_exit_nu),
            *_gap(got, both_kept), *_gap(got, nu_kept)]


def sample() -> np.ndarray:
    """D48's sample on its A-5 path: its places, its modes near 850-920 and below 30."""
    return d48.sample_modes("a5")


def _cache(chunk: int, chunks: int) -> Path:
    base = Path(os.environ.get("D59_CACHE", Path(tempfile.gettempdir()) / "fccmb-d59"))
    base.mkdir(parents=True, exist_ok=True)
    return base / f"d59-{d48._physics()}-{chunk}-of-{chunks}.npz"


def run_chunk(chunk: int, chunks: int) -> None:
    path = _cache(chunk, chunks)
    if path.exists():
        return
    ks = sample()[chunk::chunks]
    rows = np.array([one_mode(float(k)) for k in ks]).reshape(len(ks), len(COLUMNS))
    tmp = path.with_name(path.name + ".partial.npz")
    np.savez(tmp, rows=rows)
    os.replace(tmp, path)


def compute(chunks: int) -> np.ndarray:
    parts = []
    for chunk in range(chunks):
        run_chunk(chunk, chunks)
        with np.load(_cache(chunk, chunks)) as z:
            parts.append(z["rows"])
    rows = np.concatenate(parts)
    return rows[np.argsort(rows[:, 0])]


def _write_csv(rows: np.ndarray, stamp: str) -> None:
    with ROOT.joinpath(*CSV_REL).open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"# sources: {stamp}\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        for r in rows:
            w.writerow([repr(float(v)) for v in r])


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
    return [dict(zip(table[0], map(float, r))) for r in table[1:]], here


def report(rows, stamp: str) -> int:
    lines: list[str] = []

    def say(text: str = "") -> None:
        print(text)
        lines.append(text)

    say(__doc__.split("USAGE")[0].rstrip())
    say()
    say(f"sources: {stamp}")
    eta_0 = float(environment().background.eta_0)
    say(f"Planck with the neutrinos, {len(rows)} modes of D48's sample; eta_0 = {eta_0:.5f}")
    say()
    say("        k   photons left  neutrinos left   both: Newtonian  CDM      neutrinos': Newtonian  CDM")
    for r in rows:
        left = [("kept" if not math.isfinite(r[c]) or r[c] >= eta_0 else f"{r[c]:9.5f}")
                for c in ("exit_photons", "exit_neutrinos")]
        say(f"  {r['k']:9.3f}  {left[0]:>11}  {left[1]:>13}      {r['both_newtonian']:.1e}  "
            f"{r['both_cdm']:.1e}            {r['neutrinos_newtonian']:.1e}  {r['neutrinos_cdm']:.1e}")
    both = max(max(r["both_newtonian"], r["both_cdm"]) for r in rows)
    alone = max(max(r["neutrinos_newtonian"], r["neutrinos_cdm"]) for r in rows)
    over = [r["k"] for r in rows if max(r["both_newtonian"], r["both_cdm"]) >= TOLERANCE]
    ok = math.isfinite(alone) and alone < TOLERANCE
    say()
    say(f"RECORDED  both species' exits against both kept to eta_0, on {len(rows)} modes, both "
        f"frames: up to {both:.1e}"
        + (f"; above {TOLERANCE:.0e} at k = {', '.join(f'{k:.3f}' for k in over)} (N-229)"
           if over else ""))
    say(f"{'PASS' if ok else 'FAIL'}  G-44 the neutrinos' exit against them kept to eta_0, on "
        f"{len(rows)} modes, both frames: {alone:.1e} against {TOLERANCE:.0e}")
    ROOT.joinpath(*TXT_REL).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--chunk", type=int)
    ap.add_argument("--chunks", type=int, default=CHUNKS)
    ap.add_argument("--replot", action="store_true")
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
