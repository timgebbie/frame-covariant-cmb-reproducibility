#!/usr/bin/env python3
r"""Refuse to ship a file nothing in this bundle can read or regenerate.

    python scripts/check_release_hygiene.py

**Finding T-50.** The v1.2.0 release archive shipped 198 files. The tree it was
cut from should have held 195. The three extra files were:

* `SUPPLEMENTARY-MATERIAL-v1.0.0.tex`, restored to satisfy **S36** by a
  PowerShell redirection, which writes **UTF-16LE with a BOM**. 51,622 bytes
  for ~25.8 kB of text. No LaTeX in the bundle can compile it and no `grep` in
  the bundle can read it.
* `supplementary-materials/figures-v1.0.0.tex`, **byte-identical** to
  `figures-v1.2.0.tex` --- v1.2.0 content under a v1.0.0 name, which is the
  **T-16** class in a generated artefact.
* `supplementary-materials/supplement-v1.0.0.pdf`, a rendering left behind when
  the build was repointed at the v1.2.0 source.

**Every gate passed over all three**, and the reason the first one got through
is worth stating because it is a defect in a gate rather than in a file.
`check_portability.py` tests for mixed line endings by counting ``b"\r\n"``
against ``b"\n"``. In UTF-16LE a CRLF is ``0D 00 0A 00``: the two bytes are
never adjacent, so the CRLF count is **zero** and the file presents as
uniformly LF. *A byte-level gate that assumes one byte per character cannot see
a wide encoding at all.* The rest of that script's checks are `.py`-only, so
nothing else looked.

Four checks here, and the first of them closes that hole:

1. **Every text file decodes as UTF-8 and contains no NUL byte.** This catches
   UTF-16 and UTF-32 with or without a BOM, and any binary that arrives under a
   text suffix. It is the encoding a reader on another machine will assume.
2. **The supplement's generated artefacts name the source the build is pointed
   at, and no other version.** Under **S36** the frozen artefact is the `.tex`
   and previous ones are kept; the *build outputs* are not, because the PDF of
   record for an earlier release is its release asset and archived DOI. So
   there is exactly one live rendering and one live figure-page include, and
   `scripts/_versions.py` says which.
3. **No consumer hardcodes a supplement filename.** The three artefacts' names
   were written literally into five files, which is why repointing the build
   left two of them behind. `scripts/_versions.py` derives all three from the
   README header; this refuses a string literal that goes around it.
4. **Every released caller of `build_environment` names its line-of-sight
   weight.** Added for **T-57**, where a field's documentation said one default
   and the code said the other, and eight figures and diagnostics ran for
   eleven days under the weighting approximation **A-2** says this bundle
   departs from. *The other three checks compare a file to a rule; this one
   compares a decision to its implementation*, which is the class of defect
   that had no instrument at all.

**What this deliberately does not check, and why.** An earlier draft also
refused any two bundle files that are byte-identical under different version
labels. It would have caught `figures-v1.0.0.tex` --- but check 2 already does,
exactly, and the duplicate rule needs three exemptions to be true: a supplement
source copied forward to open a release line is identical to its predecessor
until the work diverges, and a figure whose data did not move across a release
is legitimately redrawn to the same bytes. **A rule that needs carve-outs to be
true is a rule nobody will trust the next time it fires.** Two exact checks are
worth more than three approximate ones.
"""

from __future__ import annotations

import ast
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _bundle_files import BINARY_SUFFIXES, bundle_files, inside, nested_trees  # noqa: E402
from _supplement import orphans, read_tree, supplement_text  # noqa: E402
from make_manifests import is_immutable  # noqa: E402
from _versions import (  # noqa: E402
    is_root_rendering,
    released_version,
    split_layout,
    supplement_figures,
    supplement_pdf,
    supplement_source,
    supplement_version,
    tree_version,
)

ROOT = Path(__file__).resolve().parents[1]

#: String literals that go around `_versions.py`. Scoped to exactly the three
#: supplement artefacts: `tables/equations-v1.0.0.tex` and its siblings keep
#: their suffixes under S36's *introduced-in* rule and are not this gate's
#: business.
HARDCODED = re.compile(
    r"(?:SUPPLEMENTARY-MATERIAL|supplement|figures)-v\d+\.\d+\.\d+")

#: The one module allowed to spell a supplement filename, plus this gate.
NAMING_AUTHORITY = frozenset({"scripts/_versions.py", "scripts/check_release_hygiene.py"})


