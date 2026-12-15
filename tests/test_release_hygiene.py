r"""The release-hygiene gate must be able to fail, and must fail on T-50's tree.

**A gate that cannot fail is not a gate** --- finding **T-24**, and the reason
every gate added since carries its own negative control. This one needs the
control more than most, because it was written *after* the defect it refuses
and against a tree that was already clean: a check written to pass on the tree
in front of it is a check written to pass.

So each test below builds the exact file that shipped in the v1.2.0 archive and
asserts the gate refuses it.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "scripts" / "check_release_hygiene.py"

sys.path.insert(0, str(ROOT / "scripts"))

from _bundle_files import bundle_files  # noqa: E402
from _versions import (  # noqa: E402
    released_version,
    supplement_figures,
    supplement_pdf,
    supplement_source,
    supplement_version,
    tree_version,
)


def run_gate() -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(GATE)], capture_output=True,
                          text=True, cwd=ROOT, timeout=300)


def test_the_gate_passes_on_this_tree():
    """The baseline. Everything below is *relative to this*."""
    result = run_gate()
    assert result.returncode == 0, result.stdout + result.stderr


# ---------------------------------------------------------------------------
# The three files that shipped. Each is rebuilt and the gate must refuse it.
# ---------------------------------------------------------------------------


def test_a_utf16_source_is_refused():
    r"""**The file that got through, and the reason it got through.**

    `SUPPLEMENTARY-MATERIAL-v1.0.0.tex` was restored by a PowerShell
    redirection, which writes UTF-16LE with a BOM. `check_portability.py`
    counts ``b"\r\n"`` against ``b"\n"`` to find mixed line endings, and in
    UTF-16LE a CRLF is ``0D 00 0A 00`` --- the two bytes are never adjacent, so
    the CRLF count is zero and the file reads as uniformly LF. **A byte-level
    gate that assumes one byte per character cannot see a wide encoding.**
    """
    # `.encode("utf-16")` prepends the BOM, which is what PowerShell's `>` and
    # `Out-File` actually write and what the shipped file carried.
    intruder = ROOT / "functions" / "_t50_control.py"
    intruder.write_bytes("# a restored file\r\nx = 1\r\n".encode("utf-16"))
    try:
        result = run_gate()
        assert result.returncode == 1, (
            "a UTF-16 source entered the bundle and the gate passed. That is "
            "exactly T-50, and the whole reason this file exists.\n" + result.stdout)
        assert "NUL bytes" in result.stdout and "UTF-16" in result.stdout
    finally:
        intruder.unlink()


@pytest.mark.parametrize("place", ["supplementary-materials", "root"])
def test_a_stale_build_output_is_refused(place):
    """`supplement-v1.0.0.pdf`: a rendering left behind when the build moved on.

    **In each place a rendering is carried, whichever layout the tree is in**
    (the split's guard, P1T#79). Under `supplementary-materials/` `.gitignore`
    keeps every `.pdf`, so an old stem there is carried; at the root it keeps
    the edition's own stem and nothing else, for the split layout's rendering.
    The test used to write beside the live rendering, which once the rendering
    moved to the root put an old-stem name where `.gitignore` keeps it out of
    the bundle: the gate had nothing to refuse, rightly, and the test failed
    for the wrong reason. The stale file now goes where it would be carried,
    and the test says so before it asks the gate.
    """
    if place == "root":
        stale = ROOT / ("SUPPLEMENTARY-MATERIAL" + "-v0.9.0.pdf")
    else:
        stale = ROOT / "supplementary-materials" / ("supplement" + "-v0.9.0.pdf")
    assert not stale.exists(), f"{stale.name} is already in the tree"
    stale.write_bytes(b"%PDF-1.4\n")
    try:
        assert stale in bundle_files(ROOT), (
            f"{stale.relative_to(ROOT).as_posix()} is not a file the bundle "
            "carries, so the gate refusing it would test nothing")
        result = run_gate()
        assert result.returncode == 1, (
            "a supplement rendering named for a version the build is not "
            "pointed at passed the gate.\n" + result.stdout)
        assert "left behind" in result.stdout
        assert stale.name in result.stdout
    finally:
        stale.unlink()


def test_a_stale_generated_include_is_refused():
    """`figures-v1.0.0.tex`: byte-identical to its successor, under a dead name."""
    live = supplement_figures(ROOT)
    stale = live.with_name("figures" + "-v0.9.0.tex")
    if not live.exists():                                   # pragma: no cover
        pytest.skip("the figure include has not been generated in this tree yet")
    shutil.copyfile(live, stale)
    try:
        result = run_gate()
        assert result.returncode == 1, (
            "a generated include under a stale version label passed the gate, "
            "byte-identical to the live one.\n" + result.stdout)
    finally:
        stale.unlink()


def test_a_hardcoded_supplement_name_is_refused():
    """The root cause: the name was a literal in nine places, so repointing missed two."""
    # **Assembled rather than written out**, so that *this* file contains no
    # literal the gate would refuse. The alternative is to exempt this path in
    # the gate, and a gate with an exemption for the file that tests it is a
    # gate with an exemption.
    source, pdf = "SUPPLEMENTARY-MATERIAL-v", "supplement-v"
    intruder = ROOT / "scripts" / "_t50_control.py"
    intruder.write_text(
        f'"""A docstring may name {source}1.2.0.tex: that is prose."""\n'
        f'PATH = "supplementary-materials/{pdf}1.2.0.pdf"\n',
        encoding="utf-8", newline="\n")
    try:
        result = run_gate()
        assert result.returncode == 1, (
            "a script spelled a supplement filename as a string literal and the "
            "gate passed.\n" + result.stdout)
        assert "string literal" in result.stdout
        assert result.stdout.count("_t50_control.py") == 1, (
            "the docstring mention was counted as a violation. Prose that names "
            "a file is documentation; only a literal the code acts on is the "
            "defect, and the gate walks the AST to tell them apart.")
    finally:
        intruder.unlink()


def test_a_frozen_edition_is_not_read_for_names():
    """A frozen source is the paper as submitted: the same literal is history there.

    `source/source-vX.Y.Z/` holds frozen editions, recorded once in the
    immutable manifest and never edited, so a literal in one cannot be
    repointed and is not this gate's to refuse. The same literal in the
    bundle's own code still is (the test above). The frozen directory here is
    made for the test and removed after it.
    """
    import shutil

    from make_manifests import is_immutable

    figures = "figures-v"
    frozen = ROOT / "source" / "source-v0.0.0"
    assert not frozen.exists(), f"{frozen} is already in the tree"
    control = frozen / "frozen_control.py"
    assert is_immutable(control.relative_to(ROOT).as_posix())
    frozen.mkdir(parents=True)
    control.write_text(f'NAME = "CMBR-{figures}0.0.0.tex"\n', encoding="utf-8", newline="\n")
    try:
        result = run_gate()
        assert "frozen_control.py" not in result.stdout, (
            "a literal in a frozen edition was refused, and a frozen edition "
            "cannot be edited.\n" + result.stdout)
    finally:
        shutil.rmtree(frozen)


# ---------------------------------------------------------------------------
# The version source itself.
# ---------------------------------------------------------------------------


def test_the_two_version_statements_are_distinct_and_both_readable():
    """`CITATION.cff` states the release; the README header states the tree.

    They are *different facts* and the bundle has conflated them before: the
    archive generator defaulted to a version frozen into its own source
    (**T-49**), and the README header and its verification section disagreed
    for two days (**T-16**).
    """
    assert released_version(ROOT), "CITATION.cff states no released version"
    assert tree_version(ROOT), "the README header states no tree version"
    # **Three facts, and the third is NOT derived from the second.** This line
    # used to read `supplement_version == tree_version minus -dev`, which was
    # not a check: it restated how `supplement_version` was computed, so it
    # could only ever pass. It passed every day until 2026-10-26, when the
    # computational line stood at v1.3.0-dev and the supplement had reached
    # its seventeenth edition, and eight tests failed on a filename nothing
    # had written. A tautology is the one assertion that cannot warn you.
    assert supplement_version(ROOT), "the README declares no supplement edition"
    assert supplement_source(ROOT).exists(), (
        f"the README declares supplement edition v{supplement_version(ROOT)} "
        f"and {supplement_source(ROOT).name} is not in the tree")


def test_the_live_supplement_exists_and_the_root_carries_only_it():
    """The live source exists, the root carries no older one, and one rendering only."""
    assert supplement_source(ROOT).exists(), (
        f"{supplement_source(ROOT).name} does not exist, and the README header "
        "says this tree is it")

    # **The root carries the live source and nothing older** (the PI's
    # streamlining, 15 December 2026): a frozen edition is its release's tag
    # and archive, not a second file at the tip. In the split layout the root
    # carries no source at all; the master is under supplementary-materials/.
    from _versions import split_layout

    sources = sorted(p.name for p in ROOT.glob("SUPPLEMENTARY-MATERIAL-v*.tex"))
    expected = [] if split_layout(ROOT) else [supplement_source(ROOT).name]
    assert sources == expected, (
        f"the root carries {sources} where the tree's layout puts {expected}")

    renderings = sorted(
        p.name for p in (ROOT / "supplementary-materials").glob("supplement-v*.pdf"))
    assert len(renderings) <= 1, (
        f"{len(renderings)} supplement renderings in the tree: {renderings}. "
        "S36 keeps the frozen `.tex`, not the build outputs --- the rendering "
        "of record for an earlier release is its release asset and its "
        "archived DOI.")


def _history(repo: Path):
    """A git runner for a throwaway history with stated commit times."""
    import os

    def git(*args: str, date: str | None = None) -> None:
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.org",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.org")
        if date:
            env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
        subprocess.run(["git", "-C", str(repo), *args], check=True,
                       capture_output=True, env=env)
    return git


def test_a_merged_input_older_than_the_pdf_is_caught(tmp_path):
    r"""**The control the review of 3 November asked for.** A branch changes an `\input`
    before the PDF is rebuilt on `main`, and is merged after. Its commit is
    older than the PDF's, so the commit clock called the PDF current; the PDF
    was not built from the input `main` now holds. The verdict compares the
    input's contents at the PDF's commit with its contents now, and no time
    enters it. A byte-identical restore of the input is current again (T-183's
    case, with no special branch).
    """
    from check_release_hygiene import stale_inputs

    repo = tmp_path / "history"
    repo.mkdir()
    git = _history(repo)
    git("init", "-q", "-b", "main")
    (repo / "master.tex").write_text("\\input{table.tex}\n", encoding="utf-8")
    (repo / "table.tex").write_text("one\n", encoding="utf-8")
    (repo / "doc.pdf").write_bytes(b"%PDF built from one")
    git("add", ".")
    git("commit", "-q", "-m", "A", date="2026-01-01T00:00:00+00:00")
    git("checkout", "-q", "-b", "side")
    (repo / "table.tex").write_text("two\n", encoding="utf-8")
    git("commit", "-q", "-am", "B: the input moves, early", date="2026-01-02T00:00:00+00:00")
    git("checkout", "-q", "main")
    (repo / "doc.pdf").write_bytes(b"%PDF rebuilt from one")
    git("commit", "-q", "-am", "C: the PDF is rebuilt, later", date="2026-01-03T00:00:00+00:00")
    git("merge", "-q", "--no-edit", "side", date="2026-01-04T00:00:00+00:00")

    sources = [repo / "master.tex", repo / "table.tex"]
    stale, by_git, by_clock = stale_inputs(repo, repo / "doc.pdf", sources)
    assert [s.name for s in stale] == ["table.tex"], (
        "a merged input that predates the PDF's rebuild passed the gate: the "
        "verdict is reading a clock, not the contents (review of 3 November)")
    assert (by_git, by_clock) == (2, 0)

    (repo / "table.tex").write_text("one\n", encoding="utf-8")
    git("commit", "-q", "-am", "D: a byte-identical restore", date="2026-01-05T00:00:00+00:00")
    stale, _, _ = stale_inputs(repo, repo / "doc.pdf", sources)
    assert stale == [], "a byte-identical restore was called stale (T-183)"

    (repo / "table.tex").write_text("three, not yet committed\n", encoding="utf-8")
    stale, by_git, by_clock = stale_inputs(repo, repo / "doc.pdf", sources)
    assert [s.name for s in stale] == ["table.tex"] and by_clock == 1, (
        "an uncommitted edit must be judged by its own clock, and it is newer")


def test_a_generated_csv_without_its_stamp_is_refused(tmp_path, monkeypatch):
    """**T-197.** F3 to F7 went out at v1.3.0 with numbers their code no longer
    produced, by up to four orders of magnitude, and every gate passed: only F9
    and F10 named the code that wrote them. A generated CSV with no stamp must
    fail, and so must one whose stamp this tree no longer computes (T-203):
    listed under PASS, a stale stamp let a tree with none of its artefacts
    current read as passing for six days.
    """
    import check_release_hygiene as gate
    from _fingerprint import source_fingerprint, stamp

    script = "scripts/figure_f7_frames.py"
    body = "frame,ell,value\nnewtonian,2,1.0\n"
    csv_path = tmp_path / "generated.csv"

    def verdict(text: str, reads=()) -> tuple[list[str], str]:
        csv_path.write_text(text, encoding="utf-8")
        monkeypatch.setattr(gate, "STAMPED", ((str(csv_path), script),))
        monkeypatch.setattr(gate, "STAMPED_DOCUMENTS", ())
        monkeypatch.setattr(gate, "READS", reads)
        failures: list[str] = []
        return failures, gate.check_generated_files_are_stamped(failures)

    failures, note = verdict(stamp(ROOT / script) + body)
    assert failures == [] and "1/1" in note, (failures, note)

    failures, note = verdict("# sources: 0000000000000000\n" + body)
    assert len(failures) == 1 and csv_path.name in failures[0], (
        "a stamp this tree does not compute passed the gate: T-203")
    assert source_fingerprint(ROOT / script) != "0000000000000000"

    failures, _ = verdict(body)
    assert len(failures) == 1 and "carries no '# sources:' stamp" in failures[0], (
        "an unstamped generated CSV passed the gate: that is T-197, the class "
        "the stamp exists to close")

    # A CSV summed from another names the stamp it read (F4 from F3).
    source = tmp_path / "source.csv"
    source.write_text("# sources: 1111111111111111\n" + body, encoding="utf-8")
    own = stamp(ROOT / script)
    failures, note = verdict(own + body, reads=((str(csv_path), str(source)),))
    assert len(failures) == 1 and "does not name" in failures[0], failures
    failures, note = verdict(own + "# reads: x at 2222222222222222\n" + body,
                             reads=((str(csv_path), str(source)),))
    assert len(failures) == 1 and csv_path.name in failures[0], (
        "a CSV summed from a source that has since been regenerated passed "
        "the gate: T-203")


def test_a_generated_table_with_a_stale_stamp_is_refused(tmp_path, monkeypatch):
    """**T-204.** The model table the supplement inputs carries its stamp in its
    own comment syntax and stood outside the harness from 31 October: the v1.4.0
    regeneration rewrote every artefact `run_all.py` knew of and the supplement
    went on printing $R(\\eta_\\ast)$ and $\\ell_A$ from older code. Its stamp is
    read as a CSV's is, and a stale or missing one fails.
    """
    import check_release_hygiene as gate
    from _fingerprint import source_fingerprint

    script = "scripts/make_model_table.py"
    table = tmp_path / "model-parameters.tex"
    monkeypatch.setattr(gate, "STAMPED", ())
    monkeypatch.setattr(gate, "READS", ())
    monkeypatch.setattr(gate, "STAMPED_DOCUMENTS", ((str(table), script),))

    def verdict(text: str) -> tuple[list[str], str]:
        table.write_text(text, encoding="utf-8")
        failures: list[str] = []
        return failures, gate.check_generated_files_are_stamped(failures)

    body = "\\begin{tabular}{lr}\n$\\ell_A$ & 266.72 \\\\\n\\end{tabular}\n"
    current = source_fingerprint(ROOT / script)
    failures, note = verdict(f"% caption copy\n% sources: {current}\n" + body)
    assert failures == [] and "1/1" in note, (failures, note)

    failures, note = verdict("% sources: 0000000000000000\n" + body)
    assert len(failures) == 1 and table.name in failures[0] and "0/1" in note, (
        "a table this tree's code does not compute passed the gate: T-204")

    failures, _ = verdict(body)
    assert len(failures) == 1 and "no sources stamp" in failures[0], failures
