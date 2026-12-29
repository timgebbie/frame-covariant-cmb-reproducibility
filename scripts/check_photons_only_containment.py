#!/usr/bin/env python3
r"""D58: G-38, containment with the neutrinos switched off, against v1.7.0 recomputed on this machine.

With $N_{\rm eff}=0$ the neutrinos' rows are absent from the state, not zero, and every record of
v1.7.0 is returned bit for bit on one machine (sec:v180-test). Two readings make it:

1. **The released route on Planck and LCDM, every mode.** The production transfer (S24's
   released configuration, the temperature and the lensing potential at the production's
   samples, every mode of F9's grid to k = 1500) is computed once with this tree's `functions/` on
   v1.7.0's photons-only backgrounds (`interface.PHOTONS_ONLY`) and once with v1.7.0's, each in
   its own process on the same machine, and compared mode by mode in both threadings and the
   lensing potential, bit for bit, with nothing excepted. No record of v1.7.0 holds these
   backgrounds any more, so this is where their containment is read.
2. **The records on a predecessor's route, and Einstein-de Sitter's.** Their tables, every row
   below the stamp lines, against v1.7.0's: each table's SHA-256 at the tag `v1.7.0` is
   registered below, so the check needs no copy of v1.7.0 and is read whenever the report is.
   The regeneration remakes them with this tree's code on the machine that made v1.7.0's, and
   the stamp is the only line that may differ. Einstein-de Sitter is read here, through its
   D50, D51 and D52 records, and not through a third pair of transfers. Its D49 record is not:
   T-226's repair forms the drift rows from Legendre coefficients, equal to the PSTF route to
   1e-12 (`tests/test_drift_control.py`) and not bit for bit.

    python scripts/check_photons_only_containment.py --tree this --model PLANCK --chunk 0 --chunks 6
    python scripts/check_photons_only_containment.py --tree PATH --model PLANCK --chunk 0 --chunks 6
    python scripts/check_photons_only_containment.py --reference PATH        the record
    python scripts/check_photons_only_containment.py --replot                its report
"""

from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _fingerprint import source_fingerprint as _digest  # noqa: E402
from diagnostic_d52_the_lensed_spectrum import K_MAXES  # noqa: E402

CSV_REL = ("diagnostics", "d58-the-photons-only-containment.csv")
TXT_REL = ("diagnostics", "d58-the-photons-only-containment-v1.8.0.txt")
#: Each background as v1.7.0 names it, and as this tree names its photons-only control.
MODELS = {"PLANCK": "PLANCK_PHOTONS", "LCDM": "LCDM_PHOTONS"}
CHUNKS = 6
BLOCKS = ("newtonian", "cdm", "lensing")
COLUMNS = ("model", "k", "identical", "move_newtonian", "move_cdm", "move_lensing")

#: The records whose values the neutrinos must not reach, regenerated on the machine that made
#: v1.7.0's: the predecessor's routes (the held path, the released potential and the older records)
#: and Einstein-de Sitter's. Each with the SHA-256 (first 32 hex) of its rows below the stamp
#: lines at the tag `v1.7.0` (9c87471). The frozen records are not listed: nothing remakes them.
V170_TABLES = {
    "diagnostics/d32-isw-discriminator.csv": "7e0280c8cc33990c0225165b2dcd379a",
    "diagnostics/d35-which-term-accumulates.csv": "320d9a677638df3b7a07391affb994b0",
    "diagnostics/d42-does-the-source-oscillate-in-k.csv": "aeef443e791e3c04e2442986524ff61b",
    "diagnostics/d46-the-solved-potential.csv": "7d24ae9115abfc2f675a9a0c9b9527a2",
    "diagnostics/d47-the-transition.csv": "d38f79a4d83f55b1b5b466feab6f2bf2",
    "diagnostics/d48-the-photons-exit.csv": "8e2bb5e9f40c6b23c4b1118820c83e13",
    "diagnostics/d50-the-source-distance-eds.csv": "ca50c74def3e1af9160825173f70f364",
    "diagnostics/d51-the-frame-control-eds.csv": "0c9f85ec032f1fd89935025aea7310c6",
    "diagnostics/d52-the-lensed-spectrum-eds.csv": "f13cd3df295947ae5fe3bdac002e092f",
    "outputs/criterion-5b-gate.csv": "ac87bb9656efd4f7dec3cd814b9e1960",
    "outputs/criterion-5b.csv": "976afa14ae2169afbed4de9bf7dc24ec",
    "outputs/f1-appendix-f-residuals.csv": "b4e22f7ebad4fc14aa4d52cd185a3f37",
    "outputs/f2-truncation.csv": "47f098564cf01e6a5065d1ef48470d0c",
    "outputs/f3-angular-spectrum.csv": "a963746aff3214dec48ddeab86894915",
    "outputs/f4-correlation.csv": "069f5cdd224baee9da44206b1a87fbf4",
    "outputs/f5-sources.csv": "f9d60f5d402bd0186760cead5ef6b955",
    "outputs/f6-approximations.csv": "f6f9be3d84b679a0d2ebcae5fcd3ad12",
    "outputs/f7-frames.csv": "e65b7c8f4e10df3a0e83c00adf89f042",
    "outputs/f10-formation-surface.csv": "c81e95150bc9a954d65d3e5a33d101b5",
}