def check_encoding(failures: list[str]) -> int:
    """Every text file decodes as UTF-8, and no text file contains a NUL."""
    checked = 0
    for path in bundle_files(ROOT):
        if path.suffix in BINARY_SUFFIXES:
            continue
        checked += 1
        raw = path.read_bytes()
        rel = path.relative_to(ROOT).as_posix()
        if b"\x00" in raw:
            if raw[:4] in (b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff"):
                width = "UTF-32"
            elif raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
                width = "UTF-16"
            elif raw[1::2].count(0) * 2 >= len(raw) - 1 or raw[::2].count(0) * 2 >= len(raw) - 1:
                width = "UTF-16, no BOM"
            else:
                width = "unknown encoding"
            failures.append(
                f"{rel}: contains NUL bytes ({width} encoded, {len(raw)} bytes). "
                "Nothing in this bundle reads it, and the mixed-line-ending "
                "check cannot see it --- T-50. Re-save as UTF-8: on Windows "
                "PowerShell, `Out-File -Encoding utf8` or `git show` piped "
                "through `Set-Content -Encoding utf8`, never a bare `>`.")
            continue
        try:
            raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            failures.append(f"{rel}: not valid UTF-8 at byte {exc.start} ({exc.reason})")
    return checked


def check_supplement_set(failures: list[str]) -> str:
    """Exactly one live rendering and one live figure include, named for the source."""
    live = supplement_version(ROOT)
    source = supplement_source(ROOT)

    if not source.exists():
        failures.append(
            f"{source.relative_to(ROOT).as_posix()}: the README's `Supplement:` "
            f"line declares edition v{live} and the file it names does not "
            "exist. That line and the `Version:` header are separate "
            "statements -- the supplement edition and the computational "
            "release advance independently -- so correct whichever of the two "
            "is wrong rather than assuming they must agree.")

    directory = ROOT / "supplementary-materials"
    # **And every edition's rendering at the root** (the split layout's
    # place for it): one live rendering in the tree, in whichever place the
    # layout puts it, and none left in the other.
    # **Every PDF here, not a stem-matched subset.** The glob used to be
    # `supplement-v*.pdf`, which stopped matching anything the day the build
    # output took the `SUPPLEMENTARY-MATERIAL-` stem: a gate that can only see
    # the old name cannot refuse a stale file under the new one. Listing the
    # whole directory and refusing all but the expected file is the form that
    # survives a rename, and it is the same argument the grid register and the
    # frame registry make.
    for found in renderings():
        if found != supplement_pdf(ROOT):
            failures.append(
                f"{found.relative_to(ROOT).as_posix()}: a build output left "
                f"behind when the build was repointed at v{live}. The "
                "rendering of record for an earlier edition is its release "
                "asset and archived DOI, not a stale file in this tree. "
                "Remove it.")

    # **The fragment set is retired and the gate says so rather than tracking
    # a live name.** From v1.3.14 the supplement is one file carrying its
    # figure pages inline, so *any* `figures-v*.tex` is an output of a
    # generator pointed at a document that no longer inputs it --- which is
    # how `figures-v1.3.0.tex` entered the archive on 2026-10-26 and then made
    # the supplement's own PDF read as stale against a source it does not have.
    for found in sorted(directory.glob("figures-v*.tex")):
        failures.append(
            f"{found.relative_to(ROOT).as_posix()}: the supplement has carried "
            "its figure pages inline since v1.3.14 and inputs no fragment set, "
            "so this is written by a generator nothing reads. Remove the file "
            "and the step in `run_all.py` that writes it.")
    return f"      supplement set is v{live}, and only v{live}."


def check_no_hardcoded_names(failures: list[str]) -> int:
    """No `.py` file but `_versions.py` may spell a supplement artefact's name.

    A docstring that *mentions* a filename is prose and is fine --- this walks
    the AST and looks only at string literals that are not the docstring of a
    module, class or function, which is the same instrument
    `scripts/make_grid_register.py` uses to find discretisations.
    """
    scanned = 0
    for path in sorted(bundle_files(ROOT)):
        rel = path.relative_to(ROOT).as_posix()
        if path.suffix != ".py" or rel in NAMING_AUTHORITY:
            continue
        # **A frozen edition is not read --- 15 December 2026.** The rule is
        # about this bundle's own code naming its live supplement. A frozen
        # source under `source/source-vX.Y.Z/` is the paper as submitted,
        # recorded once in the immutable manifest and never edited, so a
        # literal in it is history and cannot be repointed. v1.2.5's
        # `independent_checks_v1.2.5.py` writes the paper's own
        # `CMBR-figures-v1.2.5.tex`, which the pattern took for a supplement
        # include, and `main` failed this gate from the day it was added.
        if is_immutable(rel):
            continue
        scanned += 1
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
        except (UnicodeDecodeError, SyntaxError, ValueError):
            # `check_encoding` has already reported this file, and a gate that
            # dies on the defect it is meant to name reports nothing at all.
            # **A gate must survive its own subject matter** --- the UTF-16
            # file of T-50 raised `SyntaxError: source code string cannot
            # contain null bytes` out of `ast.parse` and took the whole run's
            # output with it.
            continue
        docstrings = {
            id(node.body[0].value)
            for node in ast.walk(tree)
            if isinstance(node, (ast.Module, ast.ClassDef,
                                 ast.FunctionDef, ast.AsyncFunctionDef))
            and node.body
            and isinstance(node.body[0], ast.Expr)
            and isinstance(node.body[0].value, ast.Constant)
            and isinstance(node.body[0].value.value, str)
        }
        for node in ast.walk(tree):
            if (isinstance(node, ast.Constant) and isinstance(node.value, str)
                    and id(node) not in docstrings
                    and HARDCODED.search(node.value)):
                failures.append(
                    f"{rel}:{node.lineno}: spells a supplement filename as a "
                    "string literal. Import it from `scripts/_versions.py` "
                    "instead --- six copies of this name is why the v1.2.0 "
                    "archive carried two stale ones (T-50).")
    return scanned


def check_weight_is_stated(failures: list[str]) -> int:
    r"""Every released caller of `build_environment` names its line-of-sight weight.

    **Finding T-57.** Approximation **A-1** records the governance rule in
    words --- *"Both weightings implemented; the caller states which"* --- and
    for eleven days no caller stated it. `TwoFrameEnvironment`'s own field
    documentation said *"`"opacity"` is therefore the default"* while the line
    under it read ``= "printed"``, so all eight released callers silently took
    $\mathcal V=\kappa'e^{-\kappa}$: the weighting **A-2** says this bundle
    departs from, and under which the rank-one Doppler sector is 100.5% of the
    transfer at every $2\le\ell\le100$ and there is no Sachs--Wolfe plateau.

    **The gap was between prose and a default, so no gate could see it.** The
    manifests hash content, `check_portability` reads bytes, the regression
    suite compares a route against itself, and criterion 5b holds the weight
    *fixed on both sides* and therefore cannot see which one it fixed. Nothing
    in the bundle compared a decision to its implementation, because a decision
    recorded only in English is not comparable to anything.

    This is the smallest instrument that would have caught it: make the
    argument appear at the call site, where a reader of F9 can see which
    approximation F9 ran under without opening `two_frame.py`. It is the same
    move as `Weighting` having no default in `pipeline.run` and `weight` having
    none in `integral_solution`, applied to the one entry point that was
    written after those and did not inherit the habit.
    """
    stated = 0
    for path in sorted(bundle_files(ROOT)):
        rel = path.relative_to(ROOT).as_posix()
        if path.suffix != ".py" or not rel.startswith("scripts/"):
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
        except (UnicodeDecodeError, SyntaxError, ValueError):
            continue        # already reported by `check_encoding`
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            name = (func.id if isinstance(func, ast.Name)
                    else func.attr if isinstance(func, ast.Attribute) else None)
            if name != "build_environment":
                continue
            # v1.5.0: where the one start is named, A-5 or the held pair is
            # named beside it, so a figure says which photons it reads.
            one_start = any(kw.arg == "acoustic_start"
                            and isinstance(kw.value, ast.Constant)
                            and kw.value.value == "radiation era"
                            for kw in node.keywords)
            if one_start and not any(kw.arg in ("transition", None)
                                     for kw in node.keywords):
                failures.append(
                    f"{rel}:{node.lineno}: builds the one start without naming "
                    "transition, so it does not say whether its photons are "
                    "the held pair or carried through the transition (A-5). "
                    "Pass transition='a5' or ='held' deliberately.")
            if any(kw.arg == "line_of_sight_weight" for kw in node.keywords):
                stated += 1
                continue
            failures.append(
                f"{rel}:{node.lineno}: calls build_environment without naming "
                "line_of_sight_weight, so it takes the default and the figure "
                "does not say which approximation it ran under. A-1 requires "
                "the caller to state it; T-57 is what happened when nothing "
                "enforced that. Pass line_of_sight_weight='opacity' (e^-kappa, "
                "as (98) prints it and A-2 adopts) or ='printed' (V, as (178) "
                "prints it) deliberately.")
    return stated


def check_one_diffusion_factor(failures: list[str]) -> str:
    r"""No script computes the diffusion factor from `damping_k` itself.

    **v1.5.0, A-5.** The factor $e^{-(k/k_D)^2}$ is a property of the path:
    the held pair carries it, and under A-5 the hierarchy diffuses the photons
    itself, so the factor is 1 and a second one counts the diffusion twice
    (`sec:a5-construction`). `two_frame.diffusion_factor` is its one
    definition. Ten diagnostics wrote the exponential out at the call site,
    right on the held path they run on and wrong the day one is pointed at an
    A-5 environment: a second copy of a physics choice, T-125's shape.
    """
    copies = 0
    for path in sorted(bundle_files(ROOT)):
        rel = path.relative_to(ROOT).as_posix()
        if path.suffix != ".py" or not rel.startswith("scripts/"):
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
        except (UnicodeDecodeError, SyntaxError, ValueError):
            continue        # already reported by `check_encoding`
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "exp"):
                continue
            if any(isinstance(inner, ast.Attribute) and inner.attr == "damping_k"
                   for arg in node.args for inner in ast.walk(arg)):
                copies += 1
                failures.append(
                    f"{rel}:{node.lineno}: computes exp(-(k/k_D)^2) from "
                    "damping_k itself. The factor belongs to the path, and under "
                    "A-5 it is 1: call two_frame.diffusion_factor(k, env), its "
                    "one definition.")
    return ("      the diffusion factor has one definition, "
            "two_frame.diffusion_factor; no script writes its own.")


