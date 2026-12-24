#!/usr/bin/env python3
r"""D56: gate (x), containment against the previous release, recomputed on this machine.

With T-222 in place, every mode whose exit window ends before $\eta_0$ must return v1.6.0's
transfer **bit for bit**, against a reference recomputed from v1.6.0's code on the machine that
runs the release (sec:v170-construction). The same driver computes Planck's production transfer
(S24's released configuration, the temperature and the lensing potential at the production's
samples, on F9's grid of modes) once with this tree's `functions/` and once with the reference
tree's, each in its own process, and the two are compared mode by mode, in both threadings and
in the lensing potential. A mode whose exit window, v1.6.0's exit plus $2\pi/k$, runs past
$\eta_0$ is T-222's: it is listed with its move and is not required to agree. (x)'s third clause
is read here too: on every such mode this tree's transfer equals its own reference with the
photons kept in the constraints to $\eta_0$ (exit fraction 0, score (ii)'s reference), exactly.
The rest of (x), every v1.6.0 gate on Planck keeping its verdict, is the regeneration's own
records.

    python scripts/check_release_containment.py --tree this --chunk 0 --chunks 6        (run package)
    python scripts/check_release_containment.py --tree PATH --chunk 0 --chunks 6        the reference
    python scripts/check_release_containment.py --reference PATH                        the record
    python scripts/check_release_containment.py --replot                                its report
"""

from __future__ import annotations

import argparse
import ast
import csv
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _fingerprint import source_fingerprint as _digest  # noqa: E402

CSV_REL = ("diagnostics", "d56-the-release-containment.csv")
TXT_REL = ("diagnostics", "d56-the-release-containment-v1.7.0.txt")
MODEL = "PLANCK"
#: F9's grid of modes (T-56), as D52 and the production use it.
K_MAX = 1500.0
CHUNKS = 6
BLOCKS = ("newtonian", "cdm", "lensing")
COLUMNS = ("k", "exit_reference", "exit_this", "window_end", "kept", "identical",
           "move_newtonian", "move_cdm", "move_lensing", "kept_exact")

#: Run in a fresh process with the tree's `functions/` first on the path, so the two trees never
#: share an import. Both trees have this interface (v1.6.0's S24 onward).
DRIVER = r"""
import sys
import numpy as np
tree, out, chunk, chunks, k_max = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
sys.path.insert(0, tree)
from functions.spectra import interface as s24
from functions.spectra import two_frame
part = s24.transfer_chunk("PLANCK", configuration=s24.RELEASED, ells=s24.TEMPERATURE_SAMPLE,
                          k_max=k_max, lensing_ells=s24.LENSING_SAMPLE, chunk=chunk, chunks=chunks)
env = s24.environment("PLANCK", s24.RELEASED, k_max)
k = s24.mode_grid(env, k_max)
exits = np.full(k.size, np.nan)
for j in np.nonzero(part.computed)[0]:
    exits[j] = two_frame.mode_history(float(k[j]), env).solved.eta_exit
np.savez(out, computed=part.computed, exits=exits, k=k, eta_0=float(env.background.eta_0),
         **{name: part.blocks[name] for name in ("newtonian", "cdm", "lensing")})
"""


def _cache() -> Path:
    return Path(os.environ.get("D56_CACHE", Path(tempfile.gettempdir()) / "fccmb-d56"))


def _tree(name: str) -> Path:
    return ROOT if name == "this" else Path(name).resolve()


def _chunk_path(label: str, chunk: int, chunks: int) -> Path:
    return _cache() / f"d56-{_digest(__file__)}-{label}-{chunk}-of-{chunks}.npz"


def run_chunk(tree: str, chunk: int, chunks: int) -> Path:
    label = "this" if tree == "this" else "reference"
    path = _chunk_path(label, chunk, chunks)
    if not path.exists():
        _cache().mkdir(parents=True, exist_ok=True)
        partial = path.with_name(path.name + ".partial.npz")
        env = dict(os.environ, PYTHONPATH="")
        subprocess.run([sys.executable, "-c", DRIVER, str(_tree(tree)), str(partial), str(chunk),
                        str(chunks), repr(K_MAX)], check=True, env=env, cwd=str(_cache()))
        os.replace(partial, path)
    return path


def _merged(label: str, chunks: int) -> dict:
    merged: dict = {}
    for chunk in range(chunks):
        with np.load(_chunk_path(label, chunk, chunks)) as held:
            computed = held["computed"]
            if not merged:
                merged = {name: np.zeros_like(held[name]) for name in BLOCKS}
                merged.update(exits=np.full(held["k"].size, np.nan), k=held["k"],
                              eta_0=float(held["eta_0"]), computed=np.zeros_like(computed))
            for name in BLOCKS:
                merged[name][:, computed] = held[name][:, computed]
            merged["exits"][computed] = held["exits"][computed]
            merged["computed"] |= computed
    if not np.all(merged["computed"]):
        raise SystemExit(f"REFUSED: the {label} chunks leave modes uncomputed")
    return merged