#: Run in a fresh process with the tree's `functions/` first on the path, so the two trees never
#: share an import. Both trees have this interface (v1.6.0's S24 onward).
DRIVER = r"""
import sys
import numpy as np
tree, out, model, chunk, chunks, k_max = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6])
sys.path.insert(0, tree)
from functions.spectra import interface as s24
part = s24.transfer_chunk(model, configuration=s24.RELEASED, ells=s24.TEMPERATURE_SAMPLE,
                          k_max=k_max, lensing_ells=s24.LENSING_SAMPLE, chunk=chunk, chunks=chunks)
k = s24.mode_grid(s24.environment(model, s24.RELEASED, k_max), k_max)
np.savez(out, computed=part.computed, k=k,
         **{name: part.blocks[name] for name in ("newtonian", "cdm", "lensing")})
"""


def _cache() -> Path:
    return Path(os.environ.get("D58_CACHE", Path(tempfile.gettempdir()) / "fccmb-d58"))


def _tree(name: str) -> Path:
    return ROOT if name == "this" else Path(name).resolve()


def _chunk_path(label: str, model: str, chunk: int, chunks: int) -> Path:
    return _cache() / f"d58-{_digest(__file__)}-{label}-{model}-{chunk}-of-{chunks}.npz"


def run_chunk(tree: str, model: str, chunk: int, chunks: int) -> Path:
    label = "this" if tree == "this" else "reference"
    path = _chunk_path(label, model, chunk, chunks)
    if not path.exists():
        _cache().mkdir(parents=True, exist_ok=True)
        partial = path.with_name(path.name + ".partial.npz")
        name = MODELS[model] if label == "this" else model
        env = dict(os.environ, PYTHONPATH="")
        subprocess.run([sys.executable, "-c", DRIVER, str(_tree(tree)), str(partial), name,
                        str(chunk), str(chunks), repr(K_MAXES[model])],
                       check=True, env=env, cwd=str(_cache()))
        os.replace(partial, path)
    return path


def _merged(label: str, model: str, chunks: int) -> dict:
    merged: dict = {}
    for chunk in range(chunks):
        with np.load(_chunk_path(label, model, chunk, chunks)) as held:
            computed = held["computed"]
            if not merged:
                merged = {name: np.zeros_like(held[name]) for name in BLOCKS}
                merged.update(k=held["k"], computed=np.zeros_like(computed))
            for name in BLOCKS:
                merged[name][:, computed] = held[name][:, computed]
            merged["computed"] |= computed
    if not np.all(merged["computed"]):
        raise SystemExit(f"REFUSED: the {label} chunks of {model} leave modes uncomputed")
    return merged


def table_digest(path: Path) -> str:
    """A record's rows below its stamp lines, hashed as `V170_TABLES` registers them."""
    rows = [line for line in path.read_text(encoding="utf-8").splitlines()
            if not line.startswith("#")]
    return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()[:32]


