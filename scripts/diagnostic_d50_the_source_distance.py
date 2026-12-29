r"""D50: v1.6.0's source-distance record, each part of the sky lensed by its own kernel.

The production remaps the whole unlensed sky by the recombination kernel. Here the sky is split
by where the line of sight lays it down (`functions.spectra.source_distance`): the recombination
shell, lensed at $\chi_*$ as the production lenses it, and late shells equal in $\chi$ to the
observer, each lensed by its own $\psi_s$ at its middle, every pair of shells by Eq. (78)
generalised to cross spectra. The record is the difference from the production's single
remapping over $\ell=2$ to 1000, as a share of $C_\ell$, at Planck's $(A_s,n_s)$.
Registered as recorded and not gated, expected below $10^{-3}$ of $C_\ell$. **The record is an
upper bound, falling with the split**: the dominant pair is the recombination shell with the
first late shell, whose sources sit near its far edge and are lensed at its middle, so a coarser
split lenses them too near and overstates the bias. It is printed at 16 late shells with 4 and 8
beside, not converged. The recombination shell is lensed at $\chi_*$ in both the record and the
production, so the visibility's own width in distance is not in the secondary record.

**The primary part (v1.7.0)**, recorded beside it: the recombination shell split at the
visibility's quantiles into 2, 4 and 8 parts, each lensed by its own kernel, less the shell's own
remapping at $\chi_*$, as a share of $C_\ell$ (`source_distance.primary_record`). D50 runs on each
background with `--model`.

Measured beside it, so the record states its own accuracy:

- the shells summed against the released transfer, mode by mode, and their cross spectra
  summed against $C_\ell$;
- the split at three levels, 4, 8 and 16 late shells;
- the top tenth of the modes left out, and the late shells' spectra cut at $\ell=600$.

USAGE
    python scripts/diagnostic_d50_the_source_distance.py --chunk 0 --chunks 6   one chunk (run package)
    python scripts/diagnostic_d50_the_source_distance.py                        every chunk, then the record
    python scripts/diagnostic_d50_the_source_distance.py --replot               the report from the CSV
    ... --model LCDM | EdS                                                      another background (v1.7.0)
"""

from __future__ import annotations

import argparse
import csv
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

from functions.spectra import interface as s24  # noqa: E402
from functions.spectra import source_distance as sd  # noqa: E402

CSV_REL = ("diagnostics", "d50-the-source-distance.csv")
TXT_REL = ("diagnostics", "d50-the-source-distance-v1.6.0.txt")
MODEL = "PLANCK"
#: The temperature to the record's top, the lensing potential to the remapping's.
ELLS = np.array([int(l) for l in s24.TEMPERATURE_SAMPLE if l <= sd.RECORD_ELL[1]])
LENSING_ELLS = s24.LENSING_SAMPLE
#: F9's grid of modes (T-56), so the lensing potential reaches the remapping's top as the
#: production's does. A cloud preview at k = 450 moved the record by 1.2e-6 of C_l with the
#: top tenth of its modes left out.
K_MAX = 1500.0
CHUNKS = 6
#: As registered: recorded, expected below this share of C_l.
EXPECTED = 1e-3
#: The late shells' spectra cut here, to show where they stop mattering.
SOURCE_TOP = 600
#: The computation itself: the shells sum back to the transfer, their spectra to C_l.
CLOSURE = 1e-12
COLUMNS = ("ell", "cl", "record_4", "record_8", "record_16", "with_recombination_16",
           "late_only_16", "late_share", "primary_2", "primary_4", "primary_8")


def _cache() -> Path:
    return Path(os.environ.get("D50_CACHE", Path(tempfile.gettempdir()) / "fccmb-d50"))


def _chunk_path(chunk: int, chunks: int, stamp: str) -> Path:
    return _cache() / f"d50-{bgs.cache_tag(MODEL)}{stamp}-{chunk}-of-{chunks}.npz"


def run_chunk(chunk: int, chunks: int) -> Path:
    stamp = _digest(__file__)
    path = _chunk_path(chunk, chunks, stamp)
    if path.exists():
        return path
    n = s24.mode_grid(s24.environment(MODEL, s24.RELEASED, K_MAX), K_MAX).size
    st = sd.shell_transfers(MODEL, ells=ELLS, lensing_ells=LENSING_ELLS, k_max=K_MAX,
                            modes=np.arange(chunk, n, chunks))
    _cache().mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name + ".partial.npz")
    np.savez(partial, temperature=st.temperature, lensing=st.lensing, computed=st.computed,
             closure=st.closure, code=np.array(st.code), parts=st.recombination_parts)
    os.replace(partial, path)
    return path