#: **Parameters whose correct value depends on which `Background` is in play.**
#:
#: P1-T's greppable form of **S43**, and the rule it enforces: *such a
#: parameter has no default, or its default is declared here with the finding
#: that made it necessary.* Three instances found it the hard way --- the
#: line-of-sight weight (**T-57/T-58**), `transfer_gamma`/`hubble_h` carried
#: from *Annals II* standard-CDM onto `PLANCK_MODEL`, and `_thomson_scale`'s
#: missing `h` (**T-108**) --- so this closes the class instead of patching
#: the third, which is what the grid register did for grids.
MODEL_DEPENDENT: dict[str, str] = {
    "hubble_h": "T-108 / P1-T 3.6 --- 0.5 is Annals II standard-CDM and it "
                "also enters the k->Mpc conversion. OPEN: unwired on PLANCK.",
    "transfer_gamma": "P1-T 3.6 --- ANNALS_II_GAMMA = 0.48 against Omega_0 h "
                      "= 0.21 on PLANCK. OPEN: shape_parameter() is written "
                      "and unwired.",
    "h": "T-108 --- RecombinationHistory.build defaulted 0.674 on every "
         "background; RECOMBINATION_H now selects and every caller names it.",
    "omega_b_h2": "the baryon density is named at every call site by the "
                  "figure and diagnostic scripts; the default is the Planck "
                  "value and is declared.",
}


def check_model_dependent_defaults(failures: list[str]) -> str:
    """A model-dependent default is declared, or it is a silent inheritance.

    **The gate counted call sites that named their *weight* and not those that
    named their *h*** --- narrower than the rule it enforced, which is how
    T-108 passed four releases. This counts the parameters instead.
    """
    import ast

    seen: list[str] = []
    for path in sorted((ROOT / "functions").rglob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError as exc:                       # pragma: no cover
            failures.append(f"{path.relative_to(ROOT)}: unparseable ({exc})")
            continue
        except UnicodeDecodeError:
            # **Not this check's business, and it must not crash here.**
            # `check_encoding` is what reports a file that is not UTF-8, and
            # it cannot report anything if this walk raises first. The
            # negative control `test_a_utf16_source_is_refused` caught
            # exactly that, which is what a negative control is for.
            continue
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            args = node.args
            pairs = list(zip(args.args[-len(args.defaults):], args.defaults)) \
                if args.defaults else []
            pairs += [(a, d) for a, d in zip(args.kwonlyargs, args.kw_defaults)
                      if d is not None]
            for arg, default in pairs:
                if arg.arg not in MODEL_DEPENDENT:
                    continue
                if isinstance(default, ast.Constant) and default.value is None:
                    continue
                seen.append(f"{path.relative_to(ROOT).as_posix()}:{node.lineno} "
                            f"{node.name}({arg.arg}=...)")
    undeclared = [s for s in seen
                  if not any(k in s for k in MODEL_DEPENDENT)]
    if undeclared:                                       # pragma: no cover
        failures.extend(f"{s}: model-dependent default with no entry in "
                        "MODEL_DEPENDENT" for s in undeclared)
    # **And count the call sites that inherit, which is what T-115 found.**
    # Counting the declarations alone says the defaults are documented; it
    # does not say who is silently taking them. 26 of 31 were, including
    # every frame artefact.
    import re as _re
    inheriting = 0
    total = 0
    for path in bundle_files(ROOT):
        if path.suffix != ".py":
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError):
            continue
        for node in ast.walk(tree):
            fn = getattr(node, "func", None)
            name = getattr(fn, "id", getattr(fn, "attr", "")) if fn else ""
            if isinstance(node, ast.Call) and name == "build_environment":
                total += 1
                kw = {k.arg for k in node.keywords}
                if not {"transfer_gamma", "hubble_h"} <= kw:
                    inheriting += 1
    return (f"      {len(seen)} model-dependent defaults declared; "
            f"{total - inheriting}/{total} build_environment call sites name "
            f"both Gamma and h (T-115).")