def compare_records() -> dict[str, str]:
    return {rel: ("missing" if not (ROOT / rel).is_file()
                  else "same" if table_digest(ROOT / rel) == digest else "differs")
            for rel, digest in V170_TABLES.items()}


def compare(chunks: int) -> tuple[list[list], dict]:
    rows, moved = [], {}
    for model in MODELS:
        this, ref = _merged("this", model, chunks), _merged("reference", model, chunks)
        if not np.array_equal(this["k"], ref["k"]):
            raise SystemExit(f"REFUSED: the two trees' grids of modes differ on {model}")
        moved[model] = []
        for j, k in enumerate(ref["k"]):
            same = all(np.array_equal(this[b][:, j], ref[b][:, j]) for b in BLOCKS)
            moves = [float(np.max(np.abs(this[b][:, j] - ref[b][:, j]))
                           / max(float(np.max(np.abs(ref[b][:, j]))), 1e-300)) for b in BLOCKS]
            if not same:
                moved[model].append(float(k))
            rows.append([model, float(k), float(same)] + moves)
    found = {"modes": {m: int(sum(1 for r in rows if r[0] == m)) for m in MODELS},
             "moved": moved}
    return rows, found


def _write(rows, found, stamp: str) -> None:
    with ROOT.joinpath(*CSV_REL).open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"# sources: {stamp}\n")
        fh.write(f"# summary: {found!r}\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        for r in rows:
            w.writerow([r[0]] + [repr(float(v)) for v in r[1:]])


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
    rows = [{c: (v if c == "model" else float(v)) for c, v in zip(table[0], r)} for r in table[1:]]
    return rows, found, here


def report(rows, found, stamp: str) -> int:
    lines: list[str] = []

    def say(text: str = "") -> None:
        print(text)
        lines.append(text)

    say(__doc__.split("    python")[0].rstrip())
    say()
    say(f"sources: {stamp}")
    say()
    sound = True
    for model, name in MODELS.items():
        mine = [r for r in rows if r["model"] == model]
        moved = found["moved"][model]
        worst = {b: max(r[f"move_{b}"] for r in mine) for b in BLOCKS}
        ok = not moved
        sound &= ok
        say(f"{'PASS' if ok else 'FAIL'}  G-38 {model}: {len(mine)} modes to k = {K_MAXES[model]:.0f}, "
            f"this tree's {name} against v1.7.0's {model}, bit for bit in both threadings and the "
            f"lensing potential" + ("" if ok else
                                    f"; {len(moved)} moved, the first at k = {moved[0]:.3f}, "
                                    f"worst {max(worst.values()):.1e}"))
    say()
    records = compare_records()
    differ = [rel for rel, state in records.items() if state != "same"]
    for rel, state in records.items():
        say(f"  {state:<8} {rel}")
    ok = not differ
    sound &= ok
    say(f"{'PASS' if ok else 'FAIL'}  G-38 the {len(records)} records on a predecessor's route and "
        f"Einstein-de Sitter's: every row below the stamp lines is v1.7.0's"
        + ("" if ok else f"; not {', '.join(differ)}"))
    ROOT.joinpath(*TXT_REL).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return 0 if sound else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tree", help="'this', or the reference tree's path, for one chunk")
    ap.add_argument("--model", choices=sorted(MODELS))
    ap.add_argument("--chunk", type=int)
    ap.add_argument("--chunks", type=int, default=CHUNKS)
    ap.add_argument("--reference", help="v1.7.0's tree: the record, and any chunk still missing")
    ap.add_argument("--replot", action="store_true")
    args = ap.parse_args()
    if args.chunk is not None:
        if not (args.tree and args.model):
            ap.error("--chunk needs --tree and --model")
        run_chunk(args.tree, args.model, args.chunk, args.chunks)
        return 0
    if not args.replot:
        if not args.reference:
            ap.error("the record needs --reference, v1.7.0's tree")
        for model in MODELS:
            for chunk in range(args.chunks):
                run_chunk("this", model, chunk, args.chunks)
                run_chunk(args.reference, model, chunk, args.chunks)
        _write(*compare(args.chunks), _digest(__file__))
    loaded = _read()
    if loaded is None:
        return 1
    return report(*loaded)


if __name__ == "__main__":
    raise SystemExit(main())
