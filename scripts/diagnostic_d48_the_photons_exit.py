#!/usr/bin/env python3
r"""D48 --- the photons' exit, decided over a period: v1.5.1's registered score.

`sec:release-v151`, T-217 and T-219. Since v1.5.1 the photons leave the solved
potential's constraints where their share's mean over the coming period
$2\pi/k$ falls below `PHOTON_EXIT_FRACTION` (`functions/spectra/photon_exit.py`).
D48 scores that exit on F9's grid on two paths: the predecessor's, step 2's
configuration that gate (k) holds, and A-5's, F9's own.

1. THE PLACES, score (i-b). The exit epoch at every mode of F9's grid, and every
   neighbouring pair between which it moves to another crossing of the mean: a
   step in eta that stands off the median of the ten steps about it by more
   than 5e-3 and by ten times their spread. The count on each path is
   registered in `config/photon-exit.toml`; a count that differs fails D48.
   From v1.7.0 (T-222) the modes whose exit window runs past eta_0 keep their
   photons to eta_0 and have no crossing: the pair at the edge of that band is
   T-222's edge, listed apart and not counted, since neither of its modes'
   exits is on a crossing the other has left.
2. THE TRANSFER EITHER SIDE, score (ii). At both modes of every place, and at
   F9's modes nearest k = 850, 860, ..., 920, and at every mode of F9's grid below
   k = 30 (the low-k sample, added at v1.6.0's regeneration), the three-slot transfer against
   the same mode with the photons kept in the constraints to eta_0
   (`exit_fraction=0`), both frames, relative to the mode's largest: below
   `EXIT_TOLERANCE`.
3. THE EXIT IS THE MODE'S, score (i-a). At both modes of every place and at
   every 100th mode of F9's grid, the exit epoch again under three changes to
   the integration that are not changes to the physics: `rtol` and `atol`
   tightened a decade; the exit's integrator started from a step of 1e-6 and
   held to steps of 1e-3 in ln a; 128 samples a period for the mean in place of
   64. The legs reach the released code from outside, through the solve's own
   options and the helper's module attributes, so what is scored is the code
   that ships. Each leg moves the exit by less than `LEGS`; a place whose
   crossing moves under the quadrature leg is (i-b)'s, and is reported so.
4. THE CLOSURE, recorded and not gated. The exit on F9's modes in bands about
   the places measured on 9 December, with the hierarchy closed at ell_max = 48
   and 64 as well as 32. Ma and Bertschinger's truncation is exact for photons
   streaming freely from eta = 0, j_l(k eta), and not for those released about
   decoupling, j_l(k(eta - eta')): once their front, l ~ k(eta - eta'), reaches
   ell_max, part of it returns down the ladder and reaches l again after
   2(ell_max - l)/k. If the places move with the closure, the modulation they
   come from is that return. It is read on the exit epoch, never on the
   transfer: the transfer feels the photons' low multipoles only through their
   1e-4 share, so a factor of two in the share is compatible with what doubling
   ell_max moves the transfer by, gate (l), read from D47's record below.

USAGE
    The parts fill caches outside the tree (`D48_CACHE`, or the system temp
    folder), resume where they stopped, and write nothing in the tree:

    python scripts/diagnostic_d48_the_photons_exit.py --part grid --path held --chunk 0
    python scripts/diagnostic_d48_the_photons_exit.py --part closure --path a5 --ell-max 48
    python scripts/diagnostic_d48_the_photons_exit.py --part transfer --path held
    python scripts/diagnostic_d48_the_photons_exit.py --part legs --path held

    Then, from the caches, the CSV and the report; or the report from the CSV:

    python scripts/diagnostic_d48_the_photons_exit.py
    python scripts/diagnostic_d48_the_photons_exit.py --replot

    `D48_K_STRIDE=n` runs on every n-th mode of F9's grid: a smoke run, whose
    caches are its own and whose counts are never the registered ones.
"""

from __future__ import annotations

import argparse
import contextlib
import csv
import functools
import hashlib
import math
import os
import sys
import tempfile
import tomllib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _fingerprint import source_fingerprint as _digest  # noqa: E402