def compute(chunks: int = CHUNKS) -> sd.ShellTransfers:
    env = s24.environment(MODEL, s24.RELEASED, K_MAX)
    k = s24.mode_grid(env, K_MAX)
    sp = sd.split(env)
    chis = sd._distances(sp)
    merged = None
    for chunk in range(chunks):
        with np.load(run_chunk(chunk, chunks)) as held:
            part = sd.ShellTransfers(
                model=MODEL, ell=np.unique(ELLS), k=k, lensing_ell=np.unique(LENSING_ELLS),
                split=sp, temperature=held["temperature"], lensing_chi=chis,
                lensing=held["lensing"], computed=held["computed"],
                closure=float(held["closure"]), code=str(held["code"]),
                recombination_parts=held["parts"])
        merged = part if merged is None else merged.merged(part)
    return merged


def score(st: sd.ShellTransfers) -> tuple[list[list[float]], dict]:
    by_level = {n: sd.record(st, level=n) for n in sd.LEVELS}
    finest = by_level[max(sd.LEVELS)]
    cut = sd.record(st.truncated(s24.TRUNCATION_DROP), level=max(sd.LEVELS))
    top = sd.record(st, level=max(sd.LEVELS), source_top=SOURCE_TOP)
    ell = finest.ell
    k_change = float(np.max(np.abs(cut.record - finest.record)))
    primary = {n: sd.primary_record(st, parts=n) for n in sd.PARTS}
    found = {
        "closure": st.closure,
        "partition": max(r.partition for r in by_level.values()),
        "edge_eta": float(st.split.edges[0]),
        "edge_chi": st.split.chi_recombination,
        "chi_star": st.split.chi_star,
        "levels": {n: (float(np.max(np.abs(r.record))),
                       int(ell[np.argmax(np.abs(r.record))])) for n, r in by_level.items()},
        "bands": [(lo, hi, float(np.max(np.abs(finest.record[(ell >= lo) & (ell <= hi)]))))
                  for lo, hi in ((2, 30), (31, 300), (301, 1000))],
        "parts": (float(np.max(np.abs(finest.with_recombination))),
                  float(np.max(np.abs(finest.late_only)))),
        "split_8_16": float(np.max(np.abs(by_level[8].record - finest.record))),
        "split_4_16": float(np.max(np.abs(by_level[4].record - finest.record))),
        "k_drop": k_change,
        "source_top": float(np.max(np.abs(top.record - finest.record))),
        "late_share": [(int(l), float(finest.late_share[ell == l][0])) for l in (2, 10, 30, 100)],
        "primary": {n: (float(np.max(np.abs(r.record))), int(ell[np.argmax(np.abs(r.record))]))
                    for n, r in primary.items()},
        "primary_partition": max(r.partition for r in primary.values()),
        "primary_steps": [float(np.max(np.abs(primary[b].record - primary[a].record)))
                          for a, b in zip(sd.PARTS, sd.PARTS[1:])],
        "shares": {n: [float(s) for s in st.split.part_shares[n]] for n in sd.PARTS},
        "chi2_secondary": {n: sd.accumulated_chi2(ell, r.record) for n, r in by_level.items()},
        "chi2_primary": {n: sd.accumulated_chi2(primary[n].ell, primary[n].record) for n in sd.PARTS},
        "part_distances": {n: [float(c) for c in st.split.part_distances[n]] for n in sd.PARTS},
        "model": MODEL,
    }
    rows = [[float(l), float(finest.cl[i]), float(by_level[4].record[i]),
             float(by_level[8].record[i]), float(finest.record[i]),
             float(finest.with_recombination[i]), float(finest.late_only[i]),
             float(finest.late_share[i])] + [float(primary[n].record[i]) for n in sd.PARTS]
            for i, l in enumerate(ell)]
    return rows, found


