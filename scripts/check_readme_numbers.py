#!/usr/bin/env python3
r"""The README's quoted numbers against the records they quote, and the comparisons they name.

Every number the README prints from a record is registered in `config/readme-numbers.toml` with
where the record holds it. For each, this gate checks four things:

1. the README row still prints it, once, as registered;
2. the clause around it, between the separators `;` `|` and a sentence's end, still names what
   the record compares (`claims`): **a correct reading attached to a comparison its instrument
   does not make is a defect too** (criterion 5b's figure stood against the two routes to
   $C_\ell$, which agree to the last bit, through four tags);
3. the record still states that comparison in its own words (`comparison`);
4. the record's value, rounded to the significant figures the README prints, is the printed
   number; for an order of magnitude, its power of ten. The README may not print more figures than
   the record holds.

And on every row the register covers, every number in scientific notation is accounted for: a
registered reading, or a limit, a value at a named earlier release, an input, or a reading not yet
registered, each listed. **The register's `pending` list is a ratchet**: the gate passes while
exactly those quotes are stale, so a new stale quote fails, and so does one put right and still
listed.

USAGE
    python scripts/check_readme_numbers.py
"""

from __future__ import annotations

import csv
import io
import math
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "config" / "readme-numbers.toml"
README = ROOT / "README.md"

#: A number as the README prints one: an optional mantissa times a power of ten.
NUMBER = re.compile(r"(?<![\d.])(?:(\d+(?:\.\d+)?)\\times)?10\^\{(-?\d+)\}")
#: Where a clause ends.
SEPARATORS = re.compile(r";|\||\.\s")


def _tokens(line: str) -> list[tuple[int, int, str]]:
    return [(m.start(), m.end(), m.group(0)) for m in NUMBER.finditer(line)]


def _value(printed: str) -> tuple[float, int | None, int]:
    """(value, significant figures or None for a bare power, exponent)."""
    m = NUMBER.fullmatch(printed)
    if not m:
        raise ValueError(f"not a number as the README prints one: {printed!r}")
    mantissa, exponent = m.group(1), int(m.group(2))
    if mantissa is None:
        return 10.0 ** exponent, None, exponent
    figures = len(mantissa.replace(".", "").lstrip("0"))
    return float(mantissa) * 10.0 ** exponent, figures, exponent


def _clause(line: str, start: int, end: int) -> str:
    left = max((m.end() for m in SEPARATORS.finditer(line, 0, start)), default=0)
    right = next((m.start() for m in SEPARATORS.finditer(line, end)), len(line))
    return line[left:right]


def _rows(readme: str, opening: str) -> list[str]:
    return [line for line in readme.split("\n") if line.startswith(opening)]


def _read(entry: dict) -> tuple[float, int]:
    """The record's value for `entry`, and the significant figures the record holds."""
    text = (ROOT / entry["record"]).read_text(encoding="utf-8")
    read = entry["read"]
    if "pattern" in read:
        found = re.findall(read["pattern"], text)
        if not found:
            raise LookupError(f"{entry['record']} has no line matching {read['pattern']!r}")
        if "index" in read:
            picked = [found[int(read["index"])]]
        elif read.get("reduce") == "max":
            picked = [max(found, key=lambda s: abs(float(s)))]
        else:
            if len(found) != 1:
                raise LookupError(f"{entry['record']}: {len(found)} lines match {read['pattern']!r}; "
                                  "name an index or a reduction")
            picked = found
        token = picked[0]
        mantissa = token.lower().split("e")[0].replace("-", "").replace(".", "").lstrip("0")
        return float(token), max(len(mantissa), 1)
    rows = list(csv.DictReader(io.StringIO("\n".join(
        line for line in text.split("\n") if not line.startswith("#")))))
    if "quantity" in read:
        values = [abs(float(r["value"])) for r in rows if r["quantity"] == read["quantity"]]
        if not values:
            raise LookupError(f"{entry['record']} has no quantity {read['quantity']!r}")
        return max(values), 15
    if "columns" in read:
        a, b = read["columns"]
        worst = 0.0
        for r in rows:
            x, y = float(r[a]), float(r[b])
            if y:
                worst = max(worst, abs(x - y) / abs(y))
        return worst, 15
    raise ValueError(f"{entry['id']}: no read I know")


