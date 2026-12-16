"""A digest of the code that produced a cached result. One definition.

**Finding T-129, and it is a defect in the guard rather than in the physics.**

`figure_f9_acoustic_spectrum.py` has carried a `source_fingerprint` since
**T-54**: a cached CSV is stamped with a digest of the code that made it, and
``--replot`` refuses to redraw numbers this tree did not compute. The reasoning
is right and the implementation had a hole. It hashed

    every ``functions.*`` module **actually in `sys.modules`**

which is a property of *the path the process happened to take*, not of the
tree. `functions.spectra.peebles` is imported lazily inside
`build_environment`, so

  * the **compute** path hashes **20** modules, peebles among them;
  * the **replot** path never calls `build_environment`, hashes **19**, and
    **peebles is not in the digest at all**.

Two consequences, and the second is the serious one:

  1. *False invalidation.* The two digests can never agree, so a round trip
     compute-then-replot always fails the guard. F10 hit this the first time it
     was exercised, which is how this was found.
  2. **False validation.** On the reading path the digest is silently blind to
     every lazily-imported module. A change to the recombination history is
     exactly the kind of change that must invalidate a cached spectrum, and on
     the branch that *reads* the cache it was not being looked at. That is the
     hole T-54 exists to close, reopened inside T-54's own instrument.

The repair is not a longer module list. It is that **the digest must be a
property of the tree and not of the run**: a declared set, walked from disk,
identical whichever branch asks for it.

Deliberately conservative, as T-54's was: every `.py` under `functions/`, plus
the calling script. A docstring change invalidates the cache, because bytes
cannot say whether a change was semantic. The cost of a false invalidation is
one rerun; the cost of a false validation is shipping a stale figure under a
CLEAN banner, which is what happened on 2026-10-17.
"""
from __future__ import annotations

import hashlib
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# The walk of `functions/` is defined once, beside the code it names, so a
# stamp and an interface result cannot disagree about which code that is.
from functions.provenance import update_with_package  # noqa: E402


#: The first line of every generated CSV: the digest of the code that wrote it.
STAMP_PREFIX = "# sources: "


def stamp(script: pathlib.Path | str) -> str:
    """The stamp line a generator writes first into its CSV, newline included."""
    return f"{STAMP_PREFIX}{source_fingerprint(script)}\n"


def stamp_of(path: pathlib.Path | str) -> str:
    """The digest a generated file carries in its leading comments, or '' if none."""
    path = pathlib.Path(path)
    if not path.is_file():
        return ""
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if not line.startswith("#"):
                break
            if line.startswith(STAMP_PREFIX.rstrip()):
                return line[len(STAMP_PREFIX.rstrip()):].strip()
    return ""


def data_lines(fh):
    """A generated CSV's lines with the stamp and every comment line dropped."""
    return (line for line in fh if not line.startswith("#"))


def source_fingerprint(script: pathlib.Path | str) -> str:
    """A 16-hex digest of `functions/` plus `script`, independent of the run.

    `script` is the caller's own file --- pass `__file__`. It is included
    because a figure's own assembly is part of what produced its numbers, and
    it must be the **caller's** path: a helper that hashed its own `__file__`
    would stamp every cache in the tree with the same script identity, which
    is the bug one layer down.
    """
    digest = hashlib.sha256()
    update_with_package(digest)
    script = pathlib.Path(script).resolve()
    digest.update(script.name.encode("utf-8"))
    digest.update(script.read_bytes())
    for path in sibling_imports(script):
        digest.update(str(path.relative_to(ROOT).as_posix()).encode("utf-8"))
        digest.update(path.read_bytes())
    return digest.hexdigest()[:16]


def sibling_imports(script: pathlib.Path | str) -> list[pathlib.Path]:
    """The `scripts/` modules `script` imports, transitively, read from the tree.

    **T-211.** D42, D44 and D45 take $r_s$ from `make_model_table.row`, and F9
    takes its first peak from `_peak`: a generator's numbers depend on the
    sibling scripts it imports as surely as on `functions/`, and a stamp of
    `functions/` and the caller alone could not see a change to them. Read
    statically from the source, so the set is the tree's and not the run's
    (T-129).
    """
    import ast

    scripts = ROOT / "scripts"
    start = pathlib.Path(script).resolve()
    seen: dict[str, pathlib.Path] = {}
    stack = [start]
    while stack:
        current = stack.pop()
        try:
            tree = ast.parse(current.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError, OSError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [alias.name.split(".")[0] for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                names = [node.module.split(".")[0]]
            else:
                continue
            for name in names:
                candidate = (scripts / f"{name}.py").resolve()
                if name not in seen and candidate.is_file() and candidate != start:
                    seen[name] = candidate
                    stack.append(candidate)
    return [seen[name] for name in sorted(seen)]