from functions.background.flrw import PLANCK_H, PLANCK_MODEL_PHOTONS, PLANCK_OMEGA_B_H2  # noqa: E402
from functions.spectra import photon_exit, two_frame  # noqa: E402
from functions.spectra.decoupling import F2_ANISOTROPIC, F2_POLARISED  # noqa: E402
from functions.spectra.line_of_sight import kernel_set, three_slots  # noqa: E402
from functions.spectra.pipeline import required_k_points  # noqa: E402
from functions.spectra.transfer import shape_parameter  # noqa: E402

CSV_REL = ("diagnostics", "d48-the-photons-exit.csv")
TXT_REL = ("diagnostics", "d48-the-photons-exit-v1.5.1.txt")
REGISTER = ROOT / "config" / "photon-exit.toml"
K_MAX = 1500.0
PATHS = ("held", "a5")
#: The grid part's processes per path, so that a machine can run them at once.
CHUNKS = {"held": 2, "a5": 5}
#: Gate (k)'s multipoles, where the transfer is compared.
ELLS = np.array([2, 10, 60, 220, 540, 810, 1100])
#: Score (ii)'s registered sample.
SAMPLE_K = (850.0, 860.0, 870.0, 880.0, 890.0, 900.0, 910.0, 920.0)
#: Score (ii)'s low-k sample: every mode of F9's grid below this (supplement v1.5.6).
LOW_K = 30.0
#: D47's record, which states gate (l).
D47_SCRIPT = ROOT / "scripts" / "diagnostic_d47_the_transition.py"
D47_CSV = ROOT / "diagnostics" / "d47-the-transition.csv"

#: Score (i-a): every this-many-th mode of F9's grid, beside the places.
LEGS_EVERY = 100
#: Score (i-a): the largest move of the exit epoch, in eta, each leg may cause.
#: 64 against 128 samples moved it by 5.3e-6 at most on 9 December.
LEGS = {"tolerances": 1e-6, "steps": 1e-6, "quadrature": 2e-5}
#: The place rule: a step off the median of WINDOW steps either side.
WINDOW, MOVE, SPREAD = 5, 5e-3, 10.0
#: Part 4: the bands, about the places measured on 9 December, and the closures.
BANDS = {"held": ((470.0, 545.0), (860.0, 920.0)), "a5": ((265.0, 335.0),)}
CLOSURES = (48, 64)
STRIDE = int(os.environ.get("D48_K_STRIDE", "1"))


# ---- the mode ---------------------------------------------------------------

@functools.lru_cache(maxsize=None)
def environment(path: str):
    bg = PLANCK_MODEL_PHOTONS
    return two_frame.build_environment(
        K_MAX, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda, omega_r=bg.omega_r,
        omega_b_h2=PLANCK_OMEGA_B_H2, transfer_gamma=shape_parameter(bg.omega_m, PLANCK_H),
        hubble_h=PLANCK_H, f_2=F2_POLARISED if path == "held" else F2_ANISOTROPIC,
        line_of_sight_weight="printed", acoustic_start="radiation era",
        potential="solved", transition=path)


def f9_grid() -> np.ndarray:
    """F9's modes (`figure_f9_acoustic_spectrum.compute`), every `STRIDE`-th."""
    env = environment("a5")
    grid = np.linspace(0.05, K_MAX, required_k_points(K_MAX, float(env.background.eta_0
                                                                 - env.eta_star)))
    return grid[::STRIDE]


def exit_epoch(path: str, k: float, **options) -> float:
    return float(two_frame.mode_history(k, environment(path), **options).solved.eta_exit)


@contextlib.contextmanager
def _leg(name: str):
    """Change the exit's integration from outside the released code, and restore it."""
    saved = (photon_exit.SAMPLES_PER_PERIOD, photon_exit.DOP853)
    try:
        if name == "quadrature":
            photon_exit.SAMPLES_PER_PERIOD = 128
        if name == "steps":
            photon_exit.DOP853 = functools.partial(saved[1], first_step=1e-6, max_step=1e-3)
        yield
    finally:
        photon_exit.SAMPLES_PER_PERIOD, photon_exit.DOP853 = saved