def check_no_build_artefacts(failures: list[str]) -> str:
    """A build artefact in the tree is a file nothing generates and nothing reads."""
    bad_suffix = {".log", ".err", ".aux", ".out", ".toc", ".fls", ".fdb_latexmk",
                  ".synctex.gz", ".bbl", ".blg"}
    copies = nested_trees(ROOT)
    found = [p.relative_to(ROOT).as_posix()
             for p in ROOT.rglob("*")
             if p.is_file() and p.suffix in bad_suffix
             and ".git" not in p.parts and "dist" not in p.parts
             and not inside(PurePosixPath(p.relative_to(ROOT).as_posix()), copies)]
    if found:
        failures.append("build artefacts in the tree, which no generator "
                        "produces and no gate reads: " + ", ".join(sorted(found)))
    return f"      no build artefacts in the tree ({len(bad_suffix)} suffixes checked)."


def check_generated_artefacts_are_current(failures: list[str]) -> str:
    """**A generated file is current, or it is transcribed.**

    `docs/THEORY-AUDIT.md` is headed *"Generated, not transcribed"* and sat
    five days and one instrument behind its own instruments, publishing a
    refuted conclusion as normative record. The generator printed to stdout
    and the file existed only by a redirection somebody had to remember.
    It writes its own file now, and this checks that somebody ran it.
    """
    audit = ROOT / "docs" / "THEORY-AUDIT.md"
    if not audit.exists():
        failures.append("docs/THEORY-AUDIT.md is missing; run "
                        "tests/frame/gen_theory_audit.py")
        return "      theory audit: ABSENT"
    text = audit.read_text(encoding="utf-8")
    instruments = len(sorted((ROOT / "tests" / "frame").glob("c[0-9]*.py")))
    named = text.count("*Instrument: `tests/frame/c")
    if named != instruments:
        failures.append(
            f"docs/THEORY-AUDIT.md reports {named} instruments and "
            f"tests/frame/ holds {instruments}. It is generated: run "
            "tests/frame/gen_theory_audit.py.")
    return f"      theory audit covers {named}/{instruments} instruments."


def renderings() -> list[Path]:
    """Every supplement rendering in the tree: under `supplementary-materials/`,
    and every edition's PDF at the root."""
    found = set((ROOT / "supplementary-materials").glob("*.pdf"))
    found |= {p for p in ROOT.glob("*.pdf") if is_root_rendering(p.name)}
    return sorted(found)


def check_supplement_tree(failures: list[str]) -> str:
    r"""**The split's guards: no orphan, no dead `\input`, prose input by the
    master only** (P1-T's plan of 9 December, section 4.3).

    * **An orphan fails (T-50).** A `.tex` under `supplementary-materials/`
      that the document never reads is the shape `figures-v1.0.0.tex` had
      when it rode into the v1.2.0 archive.
    * **A dead `\input` fails (T-174).** The build would die on it three passes
      in; here it is named, with the file that names it.
    * **Only the master inputs prose.** The seam rule of Part I, carried over
      as a rule about files (section 4.2): a piece inputs generated assets and
      nothing else, so the document's order is read in one place.

    Before the split the master is the one root `.tex` and inputs only
    generated assets, so the three hold trivially; they are here before the
    move so that the move is gated by them.
    """
    master = supplement_source(ROOT)
    tree = read_tree(ROOT, master)
    for where, ref in tree.unresolved:
        failures.append(
            f"{where}: \\input or figure `{ref}` resolves to nothing from the "
            "bundle root, where the build runs pdflatex (T-174).")
    for where, piece in tree.nested_prose:
        failures.append(
            f"{where}: inputs the prose piece {piece}. Only the master inputs "
            "prose; a piece inputs generated assets and nothing else (P1-T's "
            "plan, section 4.2).")
    for stray in orphans(ROOT, tree):
        failures.append(
            f"{stray.relative_to(ROOT).as_posix()}: under supplementary-materials/ "
            "and read by nothing the master reaches. An unread fragment is how "
            "a stale file entered a released archive (T-50); input it from "
            "the master, or remove it.")
    layout = "split" if split_layout(ROOT) else "single-file"
    return (f"      supplement tree ({layout}): {len(tree.tex)} .tex and "
            f"{len(tree.graphics)} figures from {master.relative_to(ROOT).as_posix()}; "
            "every reference resolves, and no fragment is unread.")


def document_inputs(master: Path) -> list[Path]:
    r"""What the document reads: the master, its `\input`s and the figures it
    draws, read from the master itself.

    **The sources are what the document inputs, read from the document ---
    corrected 2026-10-26.** This used to be every `.tex` under `tables/` and
    `supplementary-materials/` plus the master; since v1.3.14 the supplement is
    one file that inputs the tables and nothing else, and a directory listing
    gave it a false dependency on `figures-v1.3.0.tex`, which nothing reads.
    **The figures were missing from it --- 2026-11-11.** A regenerated
    `\includegraphics` file changes what the PDF shows as surely as an edited
    table does, and the v1.3.0 release rebuilt the PDF by hand for exactly
    that reason.

    **The whole document, not its first file --- the split's guard.** It read
    the master's own `\input`s and figures, one file deep, which is all a
    single-file supplement has. In the split a part's inputs are not in the
    master, so the document is walked as LaTeX reads it
    (`scripts/_supplement.py`); on the single file the two readings agree.
    """
    if not master.is_file():
        return []
    tree = read_tree(ROOT, master)
    return list(tree.tex) + [g for g in tree.graphics if g not in tree.tex]


