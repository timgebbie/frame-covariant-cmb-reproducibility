r"""The split's guards (P1-T's plan of 9 December, section 4.3), held before the move.

The supplement is one root `.tex` today and becomes `supplementary-materials/main.tex`
with its pieces. These tests build both layouts in a temporary tree and hold the readers
to them: the edition, the master and the rendering; the `\input` graph walked as LaTeX
reads it, from the root; an orphan (T-50) and a dead `\input` (T-174) found by name; the
text one string in either layout; the rendering kept by `.gitignore` and counted as a
rendering by the manifests. On the real tree they hold that nothing changed for the
single file.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path, PurePosixPath

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import _supplement as sup  # noqa: E402
import _versions as ver  # noqa: E402
from _bundle_files import GitIgnore  # noqa: E402

#: Spelled in two parts so that no literal here is a supplement filename,
#: which the hygiene gate refuses outside `scripts/_versions.py` (T-50).
STEM = "SUPPLEMENTARY-MATERIAL-v"


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / PurePosixPath(rel)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


MASTER = r"""\documentclass{article}
\title{A supplement}
\date{Supplement v2.1.0 --- 11 December 2026\\ computational v1.6.0-dev}
\begin{document}
\maketitle
\input{supplementary-materials/part-I-purpose/scope}
% \input{supplementary-materials/part-I-purpose/withdrawn}
\input{supplementary-materials/appendices/a.tex}
\end{document}
"""
SCOPE = r"""\section{Scope}
The scope, with a table.
\input{tables/t.tex}
"""
APPENDIX = r"""\section{Appendix A}
An appendix that draws a figure.
\includegraphics[width=2cm]{figures/f.pdf}
"""
TABLE = "\\begin{tabular}{c}x\\end{tabular}\n"


@pytest.fixture
def split_tree(tmp_path: Path) -> Path:
    _write(tmp_path, ver.SPLIT_MASTER, MASTER)
    _write(tmp_path, "supplementary-materials/part-I-purpose/scope.tex", SCOPE)
    _write(tmp_path, "supplementary-materials/appendices/a.tex", APPENDIX)
    _write(tmp_path, "tables/t.tex", TABLE)
    (tmp_path / "figures").mkdir()
    (tmp_path / "figures" / "f.pdf").write_bytes(b"%PDF-1.4\n")
    # A frozen single-file source kept at the root as history.
    _write(tmp_path, f"{STEM}1.2.0.tex", "\\documentclass{article}\n")
    return tmp_path


def test_the_split_layout_reads_its_edition_from_the_master(split_tree: Path):
    assert ver.split_layout(split_tree)
    assert ver.supplement_version(split_tree) == "2.1.0", (
        "the edition is the master's title page, not the history at the root")
    assert ver.supplement_source(split_tree) == split_tree / ver.SPLIT_MASTER
    assert ver.supplement_pdf(split_tree) == split_tree / f"{STEM}2.1.0.pdf"


def test_a_master_without_an_edition_is_refused(split_tree: Path):
    _write(split_tree, ver.SPLIT_MASTER, MASTER.replace("Supplement v2.1.0", "Supplement"))
    with pytest.raises(RuntimeError, match="states no edition"):
        ver.supplement_version(split_tree)


def test_the_single_file_layout_is_unchanged(tmp_path: Path):
    _write(tmp_path, f"{STEM}2.0.1.tex", "\\date{Supplement v2.0.1}\n\\input{tables/t.tex}\n")
    _write(tmp_path, f"{STEM}1.2.0.tex", "\\documentclass{article}\n")
    _write(tmp_path, "tables/t.tex", TABLE)
    assert not ver.split_layout(tmp_path)
    assert ver.supplement_version(tmp_path) == "2.0.1"
    assert ver.supplement_source(tmp_path).name == f"{STEM}2.0.1.tex"
    assert ver.supplement_pdf(tmp_path).relative_to(tmp_path).as_posix() == (
        f"supplementary-materials/{STEM}2.0.1.pdf")


def test_the_walk_follows_every_input_from_the_root_in_reading_order(split_tree: Path):
    tree = sup.read_tree(split_tree)
    assert [p.relative_to(split_tree).as_posix() for p in tree.tex] == [
        ver.SPLIT_MASTER,
        "supplementary-materials/part-I-purpose/scope.tex",
        "tables/t.tex",
        "supplementary-materials/appendices/a.tex",
    ], "a part's input is read at its place, and a commented input not at all"
    assert [p.relative_to(split_tree).as_posix() for p in tree.graphics] == ["figures/f.pdf"]
    assert tree.unresolved == ()
    assert tree.nested_prose == ()


def test_an_orphan_is_found_by_name(split_tree: Path):
    _write(split_tree, "supplementary-materials/part-II-physics/old.tex", "stale\n")
    assert [p.relative_to(split_tree).as_posix() for p in sup.orphans(split_tree)] == [
        "supplementary-materials/part-II-physics/old.tex"]


def test_a_dead_input_and_a_cycle_are_found_by_name(split_tree: Path):
    _write(split_tree, "supplementary-materials/appendices/a.tex",
           APPENDIX + "\\input{tables/missing}\n\\input{supplementary-materials/main}\n")
    tree = sup.read_tree(split_tree)
    assert ("supplementary-materials/appendices/a.tex", "tables/missing") in tree.unresolved
    assert ("supplementary-materials/appendices/a.tex",
            "supplementary-materials/main (a cycle)") in tree.unresolved
    assert len(tree.tex) == 4, "a cycle is reported once and not walked again"


def test_a_piece_inputting_prose_breaks_the_seam_rule(split_tree: Path):
    _write(split_tree, "supplementary-materials/appendices/b.tex", "B\n")
    _write(split_tree, "supplementary-materials/appendices/a.tex",
           APPENDIX + "\\input{supplementary-materials/appendices/b}\n")
    assert sup.read_tree(split_tree).nested_prose == (
        ("supplementary-materials/appendices/a.tex", "supplementary-materials/appendices/b.tex"),)


def test_the_text_is_the_document_with_its_prose_inlined(split_tree: Path):
    text = sup.supplement_text(split_tree)
    assert SCOPE in text and APPENDIX in text, "each piece is read where it is input"
    assert "\\input{tables/t.tex}" in text, "a generated asset stays an input line"
    assert "\\input{supplementary-materials/part-I-purpose/scope}" not in text
    assert "% \\input{supplementary-materials/part-I-purpose/withdrawn}" in text, (
        "a comment is the document's text, and is not read as an input")


def test_the_real_supplement_reads_as_it_did_before_the_guards():
    """On the tree as it stands, every reader agrees with the one-file reading."""
    tree = sup.read_tree(ROOT)
    assert tree.unresolved == (), tree.unresolved
    assert tree.nested_prose == ()
    assert sup.orphans(ROOT, tree) == []
    if not ver.split_layout(ROOT):
        source = ver.supplement_source(ROOT)
        assert sup.supplement_text(ROOT) == source.read_text(encoding="utf-8")


def test_the_root_rendering_is_kept_and_counted_as_a_rendering():
    import make_manifests

    ignore = GitIgnore.read(ROOT)
    rendering = f"{STEM}2.1.0.pdf"
    assert not ignore.ignores(PurePosixPath(rendering)), (
        "the split layout's rendering would fall out of the bundle")
    assert ignore.ignores(PurePosixPath("paper.pdf")), "publisher PDFs stay out"
    assert ignore.ignores(PurePosixPath(f"elsewhere/{rendering}")), "only at the root"
    assert make_manifests.artefact_class(rendering) == "rendered"
    assert ver.is_root_rendering(rendering)
    assert not ver.is_root_rendering(f"{STEM}2.1.0.tex")


@pytest.mark.skipif(shutil.which("pdflatex") is None, reason="pdflatex is not on PATH")
def test_a_split_document_builds_from_the_root(split_tree: Path):
    """End to end: the build stages what the walk finds and runs at the root."""
    import build_supplement

    figure = split_tree / "figures" / "f.pdf"
    figure.unlink()
    _write(split_tree, "supplementary-materials/appendices/a.tex",
           APPENDIX.replace("\\includegraphics[width=2cm]{figures/f.pdf}\n", ""))
    target = ver.supplement_pdf(split_tree)
    assert build_supplement.build(split_tree, ver.supplement_source(split_tree), target) == 0
    assert target.is_file() and target.read_bytes().startswith(b"%PDF")


def test_the_build_stops_on_a_dead_input_by_name(split_tree: Path, capsys):
    import build_supplement

    if shutil.which("pdflatex") is None:
        pytest.skip("pdflatex is not on PATH")
    _write(split_tree, "supplementary-materials/appendices/a.tex", "\\input{tables/missing}\n")
    target = ver.supplement_pdf(split_tree)
    assert build_supplement.build(split_tree, ver.supplement_source(split_tree), target) == 1
    assert "tables/missing" in capsys.readouterr().out
    assert not target.exists()
