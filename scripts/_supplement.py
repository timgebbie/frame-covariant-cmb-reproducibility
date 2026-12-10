#!/usr/bin/env python3
r"""The supplement as LaTeX reads it: its master, the tree its `\input`s make, its text.

**Why this module exists: two recorded defects, each made a check rather than
a prohibition** (P1-T's plan of 9 December, section 4.3). The supplement was
a fragment set once and was folded into one file because fragments drifted.
P1-T's split brings fragments back, under these guards:

* **T-50, the orphan.** `figures-v1.0.0.tex` survived into the v1.2.0 archive
  because nothing read it and nothing said so. In the split, every `.tex`
  under `supplementary-materials/` must be reached from the master, and every
  `\input` must resolve. `scripts/check_release_hygiene.py` fails on either.
* **T-174, the staged set.** The build staged a typed list of directories, the
  document began to `\input` one it did not list, and every build died. The
  build then read its `\input`s from the master, **one file deep**. In the
  split a part inputs nothing the master can see, so the reading here walks
  the whole graph, and the build stages what the walk finds.

**How a path resolves.** The build runs `pdflatex` at the bundle root, so an
`\input` or `\includegraphics` path is read from the root whichever file names
it. This is what LaTeX does, and what the generated tables and figures already
assume (`\input{tables/...}`, `figures/...`). A piece's `\input` is *not*
relative to the piece's folder.

**What counts.** A line's text after an unescaped `%` is a comment, and LaTeX
does not read it, so neither does this. `\input` and `\include` name `.tex`
files, tried with `.tex` first as LaTeX tries them; `\includegraphics` names
figures. A file is read once, at its first `\input`, which is the order the
document reads it in.

**The text.** `supplement_text` gives the document as one string: each prose
piece inlined where it is `\input`, generated assets (`tables/`, `tikz/`) left
as the `\input` lines they are. Before the split that is the single file,
byte for byte, so every reader of it reads the same thing on either side of
the move.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from _versions import supplement_source

#: Where prose lives. A `.tex` here is part of the document or an orphan.
PROSE_DIR = "supplementary-materials"

#: What `scripts/make_figure_pages.py` once wrote and nothing reads. Refused by
#: name in the hygiene gate's supplement set, so it is not counted twice here.
_RETIRED = re.compile(r"figures-v[0-9]+\.[0-9]+\.[0-9]+\.tex")

_TEX_REF = re.compile(r"\\(?:input|include)\{([^}]+)\}")
_GRAPHICS_REF = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")
_COMMENT = re.compile(r"(?<!\\)%")
_GRAPHICS_SUFFIXES = (".pdf", ".png", ".jpg", ".jpeg")


@dataclass(frozen=True)
class Tree:
    r"""What the document reads, found by walking it from the master."""

    master: Path
    #: Every `.tex` the document reads, the master first, in reading order.
    tex: tuple[Path, ...]
    #: Every figure the document draws, in the order it draws them.
    graphics: tuple[Path, ...]
    #: `(file, path)` for every `\input` or figure that resolves to nothing,
    #: and for every `\input` of a file already being read (a cycle).
    unresolved: tuple[tuple[str, str], ...]
    #: `(file, piece)` for every prose piece `\input` by a piece other than the
    #: master. P1-T's seam rule: only the master inputs prose (section 4.2).
    nested_prose: tuple[tuple[str, str], ...]


def _live(line: str) -> str:
    """The part of `line` LaTeX reads: everything before an unescaped `%`."""
    found = _COMMENT.search(line)
    return line if found is None else line[:found.start()]


def _rel(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def resolve_tex(root: Path, ref: str) -> Path | None:
    r"""The file `\input{ref}` reads, from the bundle root, or None."""
    name = ref.strip()
    tries = [name] if name.endswith(".tex") else [name + ".tex", name]
    for candidate in tries:
        path = root / PurePosixPath(candidate)
        if path.is_file():
            return path
    return None


def resolve_graphics(root: Path, ref: str) -> Path | None:
    r"""The file `\includegraphics{ref}` draws, from the bundle root, or None."""
    name = ref.strip()
    tries = [name] if PurePosixPath(name).suffix else [name + s for s in _GRAPHICS_SUFFIXES]
    for candidate in tries:
        path = root / PurePosixPath(candidate)
        if path.is_file():
            return path
    return None


def is_prose(root: Path, path: Path) -> bool:
    """Whether `path` is a prose piece: a `.tex` under `supplementary-materials/`."""
    rel = PurePosixPath(_rel(root, path))
    return path.suffix == ".tex" and rel.parts[:1] == (PROSE_DIR,)


def read_tree(root: Path, master: Path | None = None) -> Tree:
    r"""Walk the document from `master` (the live supplement's by default)."""
    master = master if master is not None else supplement_source(root)
    tex: list[Path] = []
    graphics: list[Path] = []
    unresolved: list[tuple[str, str]] = []
    nested: list[tuple[str, str]] = []

    def walk(path: Path, stack: tuple[Path, ...]) -> None:
        tex.append(path)
        for line in path.read_text(encoding="utf-8").splitlines():
            live = _live(line)
            for kind, found in sorted(
                    [("tex", m) for m in _TEX_REF.finditer(live)]
                    + [("graphics", m) for m in _GRAPHICS_REF.finditer(live)],
                    key=lambda item: item[1].start()):
                ref = found.group(1)
                if kind == "graphics":
                    target = resolve_graphics(root, ref)
                    if target is None:
                        unresolved.append((_rel(root, path), ref))
                    elif target not in graphics:
                        graphics.append(target)
                    continue
                target = resolve_tex(root, ref)
                if target is None:
                    unresolved.append((_rel(root, path), ref))
                elif target in stack:
                    unresolved.append((_rel(root, path), f"{ref} (a cycle)"))
                else:
                    if path != master and is_prose(root, target):
                        nested.append((_rel(root, path), _rel(root, target)))
                    if target not in tex:
                        walk(target, stack + (target,))

    if master.is_file():
        walk(master, (master,))
    return Tree(master, tuple(tex), tuple(graphics), tuple(unresolved), tuple(nested))


def orphans(root: Path, tree: Tree | None = None) -> list[Path]:
    """Every prose `.tex` the document does not read (T-50)."""
    tree = tree if tree is not None else read_tree(root)
    reached = set(tree.tex)
    prose = root / PROSE_DIR
    if not prose.is_dir():
        return []
    return sorted(
        (p for p in prose.rglob("*.tex")
         if p not in reached and not _RETIRED.fullmatch(p.name)),
        key=lambda p: _rel(root, p))


def supplement_text(root: Path, master: Path | None = None) -> str:
    r"""The document as one text: prose pieces inlined, generated assets left as lines.

    Before the split this is the single file's text, byte for byte.
    """
    master = master if master is not None else supplement_source(root)

    def expand(path: Path, stack: tuple[Path, ...]) -> str:
        out: list[str] = []
        for line in path.read_text(encoding="utf-8").splitlines(keepends=True):
            live = _live(line)
            pieces = []
            for found in _TEX_REF.finditer(live):
                target = resolve_tex(root, found.group(1))
                if target is not None and is_prose(root, target) and target not in stack:
                    pieces.append((found.start(), found.end(), target))
            if not pieces:
                out.append(line)
                continue
            last = 0
            for start, end, target in pieces:
                out.append(line[last:start])
                out.append(expand(target, stack + (target,)))
                last = end
            out.append(line[last:])
        return "".join(out)

    return expand(master, (master,))


__all__ = [
    "PROSE_DIR",
    "Tree",
    "is_prose",
    "orphans",
    "read_tree",
    "resolve_graphics",
    "resolve_tex",
    "supplement_text",
]