def _git(root: Path, *args: str) -> subprocess.CompletedProcess | None:
    try:
        return subprocess.run(["git", "-C", str(root), *args],
                              capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None


def _committed_clean(root: Path, rel: str) -> bool:
    """Tracked, and identical in the working tree to what HEAD records."""
    status = _git(root, "status", "--porcelain", "--", rel)
    tracked = _git(root, "ls-files", "--error-unmatch", "--", rel)
    return bool(status and tracked and status.returncode == 0
                and not status.stdout.strip() and tracked.returncode == 0)


def stale_inputs(root: Path, pdf: Path,
                 sources: list[Path]) -> tuple[list[Path], int, int]:
    r"""The inputs *pdf* was not built from, and how each verdict was reached.

    **Contents, not clocks, wherever git can speak for both files --- review
    of 3 November.** The question is whether an input has moved since the
    PDF was built, and git answers it exactly: the input's blob at the commit
    that last touched the PDF against its blob at `HEAD`. Equal means the PDF
    was built from what the tree now holds. **No time enters.** The commit
    clock this replaced (T-182) records when a commit was *made*, not when it
    reached `main`, so a branch made before the PDF's rebuild and merged after
    it carried a newer input past a clock that called it older; and the mtime
    pre-filter in front of it consulted the verdict on whatever subset of the
    inputs a clone happened to stamp later. The same rule settles T-183's case,
    a byte-identical restore, without a special branch: the blobs are equal.

    **mtime is the whole answer where git cannot speak**: an input or a PDF
    edited and not yet committed, or untracked. An uncommitted edit is the
    recurrence this gate was built for, and its own clock is the only witness.

    An input that did not exist at the PDF's commit has moved by definition;
    so has a renamed one, which moves the master that names it.
    Returns `(stale, judged_by_git, judged_by_clock)`.
    """
    pdf_rel = pdf.relative_to(root).as_posix()
    c_pdf = None
    if _committed_clean(root, pdf_rel):
        r = _git(root, "log", "-1", "--format=%H", "--", pdf_rel)
        c_pdf = (r.stdout.strip() or None) if r and r.returncode == 0 else None
    stale: list[Path] = []
    by_git = by_clock = 0
    for src in sources:
        rel = src.relative_to(root).as_posix()
        if c_pdf is not None and _committed_clean(root, rel):
            by_git += 1
            then = _git(root, "rev-parse", "--verify", "--quiet", f"{c_pdf}:{rel}")
            now = _git(root, "rev-parse", "--verify", "--quiet", f"HEAD:{rel}")
            same = (then is not None and now is not None and then.returncode == 0
                    and now.returncode == 0 and then.stdout.strip()
                    and then.stdout.strip() == now.stdout.strip())
            if not same:
                stale.append(src)
        else:
            by_clock += 1
            if src.stat().st_mtime > pdf.stat().st_mtime:
                stale.append(src)
    return stale, by_git, by_clock


def check_built_artefacts_are_not_stale(failures: list[str]) -> str:
    r"""**A built artefact older than its source is a label pointing at the past.**

    **Fourth recurrence, and Coordination's one interrupt.** The supplement
    PDF has repeatedly been older than the `.tex` it comes from --- 13.1 hours
    at the last measurement --- so the published document and its source said
    different things, and the PDF is what a colleague downloads. The same
    applies to the manifests: a manifest older than a file it hashes is not a
    manifest, it is a record of a tree that no longer exists.

    Why mtimes and not hashes. A hash check says the content differs; an mtime
    check says **which way round**, and that is the question here. A PDF newer
    than its source may be stale in a way nothing can detect; a PDF *older*
    than its source is stale by construction and is the recurrence being
    stopped. `make_manifests.py --check` already owns the content comparison.

    **And why the commit clock rather than mtime alone --- T-182.** `git
    clone` writes every file at one instant, so in a fresh clone the mtime
    ordering is a coin flip and this check reported a false release-blocker on
    `main` for as long as anyone ran it from a clone. mtime stays the
    pre-filter, and stays the whole answer for a source that is modified or
    untracked, which is the case the check was built for. Where git can speak
    about both files it is the verdict. See the note at the loop.
    """
    notes, pdfs = [], renderings()
    #: **The sources are what the document `\input`s, read from the document
    #: --- corrected 2026-10-26 by P1-B.**
    #:
    #: This used to be *every* `.tex` under `tables/` and
    #: `supplementary-materials/` plus the master, on the reasoning that a
    #: regenerated table is an input as much as the master is. True while the
    #: supplement was a fragment set; **false since v1.3.14**, when it became
    #: one consolidated file that inputs the tables and nothing else.
    #:
    #: The cost was a false dependency. `supplementary-materials/figures-v1.3.0.tex`
    #: is written by `scripts/make_figure_pages.py` and inputted by nothing,
    #: so regenerating it made the supplement's PDF report as **1.1 h stale
    #: against a source it does not have** --- a release-blocking failure
    #: pointing at a file that could not have changed the document. Worse, a
    #: *test* regenerates it, so the gate and the suite were refuting each
    #: other on every run.
    #:
    #: Parsing the master's own `\input{...}` lines makes the dependency set
    #: the document's rather than the directory's, which is the same argument
    #: the grid register makes about discretisations: read the fact from the
    #: thing that states it.
    master = supplement_source(ROOT)
    sources = document_inputs(master)
    for pdf in pdfs:
        stale, by_git, by_clock = stale_inputs(ROOT, pdf, sources)
        newer = sorted(s.relative_to(ROOT).as_posix() for s in stale)
        if newer:
            failures.append(
                f"{pdf.relative_to(ROOT).as_posix()} was not built from "
                f"{len(newer)} of its {len(sources)} inputs as they stand "
                f"({', '.join(newer[:3])}{'…' if len(newer) > 3 else ''}). "
                f"Run scripts/build_supplement.py.")
        else:
            notes.append(f"{pdf.name} is the build of all {len(sources)} inputs "
                         f"({by_git} by git contents, {by_clock} by clock)")

    # **For the MANIFESTS, mtime is the pre-filter and the digest is the
    # verdict --- finding T-171, 2026-10-29.** The paragraph above is right
    # about the PDF and wrong about these, and the two are different
    # questions. A PDF older than its source is stale *by construction*,
    # because nothing re-derives it; there is no cheap content test, which is
    # what makes "which way round" the whole question there. A manifest
    # states a **hash**. If the hash still matches, the manifest is current
    # and there is nothing for it to be on the wrong side of.
    #
    # Left on mtime alone it was a gate that failed whenever the suite ran,
    # which is the only way the suite is ever run: three tracked files ---
    # `outputs/f4-correlation.csv`, `provenance/GRID-REGISTER-v1.md` and
    # `functions/spectra/integral_solution.py` --- are rewritten during a
    # pytest session with **byte-identical content**, and the manifests were
    # then reported stale against files that had not changed. Run alone the
    # same check passed. A gate whose verdict depends on what else ran in the
    # session is not reporting on the tree.
    #
    # Worse than a false alarm: it had been firing for days beside two
    # manifest failures that were real, and P1-B read all three as the same
    # debt and attributed them to the repository. **A persistent false
    # positive is camouflage for the true ones.**
    from make_manifests import portable_digest, sha256 as _manifest_digest

    for man in sorted(ROOT.glob("*-MANIFEST-SHA256.txt")):
        t_man = man.stat().st_mtime
        portable = man.name.startswith("PORTABLE")
        listed = []
        for line in man.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) >= 2:
                rel = parts[-1]
                q = ROOT / rel
                if not (q.is_file() and q.stat().st_mtime > t_man):
                    continue
                now = (portable_digest(q, rel) if portable
                       else _manifest_digest(q))
                if now != parts[0]:
                    listed.append(rel)
        if listed:
            failures.append(
                f"{man.name} is older than {len(listed)} file(s) it hashes "
                f"({', '.join(sorted(listed)[:3])}"
                f"{'…' if len(listed) > 3 else ''}). "
                f"Run scripts/make_manifests.py.")
    if not pdfs:
        notes.append("no built PDF present")
    return "      " + "; ".join(notes) + "; manifests newer than their files."