def legs(path: str, k: float) -> tuple[float, ...]:
    out = [exit_epoch(path, k)]
    for name in LEGS:
        options = dict(rtol=1e-12, atol=1e-16) if name == "tolerances" else {}
        with _leg(name):
            out.append(exit_epoch(path, k, **options))
    return tuple(out)


def _transfers(path: str, k: float, history) -> list[np.ndarray]:
    env = environment(path)
    kern = kernel_set(ELLS, k, eta=env.eta, eta_0=float(env.background.eta_0))
    found = []
    for cs in two_frame.coefficient_sets(k, env, source="paper 1", history=history):
        sources, damping = two_frame.line_of_sight_inputs(k, cs, env)
        found.append(three_slots(kern, sources).transfer(damping))
    return found


def transfer_gap(path: str, k: float) -> tuple[float, float]:
    """The transfer against the photons kept to eta_0, (newtonian, cdm), of the largest."""
    env = environment(path)
    got = _transfers(path, k, two_frame.mode_history(k, env))
    kept = _transfers(path, k, two_frame.mode_history(k, env, exit_fraction=0.0))
    return tuple(float(np.max(np.abs(g - r)) / np.max(np.abs(r))) for g, r in zip(got, kept))


def t222_edges(pairs, ks: np.ndarray, exits: np.ndarray) -> tuple[list, list]:
    """`pairs` split into the places proper and T-222's edges: a pair one of whose modes keeps
    its photons to eta_0 (its exit is eta_0), which has no crossing to move between."""
    eta_0 = float(PLANCK_MODEL_PHOTONS.eta_0)
    kept = {round(float(k), 9) for k, e in zip(ks, exits) if float(e) >= eta_0 - 1e-9}
    edge = [p for p in pairs if round(p[0], 9) in kept or round(p[1], 9) in kept]
    return [p for p in pairs if p not in edge], edge


def places(ks: np.ndarray, exits: np.ndarray) -> list[tuple[float, float, float]]:
    """Neighbouring modes whose exits lie on different crossings of the mean.

    A step that stands off the median of the `WINDOW` steps either side of it by
    more than `MOVE` and by `SPREAD` times their median deviation. The scale is
    the local one, so the steep, smooth fall of the exit at low k is not a
    place, and two places side by side are both found.
    """
    d = np.diff(np.asarray(exits, dtype=float))
    found = []
    for j in range(d.size):
        lo, hi = max(0, j - WINDOW), min(d.size, j + WINDOW + 1)
        others = np.delete(d[lo:hi], j - lo)
        if others.size == 0:
            continue
        trend = float(np.median(others))
        spread = float(np.median(np.abs(others - trend)))
        if abs(d[j] - trend) > max(MOVE, SPREAD * spread):
            found.append((float(ks[j]), float(ks[j + 1]), float(d[j])))
    return found


# ---- the caches --------------------------------------------------------------

def _physics() -> str:
    """What the cached numbers depend on: `functions/`, not this script's report."""
    digest = hashlib.sha256()
    for path in sorted((ROOT / "functions").rglob("*.py")):
        digest.update(path.relative_to(ROOT).as_posix().encode("utf-8"))
        digest.update(path.read_bytes())
    return digest.hexdigest()[:16]


def _cache(name: str) -> Path:
    base = Path(os.environ.get("D48_CACHE", tempfile.gettempdir()))
    base.mkdir(parents=True, exist_ok=True)
    return base / f"d48-{_physics()}-s{STRIDE}-{name}.npz"


def _fill(name: str, ks, one, columns: int) -> np.ndarray:
    """`one(k)` at every k, resumable, saved atomically every 10 modes."""
    ks = np.asarray(ks, dtype=float)
    path, done, rows = _cache(name), 0, np.full((ks.size, columns), np.nan)
    if path.exists():
        with np.load(path) as z:
            if np.array_equal(z["k"], ks):
                done, rows = int(z["done"]), z["rows"].copy()
    for j in range(done, ks.size):
        rows[j] = one(float(ks[j]))
        if (j + 1) % 10 == 0 or j + 1 == ks.size:
            tmp = path.with_suffix(".tmp.npz")
            np.savez(tmp, k=ks, rows=rows, done=j + 1)
            os.replace(tmp, path)
    return rows


