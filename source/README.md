# source/

Frozen reference material, one directory for each frozen edition of the
framework source paper.

| Frozen edition | Holds | Frozen |
|---|---|---|
| `source-v1.1.6/` | Paper 1 at its v4 arXiv freeze, `v1.1.6-arxiv`: the source bundle `TG-FrameCovariantCMBR-v1.1.6-arxiv.zip` — the `.tex`, `.bib`, `.bbl` and the three figure sources it builds from — and `independent_checks_v1.1.6.py`, the algebra check written against that edition. This is the frozen source for the computational development line from tag v1.0.0 through to tag v2.0.0 (inclusive). | 2026-11-02 |
| `source-v1.2.5/` | Paper 1 at its v5 arXiv freeze, `v1.2.5-arxiv`: the source bundle `TG-FrameCovariantCMBR-v1.2.5-arxiv.zip` — the `.tex`, `.bib`, `.bbl` with figures and tables, and script and outputs for `independent_checks_v1.2.5.py`, the algebra check written against that edition. This is the frozen source for the subsequent computational development line | 2026-12-13 |

**A directory is named for the edition it freezes, and a check sits beside
the source it checks.** A later edition arrives as a directory of its own and
never alters this one: the accepted manuscript, with acceptance criterion 6,
or a second paper. Each computational development line is tied to a specific
frozen manuscript edition; a new edition does not change the source basis of
earlier computational releases. `source-v1.1.6/` is the source for the
computational tags v1.0.0 to v1.6.0, and `source-v1.2.5/` from v1.7.0-dev on. Manuscript versions and computational release
tags are distinct. The two files
sat in separate directories, `source-v1/` and `source-v2/`, from 2 to
3 November 2026, and were moved together on 3 November.

**The algebra check runs from a clone of this repository alone.** It imports
the standard library, `numpy` and `sympy`, reads nothing, and writes its
verdicts beside itself. The manuscript's structure check is not carried: it
gates a build this repository does not hold, so here it could only fail.

**Record a path at the moment of freeze rather than wiring it into a
script.** A filename that carries a version moves at every bump, and a
hardcoded version in a tool is silently wrong at the next one.

**The `.pdf` of a paper is a build product and does not enter this tree**;
the three PDFs inside the archive are figure sources, inputs to the build.
**Publisher PDFs never enter this repository.** The Annals papers this bundle
reconstructs are cited, never carried: the bundle must be publishable and
DOI-able from the start. Equation numbers are resolved from the published
PDFs held outside this tree, and `provenance/` records which edition each
number came from.

All files within the versioned source directories are listed in
`IMMUTABLE-MANIFEST-SHA256.txt`. Once recorded, modification or removal of a
frozen file is a release-blocking event. New frozen editions may be registered
without changing the recorded hashes of earlier editions. This README is a
maintained catalogue of frozen editions and their computational development
lines; it is tracked by the ordinary file and portable manifests, but is not
itself frozen.