def _agrees(value: float, printed: str, order: bool) -> tuple[bool, str]:
    target, figures, exponent = _value(printed)
    if order or figures is None:
        found = math.floor(math.log10(abs(value))) if value else None
        return found == exponent, f"10^{found}"
    if value == 0.0:
        return target == 0.0, "0"
    power = math.floor(math.log10(abs(value)))
    rounded = round(value / 10.0 ** power, figures - 1) * 10.0 ** power
    return math.isclose(rounded, target, rel_tol=1e-9), f"{value:.{max(figures, 3) - 1}e}"


def check(readme: str | None = None, register: dict | None = None) -> tuple[list[str], list[str], dict]:
    """(problems, stale quote ids, counts). A stale quote is a value that differs; everything else
    that fails is a problem."""
    readme = README.read_text(encoding="utf-8") if readme is None else readme
    register = tomllib.loads(REGISTER.read_text(encoding="utf-8")) if register is None else register
    problems: list[str] = []
    stale: list[str] = []
    accounted: dict[str, list[str]] = {}
    quotes, others = register.get("quote", []), register.get("other", [])
    ids = [q["id"] for q in quotes]
    for dup in {i for i in ids if ids.count(i) > 1}:
        problems.append(f"{dup}: registered twice")

    for q in quotes:
        rows = _rows(readme, q["row"])
        if len(rows) != 1:
            problems.append(f"{q['id']}: {len(rows)} README rows open with {q['row']!r}")
            continue
        line = rows[0]
        hits = [t for t in _tokens(line) if t[2] == q["printed"]]
        accounted.setdefault(q["row"], []).append(q["printed"])
        if len(hits) != 1:
            problems.append(f"{q['id']}: {q['row']} prints {q['printed']} {len(hits)} times, not once")
            continue
        clause = _clause(line, hits[0][0], hits[0][1])
        for phrase in q.get("claims", []):
            if phrase not in clause:
                problems.append(f"{q['id']}: the clause around {q['printed']} does not name "
                                f"{phrase!r}, the comparison its record makes: \"{clause.strip()[:160]}\"")
        record = (ROOT / q["record"]).read_text(encoding="utf-8")
        if q["comparison"] not in record:
            problems.append(f"{q['id']}: {q['record']} no longer states {q['comparison']!r}")
        try:
            value, held = _read(q)
        except (LookupError, ValueError, KeyError) as exc:
            problems.append(f"{q['id']}: {exc}")
            continue
        _, figures, _ = _value(q["printed"])
        if figures is not None and figures > held:
            problems.append(f"{q['id']}: the README prints {figures} figures and "
                            f"{q['record']} holds {held}")
        ok, found = _agrees(value, q["printed"], bool(q["read"].get("order")))
        if not ok:
            stale.append(f"{q['id']}: {q['row']} prints {q['printed']}, {q['record']} reads {found}")

    for o in others:
        accounted.setdefault(o["row"], []).append(o["printed"])
    for row, printed in accounted.items():
        lines = _rows(readme, row)
        if len(lines) != 1:
            continue
        for _, _, token in _tokens(lines[0]):
            if token not in printed:
                problems.append(f"{row}: {token} is neither a registered reading nor listed "
                                "as a limit, an earlier release's value, an input or a reading "
                                "not yet registered")
    counts = {"quotes": len(quotes), "rows": len(accounted),
              "unregistered": sum(o["kind"] == "not yet registered" for o in others)}
    return problems, stale, counts


def judge(readme: str | None = None, register: dict | None = None) -> tuple[list[str], list[str]]:
    """(report lines, problems), the pending list read as a ratchet."""
    register = tomllib.loads(REGISTER.read_text(encoding="utf-8")) if register is None else register
    problems, stale, counts = check(readme, register)
    pending = set(register.get("pending", []))
    stale_ids = {s.split(":", 1)[0] for s in stale}
    lines = [f"{'PENDING' if s.split(':', 1)[0] in pending else 'STALE':8s} {s}" for s in stale]
    for p in sorted(pending - stale_ids):
        problems.append(f"{p}: listed as pending and the README now carries the record's value; "
                        "strike it from `pending`")
    for p in sorted(stale_ids - pending):
        problems.append(f"{p}: the README's quote is not the record's (above)")
    lines.append(f"\n{counts['quotes']} quotes on {counts['rows']} README rows read from their "
                 f"records; {len(stale_ids & pending)} pending for P1-T, {counts['unregistered']} "
                 "numbers on those rows not yet registered.")
    return lines, problems


def main() -> int:
    lines, problems = judge()
    print("\n".join(lines))
    if problems:
        print(f"FAIL  {len(problems)} problem(s):")
        for p in problems:
            print(f"      {p}")
        return 1
    print("PASS  every registered quote is its record's, or listed as pending")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