#: Every generated CSV and the generator whose digest it must carry. **T-197:**
#: five figures went out at v1.3.0 with numbers their code no longer produced,
#: and nothing could see it, because only F9 and F10 carried a stamp. A stamp
#: is required on every one; a stamp the tree no longer computes is listed,
#: because development changes `functions/` before it regenerates, and the
#: release route regenerates and refuses what it cannot replot.
STAMPED = (
    ("outputs/f1-appendix-f-residuals.csv", "scripts/figure_f1_appendix_f.py"),
    ("outputs/f2-truncation.csv", "scripts/figure_f2_truncation.py"),
    ("outputs/f3-angular-spectrum.csv", "scripts/figure_f3_angular_spectrum.py"),
    ("outputs/f4-correlation.csv", "scripts/figure_f4_correlation.py"),
    ("outputs/f5-sources.csv", "scripts/figure_f5_sources.py"),
    ("outputs/f6-approximations.csv", "scripts/figure_f6_approximations.py"),
    ("outputs/f7-frames.csv", "scripts/figure_f7_frames.py"),
    ("outputs/f9-acoustic-spectrum.csv", "scripts/figure_f9_acoustic_spectrum.py"),
    ("outputs/f10-formation-surface.csv", "scripts/figure_f10_formation_surface.py"),
    ("outputs/f11-formation-surface.csv", "scripts/figure_f10_formation_surface.py"),
    ("diagnostics/d44-line-of-sight-invariant-slots.csv",
     "scripts/diagnostic_d44_the_line_of_sight_in_invariant_slots.py"),
    ("diagnostics/d44-line-of-sight-invariant-slots-summary.csv",
     "scripts/diagnostic_d44_the_line_of_sight_in_invariant_slots.py"),
    ("diagnostics/d45-the-slots-sum-back.csv",
     "scripts/diagnostic_d45_the_slots_sum_back.py"),
    ("diagnostics/d45-the-slots-sum-back-per-mode.csv",
     "scripts/diagnostic_d45_the_slots_sum_back.py"),
    ("diagnostics/d46-the-solved-potential.csv",
     "scripts/diagnostic_d46_the_solved_potential.py"),
    ("diagnostics/d47-the-transition.csv",
     "scripts/diagnostic_d47_the_transition.py"),
    ("diagnostics/d48-the-photons-exit.csv",
     "scripts/diagnostic_d48_the_photons_exit.py"),
    # T-199 stamped D42; T-202 stamped the checkpoints D32 and D35 keep, which
    # are their tables. Listed so that a stale one is named, as the rest are.
    ("diagnostics/d42-does-the-source-oscillate-in-k.csv",
     "scripts/diagnostic_d42_does_the_source_oscillate_in_k.py"),
    ("diagnostics/d32-isw-discriminator.csv",
     "scripts/diagnostic_d32_isw_discriminator.py"),
    ("diagnostics/d35-which-term-accumulates.csv",
     "scripts/diagnostic_d35_which_term_accumulates.py"),
)

#: Generated documents that carry the stamp in their own comment syntax
#: (`<!-- sources: -->`, `% sources:`) --- T-204. The model table is the one the
#: supplement inputs, so a stale one is a stale number in print.
STAMPED_DOCUMENTS = (
    ("provenance/MODEL-PARAMETERS-v1.3.0.md", "scripts/make_model_table.py"),
    ("tables/model-parameters-v1.3.0.tex", "scripts/make_model_table.py"),
    ("tables/model-parameters-layout-v1.3.5.tex", "scripts/make_model_table.py"),
)

#: **Frozen records.** Stamped CSVs that no script in the tree computes now:
#: written by F9 under diagnostic flags as the record of a withdrawn control,
#: printed "not a release artefact" at the call site and written up in
#: `provenance/BUNDLE-DEFECTS-v1.md`. They keep the stamp of the code that wrote
#: them, and are named here so that the banner's count says which files it
#: counts and which it leaves as records.
FROZEN = (
    "diagnostics/d15-f9-b-slot-repair.csv",
    "diagnostics/d37-f9-split-by-parts.csv",
    # D56, gate (x) of v1.7.0 against v1.6.0's code: its question was v1.7.0's, and from
    # v1.8.0 its released background carries the neutrinos, so it is not recomputed. The
    # record stays as v1.7.0 wrote it, which the supplement's scoring cites; G-38 (D58) is
    # v1.8.0's containment.
    "diagnostics/d56-the-release-containment.csv",
)

#: **Frozen records written before stamps were.** D36 and D41 measured the (102)
#: assembly v1.3.0 replaced; the supplement cites D36's record and
#: `tests/test_first_acoustic_peak.py` reads D41's, so both stay as records and
#: neither generator runs (P1-T's ruling, 16 December). They carry no stamp,
#: and none is invented for them.
FROZEN_UNSTAMPED = (
    "diagnostics/d36-frame-invariance-by-weighting.csv",
    "diagnostics/d41-newtonian-maximum-fine-grid.csv",
)