def _read(name: str, ks) -> np.ndarray | None:
    path = _cache(name)
    if not path.exists():
        return None
    with np.load(path) as z:
        if not np.array_equal(z["k"], np.asarray(ks, dtype=float)) or int(z["done"]) < len(ks):
            return None
        return z["rows"].copy()


def grid_exits(path: str) -> tuple[np.ndarray, np.ndarray] | None:
    grid, n = f9_grid(), CHUNKS[path]
    exits = np.empty(grid.size)
    for i in range(n):
        rows = _read(f"grid-{path}-{i}of{n}", grid[i::n])
        if rows is None:
            return None
        exits[i::n] = rows[:, 0]
    return grid, exits


def band_k(path: str) -> np.ndarray:
    grid = f9_grid()
    keep = np.zeros(grid.size, dtype=bool)
    for lo, hi in BANDS[path]:
        keep |= (grid >= lo) & (grid <= hi)
    return grid[keep]


def place_modes(path: str) -> np.ndarray:
    found = grid_exits(path)
    if found is None:
        raise SystemExit(f"run every `--part grid --path {path}` chunk first")
    pairs = places(*found)
    return np.unique(np.array([k for lo, hi, _ in pairs for k in (lo, hi)], dtype=float))


def sample_modes(path: str) -> np.ndarray:
    grid = f9_grid()
    nearest = [grid[int(np.argmin(np.abs(grid - k)))] for k in SAMPLE_K]
    return np.unique(np.concatenate([place_modes(path), nearest, grid[grid < LOW_K]]))


def gate_l() -> str:
    """Gate (l) as D47's record states it, refused if D47's sources have moved since."""
    if not D47_CSV.exists():
        return "D47's record is absent"
    with D47_CSV.open(encoding="utf-8") as fh:
        stamp = fh.readline().strip().removeprefix("# sources: ")
        rows = list(csv.reader(fh))
    if stamp != _digest(D47_SCRIPT):
        return "D47's record is stale: its sources have moved since it was made"
    for row in rows:
        if row[:2] == ["gate (l)", "(l) ell_max doubled"]:
            return (f"gate (l), from D47's record: doubling ell_max moves the transfer by "
                    f"{float(row[2]):.1e} of its maximum")
    return "D47's record carries no gate (l)"



def legs_modes(path: str) -> np.ndarray:
    return np.unique(np.concatenate([place_modes(path), f9_grid()[::LEGS_EVERY]]))


def run_part(part: str, path: str, chunk: int | None, ell_max: int | None) -> None:
    if part == "grid":
        n = CHUNKS[path]
        ks = f9_grid()[chunk::n]
        _fill(f"grid-{path}-{chunk}of{n}", ks, lambda k: (exit_epoch(path, k),), 1)
    elif part == "closure":
        _fill(f"closure-{path}-{ell_max}", band_k(path),
              lambda k: (exit_epoch(path, k, ell_max=ell_max),), 1)
    elif part == "transfer":
        _fill(f"transfer-{path}", sample_modes(path), lambda k: transfer_gap(path, k), 2)
    elif part == "legs":
        _fill(f"legs-{path}", legs_modes(path), lambda k: legs(path, k), 1 + len(LEGS))


# ---- the record and the report ----------------------------------------------------

def compute() -> dict:
    found: dict = {"stride": STRIDE, "grid": {}, "transfer": {}, "legs": {}, "closure": {}}
    missing = []
    for path in PATHS:
        g = grid_exits(path)
        if g is None:
            missing.append(f"--part grid --path {path} (every chunk)")
            continue
        found["grid"][path] = g
        for part, ks, cols in (("transfer", sample_modes(path), 2),
                               ("legs", legs_modes(path), 1 + len(LEGS))):
            rows = _read(f"{part}-{path}", ks)
            if rows is None:
                missing.append(f"--part {part} --path {path}")
            else:
                found[part][path] = (ks, rows)
        for ell in CLOSURES:
            rows = _read(f"closure-{path}-{ell}", band_k(path))
            if rows is None:
                missing.append(f"--part closure --path {path} --ell-max {ell}")
            else:
                found["closure"][(path, ell)] = (band_k(path), rows[:, 0])
    if missing:
        raise SystemExit("the caches are incomplete; run first:\n    " + "\n    ".join(missing))
    return found


