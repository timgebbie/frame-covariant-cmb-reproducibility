r"""D55: v1.7.0's seamless control on a ladder in rank, recorded and not gated.

The control compares one order with one order: Step 1's drift and its target are both the
linear step of the same map, so $\ell\sigma$ does not enter, and where the hierarchy route stops
converging is numerical, set by its truncation and grid (sec:v170-construction). Its range is
recorded as the rank to which it is shown converged, on a ladder at $k_T=60$, 120 and 240 with
$k_L=15$ at 60 degrees, ranks near $k_T\eta_0$, on each background. Each rung is D49's scoring
(`diagnostic_d49_the_drift_control.score`) in an environment that resolves $k_T+k_L$:

- **(q)** the drift against its target, through the source's position;
- **(v)** the rows' truncation doubled;
- the rung is **converged** where both are below 1% of the drift's largest, as D49 gates them.

The physical edge, where the map's higher orders matter, is the closed-form comparison's (F13).

USAGE
    python scripts/diagnostic_d55_the_seamless_ladder.py --model LCDM --rung 2 --part 3   one part (run package)
    python scripts/diagnostic_d55_the_seamless_ladder.py                         every rung, then the record
    python scripts/diagnostic_d55_the_seamless_ladder.py --replot                the report from the CSV
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import _backgrounds as bgs  # noqa: E402
import diagnostic_d49_the_drift_control as d49  # noqa: E402
from _fingerprint import source_fingerprint as _digest  # noqa: E402

import numpy as np  # noqa: E402

from functions.spectra import drift_control as dc  # noqa: E402

CSV_REL = ("diagnostics", "d55-the-seamless-ladder.csv")
TXT_REL = ("diagnostics", "d55-the-seamless-ladder-v1.7.0.txt")
#: The ladder, as registered: k_T at 60, 120 and 240, k_L = 15, at 60 degrees.
RUNGS = (60.0, 120.0, 240.0)
K_L = 15.0
ANGLE = 60.0
#: The environment resolves k_T + k_L with this much to spare, as D49's 64 does 60.
SPARE = 4.0
#: Each rung's sky in this many parts, every part a run-package job: the top rung's sky has
#: about 850 rows, and one part of eight keeps a job near 2 GB.
PARTS = (1, 2, 8)
TOLERANCE = d49.TOLERANCE
COLUMNS = ("model", "k_t", "rank", "ell_top", "n_theta", "drift_max", "q_position", "v_rows",
           "negative", "converged")


def _cache() -> Path:
    return Path(os.environ.get("D55_CACHE", Path(tempfile.gettempdir()) / "d55-cache"))


def _cached(model: str, rung: int, part: int, stamp: str) -> Path:
    return _cache() / (f"{bgs.SUFFIX[model] or 'planck'}-rung-{rung}-part-{part}-of-"
                       f"{PARTS[rung]}-{stamp}.npz")


def _pair(rung: int):
    return dc.Pair(k_t=RUNGS[rung], k_l=K_L, angle_deg=ANGLE)


def _environment(model: str, rung: int):
    d49.MODEL = model
    return d49.environment(RUNGS[rung] + K_L + SPARE)


def run_part(model: str, rung: int, part: int) -> Path:
    stamp = _digest(__file__)
    path = _cached(model, rung, part, stamp)
    if not path.exists():
        found = d49.skies(_pair(rung), _environment(model, rung), part=part, parts=PARTS[rung])
        _cache().mkdir(parents=True, exist_ok=True)
        partial = path.with_name(path.name + ".partial.npz")
        np.savez(partial, **found)
        os.replace(partial, path)
    return path


def run_rung(model: str, rung: int) -> dict:
    pieces = []
    for part in range(PARTS[rung]):
        with np.load(run_part(model, rung, part)) as held:
            pieces.append({name: held[name] for name in held.files})
    env = _environment(model, rung)
    eta_0 = float(env.background.eta_0)
    found = d49.assemble(_pair(rung), eta_0, pieces)
    found["rank"] = RUNGS[rung] * eta_0
    return found


def compute() -> list[dict]:
    rows = []
    for model in (bgs.key(c) for c in bgs.CHOICES):
        for rung in range(len(RUNGS)):
            r = run_rung(model, rung)
            r["model"] = model
            r["converged"] = float(r["q_position"] < TOLERANCE and r["v_rows"] < TOLERANCE)
            rows.append(r)
    return rows


def _write_csv(rows: list[dict], stamp: str) -> None:
    with ROOT.joinpath(*CSV_REL).open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"# sources: {stamp}\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        for r in rows:
            w.writerow([r["model"]] + [repr(float(r[c])) for c in COLUMNS[1:]])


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
    return [dict(model=r[0], **{c: float(v) for c, v in zip(COLUMNS[1:], r[1:])})
            for r in table[1:]], here


def report(rows: list[dict], stamp: str) -> int:
    lines: list[str] = []

    def say(text: str = "") -> None:
        print(text)
        lines.append(text)

    say(__doc__.split("USAGE")[0].rstrip())
    say()
    say(f"sources: {stamp}")
    say()
    say("background            k_T   rank   l top    (q)       (v)       twice   converged")
    for r in rows:
        say(f"{bgs.NAME[r['model']]:20s} {r['k_t']:5.0f}  {r['rank']:5.0f}  {r['ell_top']:5.0f}   "
            f"{r['q_position']:.1e}   {r['v_rows']:.1e}   {r['negative']:.2f}    "
            f"{'yes' if r['converged'] else 'NO'}")
    say()
    for model in dict.fromkeys(r["model"] for r in rows):
        mine = [r for r in rows if r["model"] == model]
        shown = [r for r in mine if r["converged"]]
        edge = max((r["rank"] for r in shown), default=0.0)
        first_miss = min((r["rank"] for r in mine if not r["converged"]), default=None)
        say(f"RECORDED  {bgs.NAME[model]}: the control shown converged to rank {edge:.0f}"
            + ("" if first_miss is None else f"; not at rank {first_miss:.0f}")
            + ("" if first_miss is not None else ", every rung of the ladder"))
    controls = all(r["negative"] > 1.0 - TOLERANCE for r in rows)
    say(f"{'PASS' if controls else 'FAIL'}  the negative control, counted twice, misses by the "
        f"drift's size on every rung")
    ROOT.joinpath(*TXT_REL).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return 0 if controls else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", choices=bgs.CHOICES)
    ap.add_argument("--rung", type=int, choices=range(len(RUNGS)))
    ap.add_argument("--part", type=int, default=0)
    ap.add_argument("--replot", action="store_true",
                    help="write the report from the stamped CSV alone")
    args = ap.parse_args()
    if args.rung is not None:
        if args.model is None:
            ap.error("--rung needs --model")
        if not 0 <= args.part < PARTS[args.rung]:
            ap.error(f"rung {args.rung} has parts 0 to {PARTS[args.rung] - 1}")
        run_part(bgs.key(args.model), args.rung, args.part)
        return 0
    if not args.replot:
        _write_csv(compute(), _digest(__file__))
    loaded = _from_csv()
    if loaded is None:
        return 1
    return report(*loaded)


if __name__ == "__main__":
    raise SystemExit(main())