def _write_csv(rows, found, stamp: str) -> None:
    path = ROOT.joinpath(*bgs.csv_rel(CSV_REL, MODEL))
    with path.open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"# sources: {stamp}\n")
        fh.write(f"# summary: {found!r}\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        for row in rows:
            w.writerow([repr(v) for v in row])


def _from_csv():
    path = ROOT.joinpath(*bgs.csv_rel(CSV_REL, MODEL))
    here = _digest(__file__)
    if not path.exists():
        print("REFUSED: no record to replot; run without --replot.")
        return None
    with path.open(encoding="utf-8") as fh:
        stamp = fh.readline().strip().removeprefix("# sources: ")
        summary = fh.readline().strip().removeprefix("# summary: ")
    if stamp != here:
        print(f"REFUSED: the CSV carries {stamp or 'nothing'} and this tree's sources are "
              f"{here}. --replot draws only numbers this code computed (T-54); run without it.")
        return None
    import ast
    return ast.literal_eval(summary), here


def report(found: dict, stamp: str) -> int:
    lines: list[str] = []

    def say(text: str = "") -> None:
        print(text)
        lines.append(text)

    say(__doc__.split("USAGE")[0].rstrip())
    say()
    say(f"sources: {stamp}")
    say(f"background: {bgs.NAME[found.get('model', 'PLANCK')]}")
    say()
    say(f"split: the recombination shell to eta = {found['edge_eta']:.4f} (chi = "
        f"{found['edge_chi']:.4f}, chi_* = {found['chi_star']:.4f}); late shells equal in chi")
    say(f"the shells summed against the released transfer: {found['closure']:.1e} of its largest")
    say(f"their cross spectra summed against C_l: {found['partition']:.1e} of C_l")
    say()
    say("the record, (each part by its own kernel - the production) / C_l, l = 2 to 1000:")
    for n, (worst, at) in sorted(found["levels"].items()):
        say(f"  {n:2d} late shells: worst {worst:.2e}, at l = {at}")
    for lo, hi, worst in found["bands"]:
        say(f"  l = {lo} to {hi}: worst {worst:.2e}")
    say(f"  of it, the recombination shell with a late one {found['parts'][0]:.2e}, "
        f"two late shells {found['parts'][1]:.2e}")
    say()
    say("its accuracy:")
    say(f"  the split, 8 against 16 late shells: {found['split_8_16']:.1e}; "
        f"4 against 16: {found['split_4_16']:.1e}")
    say(f"  the top tenth of the modes left out: {found['k_drop']:.1e}")
    say(f"  the late shells' spectra cut at l = {SOURCE_TOP}: {found['source_top']:.1e}")
    say("  the late shells' own share of C_l: " + ", ".join(
        f"l = {l}: {v:.2e}" for l, v in found["late_share"]))
    say()
    levels = found["levels"]
    finest = max(levels, key=int)
    bound = levels[finest][0]
    sound = (found["closure"] <= CLOSURE and found["partition"] <= CLOSURE
             and found["primary_partition"] <= CLOSURE)
    say("the recombination shell is lensed at chi_* in both the secondary record and the "
        "production; the visibility's own width is the primary part, below")
    primary = found["primary"]
    finest_parts = max(primary, key=int)
    say(f"RECORDED  the primary source-distance bias: the recombination shell at the "
        f"visibility's quantiles, worst {primary[finest_parts][0]:.1e} of C_l at {finest_parts} "
        f"parts (l = {primary[finest_parts][1]}), "
        + ", ".join(f"{primary[n][0]:.1e} at {n}" for n in sorted(primary, key=int)
                    if n != finest_parts)
        + f"; the parts sum to the shell to {found['primary_partition']:.1e}")
    steps = found["primary_steps"]
    say("  between levels, each the largest difference over l between two successive levels' "
        "records, as a share of C_l: the steps converge where they shrink, which the value at "
        "the finest level need not yet show")
    say("  between levels: " + ", ".join(f"{a} to {b} parts {s:.1e}" for (a, b), s in zip(
        zip(sd.PARTS, sd.PARTS[1:]), steps)) + (
        "; converging" if all(x > y for x, y in zip(steps, steps[1:])) else "; NOT yet converging"))
    say("  each part's share of W at the shell's edge, against 1/n: " + "; ".join(
        f"{n}: " + ", ".join(f"{s:.3f}" for s in found["shares"][n])
        for n in sorted(found["shares"], key=int)))
    say("  the parts' lensing distances, far to near: " + "; ".join(
        f"{n}: " + ", ".join(f"{c:.4f}" for c in found["part_distances"][n])
        for n in sorted(found["part_distances"], key=int)) + f" (chi_* = {found['chi_star']:.4f})")
    say(f"RECORDED  the source-distance bias: below {bound:.1e} of C_l at {finest} late shells, an "
        f"upper bound falling with the split ("
        + ", ".join(f"{levels[n][0]:.1e} at {n}" for n in sorted(levels, key=int) if n != finest)
        + f"); {'below' if bound < EXPECTED else 'NOT below'} the expected {EXPECTED:.0e}")
    say("the noise over l = 2 to 1000, the accumulated Delta chi^2 = sum (2l+1)/2 (Delta C_l/C_l)^2 "
        "(enters the production path at 0.1): the secondary " + ", ".join(
            f"{found['chi2_secondary'][n]:.1e} at {n} shells" for n in sorted(found["chi2_secondary"], key=int))
        + "; the primary " + ", ".join(
            f"{found['chi2_primary'][n]:.1e} at {n} parts" for n in sorted(found["chi2_primary"], key=int)))
    say(f"{'PASS' if sound else 'FAIL'}  the split sums back to the released transfer and "
        f"spectrum, below {CLOSURE:.0e}")
    ROOT.joinpath(*bgs.txt_rel(TXT_REL, MODEL)).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return 0 if sound else 1


def main() -> int:
    global MODEL
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", default="PLANCK", choices=bgs.CHOICES,
                    help="the background (v1.7.0); Planck's records keep their names")
    ap.add_argument("--chunk", type=int)
    ap.add_argument("--chunks", type=int, default=CHUNKS)
    ap.add_argument("--replot", action="store_true",
                    help="write the report from the stamped CSV alone")
    args = ap.parse_args()
    MODEL = bgs.key(args.model)
    if args.chunk is not None:
        run_chunk(args.chunk, args.chunks)
        return 0
    if not args.replot:
        rows, found = score(compute(args.chunks))
        _write_csv(rows, found, _digest(__file__))
    loaded = _from_csv()
    if loaded is None:
        return 1
    return report(*loaded)


if __name__ == "__main__":
    raise SystemExit(main())
