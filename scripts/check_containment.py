#!/usr/bin/env python3
r"""Gate (o), containment: with the second-order terms off, v1.6.0 returns v1.5.1's spectra.

S24's interface (`functions.spectra.interface`) computes each background's unlensed spectrum,
both threadings, at F9's multipoles on F9's grid; it must equal F9's record **bit for bit**, made
on the same machine. F9 computes the released line of sight as v1.5.1 did, so this reads the
switch the registration names: the production route with no lensing is v1.5.1's computation. The
rest of (o), every v1.5.1 gate keeping its verdict, is the harness's own regeneration.

    python scripts/check_containment.py --model PLANCK --chunk 0 --chunks 6   (run package)
    python scripts/check_containment.py                                         every chunk, then (o)
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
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

from functions.background.flrw import PLANCK_N_S  # noqa: E402
from functions.spectra import interface as s24  # noqa: E402

F9_SCRIPT = ROOT / "scripts" / "figure_f9_acoustic_spectrum.py"
F9_CSV = ROOT / "outputs" / "f9-acoustic-spectrum.csv"
#: The interface's model for each of F9's backgrounds, by F9's column label.
MODELS = {"CDM (Einstein-de Sitter)": "CDM", r"$\Lambda$CDM": "LCDM", "PLANCK_MODEL": "PLANCK"}
CHUNKS = 6


def _f9():
    spec = importlib.util.spec_from_file_location("figure_f9", F9_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _cache() -> Path:
    return Path(os.environ.get("CONTAINMENT_CACHE", Path(tempfile.gettempdir()) / "fccmb-o"))


def run_chunk(model: str, chunk: int, chunks: int) -> Path:
    path = _cache() / f"o-{_digest(__file__)}-{model}-{chunk}-of-{chunks}.pkl"
    if not path.exists():
        part = s24.transfer_chunk(model, configuration=s24.RELEASED, ells=_f9().ELLS,
                                  k_max=_f9().K_MAX, chunk=chunk, chunks=chunks)
        _cache().mkdir(parents=True, exist_ok=True)
        partial = path.with_name(path.name + ".partial")
        partial.write_bytes(pickle.dumps(part))
        os.replace(partial, path)
    return path


def _f9_record() -> dict:
    with F9_CSV.open(encoding="utf-8") as fh:
        lines = [line for line in fh]
    stamp = next(l.strip().removeprefix("# sources: ") for l in lines if l.startswith("# sources:"))
    f9 = _f9()
    if stamp != f9.source_fingerprint():
        raise SystemExit(f"REFUSED: F9's record carries {stamp}, not this tree's "
                         f"{f9.source_fingerprint()}: regenerate F9 on this machine first.")
    rows = list(csv.reader(l for l in lines if not l.startswith("#")))
    head, body = rows[0], rows[1:]
    return {name: np.array([float(r[i]) for r in body]) for i, name in enumerate(head)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", choices=sorted(set(MODELS.values())))
    ap.add_argument("--chunk", type=int)
    ap.add_argument("--chunks", type=int, default=CHUNKS)
    args = ap.parse_args()
    if args.chunk is not None:
        run_chunk(args.model, args.chunk, args.chunks)
        return 0
    f9 = _f9()
    record = _f9_record()
    if not np.array_equal(record["ell"], f9.ELLS.astype(float)):
        raise SystemExit("REFUSED: F9's record is not on F9's multipoles")
    sound = True
    for label, model in MODELS.items():
        parts = [pickle.loads(run_chunk(model, c, args.chunks).read_bytes())
                 for c in range(args.chunks)]
        tr = s24.transfer(model, configuration=s24.RELEASED, ells=f9.ELLS, k_max=f9.K_MAX,
                          chunks=parts)
        power = s24.primordial_power(tr.k, n_s=PLANCK_N_S, amplitude=1.0)
        for frame, values in (("newtonian", tr.values), ("cdm", tr.values_cdm)):
            shape = f9.shape(f9.ELLS, s24._quadrature(tr.ell, tr.k, values, power))
            theirs = record[f"{label.replace(',', ';')}|{frame}"]
            same = np.array_equal(shape, theirs)
            worst = float(np.max(np.abs(shape - theirs) / np.abs(theirs)))
            sound &= same
            print(f"{'PASS' if same else 'FAIL'}  G-26 (o) {model}, {frame}: the interface against "
                  f"F9's record, {'bit for bit' if same else f'differs by up to {worst:.1e}'}")
    return 0 if sound else 1


if __name__ == "__main__":
    raise SystemExit(main())