#: A generated CSV computed from another generated CSV names the stamp it read.
#: F4 is F3's $C_\ell$ summed, so a regenerated F3 makes F4 stale as surely as
#: F4's own code changing does.
READS = (("outputs/f4-correlation.csv", "outputs/f3-angular-spectrum.csv"),)


def check_generated_files_are_stamped(failures: list[str]) -> str:
    """Every generated file names the code that wrote it, and a stale one fails."""
    sys.path.insert(0, str(ROOT / "scripts"))
    from _fingerprint import source_fingerprint, stamp_of
    stale: list[str] = []
    for csv_rel, script_rel in STAMPED:
        csv_path, script = ROOT / csv_rel, ROOT / script_rel
        if not csv_path.is_file() or not script.is_file():
            failures.append(f"{csv_rel} or its generator {script_rel} is missing.")
            continue
        carried = stamp_of(csv_path)
        if not carried:
            failures.append(
                f"{csv_rel} carries no '# sources:' stamp, so nothing can tell "
                f"whether {script_rel} still produces it (T-197).")
            continue
        if carried != source_fingerprint(script):
            stale.append(csv_rel)
    for doc_rel, script_rel in STAMPED_DOCUMENTS:
        doc, script = ROOT / doc_rel, ROOT / script_rel
        if not doc.is_file() or not script.is_file():
            failures.append(f"{doc_rel} or its generator {script_rel} is missing.")
            continue
        head = "".join(doc.read_text(encoding="utf-8").splitlines(True)[:3])
        found = re.search(r"sources:\s*([0-9a-f]{16})", head)
        if not found:
            failures.append(f"{doc_rel} carries no sources stamp (T-204).")
        elif found.group(1) != source_fingerprint(script):
            stale.append(doc_rel)
    for derived_rel, source_rel in READS:
        derived = ROOT / derived_rel
        if not derived.is_file():
            continue
        with derived.open(encoding="utf-8") as fh:
            reads = [line for line in fh.readlines()[:4] if line.startswith("# reads:")]
        if not reads:
            failures.append(f"{derived_rel} does not name the {source_rel} it read.")
        elif (not reads[0].rstrip().endswith(stamp_of(ROOT / source_rel))
              and derived_rel not in stale):
            stale.append(derived_rel)
    n = len(STAMPED) + len(STAMPED_DOCUMENTS)
    for rel in FROZEN:
        if not (ROOT / rel).is_file() or not stamp_of(ROOT / rel):
            failures.append(f"{rel} is listed as a frozen record and is not one "
                            "(missing, or unstamped).")
    if stale:
        # **T-203: a stale stamp fails.** It used to be listed under the PASS
        # banner with exit 0, so from 19 to 25 November a tree on which 0 of 15
        # artefacts were its code's read as passing, to the suite and to the
        # PI's clean checkout alike: T-54's class, a clean banner over a stale
        # artefact, inside the instrument written to close it. A change to
        # `functions/` lands with the regeneration that re-stamps it; until then
        # its branch is red, which is what it is.
        failures.append(
            f"{len(stale)} of {n} generated files carry a stamp this tree's code "
            f"does not compute; regenerate them: {', '.join(stale)} (T-197, T-203).")
    return (f"      {n - len(stale)}/{n} generated files carry this tree's stamp; "
            f"{len(FROZEN)} frozen records keep the stamp of the code that wrote them.")


#: What has left the tip, with the last tag that carries it (the PI's
#: streamlining of 15 December 2026). Rows are added, never rewritten.
RETIRED = ROOT / "provenance" / "RETIRED-v1.md"

#: Where generated records live, each named for the tag of its generator.
RECORD_DIRS = ("diagnostics", "outputs", "figures")
_TAGGED = re.compile(r"([df])(\d+)-")

#: **Generators awaiting P1-T's ruling:** cited by a current claim or
#: read by a test, and not run by the harness. Each is wired in or retired by
#: P1-T's ruling; until then the gate reports them, and **a release fails while
#: any is here**, so none ships undecided. Meant to empty, not to grow.
PENDING_RULING: dict[str, str] = {}
_CITED = re.compile(r"\b([DF])(\d{1,2})\b")


def live_tags() -> dict[str, set[str]]:
    """The diagnostics and figures the harness runs: tag -> the scripts it runs
    for that tag, read from `run_all.py`'s stages rather than listed here."""
    text = (ROOT / "scripts" / "run_all.py").read_text(encoding="utf-8")
    found: dict[str, set[str]] = {}
    for tag, script in re.findall(
            r'\(\s*"([DF]\d+)\b[^"]*",\s*"(scripts/[A-Za-z0-9_]+\.py)', text):
        found.setdefault(tag, set()).add(script)
    return found


def retired_items() -> set[str]:
    """The first column of the retirement register: tags and paths."""
    if not RETIRED.is_file():
        return set()
    items = set()
    for line in RETIRED.read_text(encoding="utf-8").splitlines():
        cell = re.match(r"\|\s*([^|]+?)\s*\|", line)
        if cell:
            item = cell.group(1).strip("` ")
            if item and item != "item" and not set(item) <= set("-: "):
                items.add(item)
    return items


def cited_tags(text: str) -> set[str]:
    """Every D or F tag `text` names, as `D42` or `F9`."""
    return {f"{a}{int(n)}" for a, n in _CITED.findall(text)}