def kept_exactly(this: dict, modes: list[int]) -> dict[int, bool]:
    """On each of `modes`, this tree's production transfer against the same mode with the photons
    kept in the constraints to eta_0 (exit fraction 0), bit for bit in every block."""
    import functools
    sys.path.insert(0, str(ROOT))
    from functions.spectra import interface as s24
    from functions.spectra import two_frame
    plan = s24._plan("PLANCK", s24.RELEASED, s24.TEMPERATURE_SAMPLE, K_MAX, s24.LENSING_SAMPLE)
    blocks = s24._blocks(plan)
    solve_mode, solve_transition = two_frame.solve_mode, two_frame.solve_transition
    two_frame.solve_mode = functools.partial(solve_mode, exit_fraction=0.0)
    two_frame.solve_transition = functools.partial(solve_transition, exit_fraction=0.0)
    try:
        out = {}
        for j in modes:
            s24._mode(plan, j, blocks)
            out[j] = all(np.array_equal(blocks[b][:, j], this[b][:, j]) for b in BLOCKS)
        return out
    finally:
        two_frame.solve_mode, two_frame.solve_transition = solve_mode, solve_transition


def compare(chunks: int = CHUNKS) -> tuple[list[list[float]], dict]:
    this, ref = _merged("this", chunks), _merged("reference", chunks)
    eta_0_ref = ref["eta_0"]
    kept_modes = [j for j, k in enumerate(ref["k"])
                  if float(ref["exits"][j]) + 2.0 * math.pi / float(k) > eta_0_ref]
    exact = kept_exactly(this, kept_modes)
    if not np.array_equal(this["k"], ref["k"]):
        raise SystemExit("REFUSED: the two trees' grids of modes differ")
    eta_0 = ref["eta_0"]
    rows, moved_outside = [], []
    for j, k in enumerate(ref["k"]):
        window_end = float(ref["exits"][j]) + 2.0 * math.pi / float(k)
        kept = window_end > eta_0
        same = all(np.array_equal(this[b][:, j], ref[b][:, j]) for b in BLOCKS)
        moves = [float(np.max(np.abs(this[b][:, j] - ref[b][:, j]))
                       / max(float(np.max(np.abs(ref[b][:, j]))), 1e-300)) for b in BLOCKS]
        if not kept and not same:
            moved_outside.append(float(k))
        rows.append([float(k), float(ref["exits"][j]), float(this["exits"][j]), window_end,
                     float(kept), float(same)] + moves + [float(exact.get(j, False))])
    found = {"modes": len(rows), "kept": int(sum(r[4] for r in rows)),
             "moved_outside": moved_outside, "eta_0": eta_0,
             "kept_inexact": [float(ref["k"][j]) for j, ok in exact.items() if not ok]}
    return rows, found


def _write(rows, found, stamp: str) -> None:
    with ROOT.joinpath(*CSV_REL).open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"# sources: {stamp}\n")
        fh.write(f"# summary: {found!r}\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        for r in rows:
            w.writerow([repr(float(v)) for v in r])


def _read():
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
        print(f"REFUSED: the CSV carries {stamp or 'nothing'} and this tree's sources are {here}.")
        return None
    return [dict(zip(table[0], map(float, r))) for r in table[1:]], found, here


def report(rows, found, stamp: str) -> int:
    lines: list[str] = []

    def say(text: str = "") -> None:
        print(text)
        lines.append(text)

    say(__doc__.split("    python")[0].rstrip())
    say()
    say(f"sources: {stamp}")
    say(f"Planck, {found['modes']} modes to k = {K_MAX:.0f}; eta_0 = {found['eta_0']:.5f}")
    say()
    kept = [r for r in rows if r["kept"]]
    say(f"the modes whose exit window runs past eta_0 (T-222's), {len(kept)}, and their moves:")
    say("      k     v1.6.0's exit  window end   now       Newtonian  CDM        lensing")
    for r in kept:
        say(f"  {r['k']:7.3f}  {r['exit_reference']:9.4f}     {r['window_end']:8.4f}   "
            f"{r['exit_this']:8.4f}  {r['move_newtonian']:.1e}    {r['move_cdm']:.1e}    "
            f"{r['move_lensing']:.1e}")
    say()
    outside = found["moved_outside"]
    inexact = found.get("kept_inexact", [])
    say(f"{'PASS' if not inexact else 'FAIL'}  (x) on every kept mode, {len(kept)}, the transfer "
        "equals its own reference with the photons kept to eta_0, bit for bit"
        + ("" if not inexact else f"; not at k = {', '.join(f'{k:.3f}' for k in inexact)}"))
    sound = not outside and not inexact
    say(f"{'PASS' if sound else 'FAIL'}  (x) every other mode, {found['modes'] - len(kept)}, "
        f"bit for bit in both threadings and the lensing potential"
        + ("" if sound else f"; moved: k = {', '.join(f'{k:.3f}' for k in outside[:10])}"))
    ROOT.joinpath(*TXT_REL).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return 0 if sound else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tree", help="'this', or the reference tree's path, for one chunk")
    ap.add_argument("--chunk", type=int)
    ap.add_argument("--chunks", type=int, default=CHUNKS)
    ap.add_argument("--reference", help="the reference tree, to compute any chunk still missing")
    ap.add_argument("--replot", action="store_true")
    args = ap.parse_args()
    if args.chunk is not None:
        if not args.tree:
            ap.error("--chunk needs --tree")
        run_chunk(args.tree, args.chunk, args.chunks)
        return 0
    if not args.replot:
        for chunk in range(args.chunks):
            run_chunk("this", chunk, args.chunks)
            if args.reference:
                run_chunk(args.reference, chunk, args.chunks)
        _write(*compare(args.chunks), _digest(__file__))
    loaded = _read()
    if loaded is None:
        return 1
    return report(*loaded)


if __name__ == "__main__":
    raise SystemExit(main())