def _write_csv(found: dict, stamp: str) -> None:
    path = ROOT.joinpath(*CSV_REL)
    with path.open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"# sources: {stamp}\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["part", "path", "k", "values"])
        w.writerow(["stride", "", "", str(found["stride"])])
        for p, (ks, ex) in found["grid"].items():
            for k, e in zip(ks, ex):
                w.writerow(["grid", p, repr(float(k)), repr(float(e))])
        for part in ("transfer", "legs"):
            for p, (ks, rows) in found[part].items():
                for k, row in zip(ks, rows):
                    w.writerow([part, p, repr(float(k)), *[repr(float(v)) for v in row]])
        for (p, ell), (ks, ex) in found["closure"].items():
            for k, e in zip(ks, ex):
                w.writerow(["closure", f"{p} {ell}", repr(float(k)), repr(float(e))])


def _from_csv() -> tuple[dict, str] | None:
    path = ROOT.joinpath(*CSV_REL)
    here = _digest(__file__)
    stamp = ""
    if path.exists():
        with path.open(encoding="utf-8") as fh:
            stamp = fh.readline().strip().removeprefix("# sources: ")
    if stamp != here:
        print(f"REFUSED: the CSV carries {stamp or 'nothing'} and this tree's sources "
              f"are {here}. --replot draws only numbers this code computed (T-54); run "
              "without it first.")
        return None
    rows: dict = {}
    stride = 1
    with path.open(encoding="utf-8") as fh:
        for r in csv.reader(fh):
            if not r or r[0].startswith("#") or r[0] == "part":
                continue
            if r[0] == "stride":
                stride = int(r[3])
                continue
            rows.setdefault((r[0], r[1]), []).append([float(v) for v in r[2:]])
    found: dict = {"stride": stride, "grid": {}, "transfer": {}, "legs": {}, "closure": {}}
    for (part, p), vals in rows.items():
        a = np.array(vals)
        if part == "closure":
            path_name, ell = p.split()
            found["closure"][(path_name, int(ell))] = (a[:, 0], a[:, 1])
        elif part == "grid":
            found["grid"][p] = (a[:, 0], a[:, 1])
        else:
            found[part][p] = (a[:, 0], a[:, 1:])
    return found, here