def check_the_tip_is_current(failures: list[str]) -> str:
    r"""**The tip carries the current physics, its evidence and how to run it**
    (the PI, 15 December 2026; `provenance/RETIRED-v1.md`).

    * **Every diagnostic and figure generator runs in the harness.** One that
      does not is either dead or evidence nobody regenerates.
    * **Every tagged record belongs to a live generator**, or is a frozen
      record the gate lists (`FROZEN`).
    * **The root carries the current release's notes and the live source
      only.** Earlier notes are kept together in `release-notes/`; an earlier
      source is its release's tag, page and archive.
    * **Every D or F tag the supplement or the README cites runs, or is in
      the register**, so a reader can find it; and nothing in the register is
      back at the tip.

    Reported, not failed, until P1-T rules on them: the live diagnostics the
    supplement cites nowhere by tag.
    """
    live = live_tags()
    wired = {s for scripts in live.values() for s in scripts}
    retired = retired_items()
    releasing = not tree_version(ROOT).endswith("-dev")
    frozen_tags = {f"{m.group(1).upper()}{int(m.group(2))}"
                   for m in (_TAGGED.match(PurePosixPath(rel).name)
                             for rel in FROZEN + FROZEN_UNSTAMPED) if m}
    pending = set(PENDING_RULING)
    if releasing:
        for tag, why in sorted(PENDING_RULING.items()):
            failures.append(f"{tag}: still awaiting a ruling ({why}); a release "
                            "carries none undecided.")

    for path in sorted((ROOT / "scripts").glob("*.py")):
        if path.name.startswith(("diagnostic_", "figure_")):
            rel = path.relative_to(ROOT).as_posix()
            tagged = re.match(r"(?:diagnostic|figure)_([df])(\d+)_", path.name)
            tag = f"{tagged.group(1).upper()}{int(tagged.group(2))}" if tagged else None
            if rel not in wired and tag not in pending:
                failures.append(
                    f"{rel}: a generator the harness does not run. Wire it into "
                    "scripts/run_all.py if a current claim rests on it, or retire "
                    "it to provenance/RETIRED-v1.md.")

    for d in RECORD_DIRS:
        for path in sorted((ROOT / d).iterdir()) if (ROOT / d).is_dir() else []:
            rel = path.relative_to(ROOT).as_posix()
            tagged = _TAGGED.match(path.name)
            tag = f"{tagged.group(1).upper()}{int(tagged.group(2))}" if tagged else None
            if tagged and tag not in live and tag not in frozen_tags and tag not in pending:
                failures.append(
                    f"{rel}: a record whose generator the harness does not run. "
                    "Retire it with its generator, or list it as a frozen record.")

    allowed = {f"RELEASE-NOTES-v{released_version(ROOT)}.md"}
    if not tree_version(ROOT).endswith("-dev"):
        allowed.add(f"RELEASE-NOTES-v{tree_version(ROOT)}.md")
    for path in sorted(ROOT.glob("RELEASE-NOTES-v*.md")):
        if path.name not in allowed:
            failures.append(
                f"{path.name}: an earlier release's notes at the root. The root "
                "carries the current release's; move it to release-notes/.")
    # **Earlier releases' notes live together in release-notes/** (the PI,
    # 15 December): kept, and out of the root. The current one is not
    # duplicated there, and nothing else is.
    for path in sorted((ROOT / "release-notes").glob("*")) if (ROOT / "release-notes").is_dir() else []:
        if not re.fullmatch(r"RELEASE-NOTES-v[0-9]+\.[0-9]+\.[0-9]+\.md", path.name):
            failures.append(f"release-notes/{path.name}: release-notes/ holds earlier "
                            "releases' notes and nothing else.")
        elif path.name in allowed:
            failures.append(f"release-notes/{path.name}: the current release's notes "
                            "belong at the root, once.")
    live_source = set() if split_layout(ROOT) else {supplement_source(ROOT).name}
    for path in sorted(ROOT.glob("SUPPLEMENTARY-MATERIAL-v*.tex")):
        if path.name not in live_source:
            failures.append(
                f"{path.name}: a supplement source at the root that is not the "
                "live one. An earlier edition is its release's tag.")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    supplement = supplement_text(ROOT)
    for tag in sorted(cited_tags(supplement) | cited_tags(readme),
                      key=lambda t: (t[0], int(t[1:]))):
        if tag not in live and tag not in retired and tag not in pending \
                and tag not in frozen_tags:
            failures.append(
                f"{tag}: cited in the supplement or the README, run by nothing "
                "and not in provenance/RETIRED-v1.md, so a reader cannot find it.")
    for item in sorted(retired):
        path = item.split("::")[0]
        if "/" in path or path.endswith((".md", ".tex", ".py", ".csv")):
            if (ROOT / path).exists() and "::" not in item:
                failures.append(f"{path}: listed as retired and back at the tip.")

    # A live diagnostic earns its place by a citation in the supplement or the
    # README (P1-T's ruling of 16 December: the README's tables cite 21 that
    # the supplement does not). One cited by neither is reported for a ruling.
    cited = cited_tags(supplement) | cited_tags(readme)
    uncited = sorted((t for t in live if t.startswith("D") and t not in cited),
                     key=lambda t: int(t[1:]))
    note = (f"      the tip is current: {len(live)} tags run, {len(retired)} items "
            f"retired, {len(FROZEN) + len(FROZEN_UNSTAMPED)} frozen records")
    if pending:
        note += f", {len(pending)} awaiting a ruling ({', '.join(sorted(pending))})"
    if uncited:
        note += (f"; {len(uncited)} live diagnostics cited by neither the supplement "
                 f"nor the README ({', '.join(uncited)}), for P1-T to cite or retire")
    return note + "."


def main() -> int:
    failures: list[str] = []
    checked = check_encoding(failures)
    note = check_supplement_set(failures)
    tree_note = check_supplement_tree(failures)
    scanned = check_no_hardcoded_names(failures)
    stated = check_weight_is_stated(failures)
    one_factor = check_one_diffusion_factor(failures)
    declared = check_model_dependent_defaults(failures)
    artefacts = check_no_build_artefacts(failures)
    audited = check_generated_artefacts_are_current(failures)
    freshness = check_built_artefacts_are_not_stale(failures)
    stamps = check_generated_files_are_stamped(failures)
    tip = check_the_tip_is_current(failures)

    if failures:
        print(f"FAIL  {len(failures)} release-hygiene problem(s):")
        for line in failures:
            print(f"      {line}")
        print()
        print("      A file the bundle cannot read is not evidence, and a build")
        print("      output whose source has moved is a label that no longer")
        print("      names what it points at. Neither may enter an archive.")
        return 1

    print(f"PASS  {checked} text files are UTF-8 with no NUL bytes; "
          f"{scanned} scripts name no supplement directly")
    print(note)
    print(tree_note)
    print(f"      {stated} released callers of build_environment name their "
          f"line-of-sight weight (A-1, T-57).")
    print(one_factor)
    print(declared)
    print(artefacts)
    print(audited)
    print(freshness)
    print(stamps)
    print(tip)
    return 0


if __name__ == "__main__":
    sys.exit(main())