def report(found: dict, stamp: str) -> int:
    lines: list[str] = []

    def say(text: str = "") -> None:
        print(text)
        lines.append(text)

    register = tomllib.loads(REGISTER.read_text(encoding="utf-8"))["places"]
    smoke = found["stride"] != 1
    failures = []
    say(__doc__.split("USAGE")[0].rstrip())
    say()
    say(gate_l())
    say()
    say(f"sources: {stamp}")
    if smoke:
        say(f"A SMOKE RUN on every {found['stride']}-th mode: no count here is the registered one.")
    say()
    say("1. THE PLACES, score (i-b): neighbouring modes of F9's grid on different crossings")
    for p in PATHS:
        ks, ex = found["grid"][p]
        pairs, edges = t222_edges(places(ks, ex), ks, ex)
        registered = register.get(p)
        if smoke:
            verdict = "smoke"
        elif registered == len(pairs):
            verdict = "PASS"
        else:
            verdict = "FAIL" if isinstance(registered, int) else "UNREGISTERED"
            failures.append(f"places on {p}")
        say(f"   {p:5s} {ks.size} modes, exit {ex.min():.4f} to {ex.max():.4f}: "
            f"{len(pairs)} places, registered {registered}   {verdict}")
        for lo, hi, move in pairs:
            say(f"      k {lo:8.3f} -> {hi:8.3f}  move {move:+.4f}  = "
                f"{abs(move) / (2 * math.pi / lo):.2f} look-aheads 2 pi/k")
        for lo, hi, move in edges:
            say(f"      T-222's edge, not a place: k {lo:8.3f} -> {hi:8.3f}  move {move:+.4f}; "
                f"below it the photons are kept to eta_0")
    say()
    say(f"2. THE TRANSFER EITHER SIDE, score (ii): against the photons kept to eta_0, "
        f"below {photon_exit.EXIT_TOLERANCE:.0e}")
    for p in PATHS:
        ks, rows = found["transfer"][p]
        worst = rows.max(axis=1)
        j = int(np.argmax(worst))
        ok = float(worst.max()) < photon_exit.EXIT_TOLERANCE
        failures += [] if ok else [f"transfer on {p}"]
        say(f"   {p:5s} {ks.size} modes: largest {worst.max():.2e} at k = {ks[j]:.3f}   "
            f"{'PASS' if ok else 'FAIL'}")
    say()
    say("3. THE EXIT IS THE MODE'S, score (i-a): the largest move of the exit under each leg")
    for p in PATHS:
        ks, rows = found["legs"][p]
        base = rows[:, 0]
        placed = {round(k, 9) for lo, hi, _ in places(*found["grid"][p]) for k in (lo, hi)}
        for i, name in enumerate(LEGS, start=1):
            move = np.abs(rows[:, i] - base)
            crossed = [float(k) for k, m in zip(ks, move)
                       if name == "quadrature" and m > LEGS[name] and round(float(k), 9) in placed]
            scored = np.array([m for k, m in zip(ks, move) if float(k) not in crossed])
            ok = float(scored.max()) < LEGS[name]
            failures += [] if ok else [f"{name} on {p}"]
            say(f"   {p:5s} {name:10s} {ks.size} modes: {scored.max():.1e} "
                f"(allowed {LEGS[name]:.0e})   {'PASS' if ok else 'FAIL'}"
                + (f"; {len(crossed)} place modes change crossing, (i-b)'s: "
                   + ", ".join(f"{k:.3f}" for k in crossed) if crossed else ""))
    say()
    say("4. THE CLOSURE, recorded: the places in the bands at each ell_max")
    for p in PATHS:
        ks32, ex32 = found["grid"][p]
        for ell in (32, *CLOSURES):
            ks, ex = (ks32, ex32) if ell == 32 else found["closure"][(p, ell)]
            pairs = []
            for lo, hi in BANDS[p]:       # each band alone: the gap between two is no step
                inside = (ks >= lo) & (ks <= hi)
                pairs += places(ks[inside], ex[inside])
            say(f"   {p:5s} ell_max {ell:3d}: {len(pairs)} places in "
                + ", ".join(f"[{lo:g}, {hi:g}]" for lo, hi in BANDS[p]) + ": "
                + ", ".join(f"{lo:.2f} ({mv:+.3f})" for lo, _, mv in pairs))
    say()
    say("PASS" if not failures else "FAIL: " + ", ".join(failures))
    ROOT.joinpath(*TXT_REL).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return 0 if not failures or smoke else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--part", choices=("grid", "closure", "transfer", "legs"))
    ap.add_argument("--path", choices=PATHS)
    ap.add_argument("--chunk", type=int)
    ap.add_argument("--ell-max", type=int, choices=CLOSURES)
    ap.add_argument("--replot", action="store_true",
                    help="write the report from the stamped CSV alone")
    args = ap.parse_args()
    if args.part:
        if args.path is None:
            ap.error("--part needs --path")
        if args.part == "grid" and args.chunk not in range(CHUNKS[args.path]):
            ap.error(f"--part grid needs --chunk 0..{CHUNKS[args.path] - 1}")
        if args.part == "closure" and args.ell_max is None:
            ap.error("--part closure needs --ell-max")
        run_part(args.part, args.path, args.chunk, args.ell_max)
        return 0
    if not args.replot:
        _write_csv(compute(), _digest(__file__))
    loaded = _from_csv()
    if loaded is None:
        return 1
    return report(*loaded)


if __name__ == "__main__":
    raise SystemExit(main())
