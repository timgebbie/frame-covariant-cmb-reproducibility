# Retired from the tip

What has left the repository's current tree, when it left, and the last tag that
carries it.

**The tip carries the current physics, the evidence behind it and how to run
it** (the PI, 15 December 2026). Every release is a tag with an archived zip and
a DOI, and `CHANGELOG.md`, this directory and git's history keep the rest. So a
retired file is found in its tag, not at the tip. Earlier releases' notes are
not retired: they are kept together in `release-notes/`, and the root carries
the current release's alone.

`scripts/check_release_hygiene.py` reads this register. A diagnostic or figure
that the supplement or the README cites must either run in
`scripts/run_all.py` or be listed here, and a path listed here must not be back
at the tip. Rows are added and never rewritten.

| item | what it was | retired | last carried by | why |
|---|---|---|---|---|
| D3 | the sources against $k$, deferred from v1.0.0 | 2026-11-26, `17c911c` | never a script of its own; its question is D42's, first released in `v1.5.0` | discharged into D42 |
| `SUPPLEMENTARY-MATERIAL-v1.2.0.tex` | v1.2.0's supplement source, kept at the root as history under S36 | 2026-12-15 | `v1.5.1` | in its tag; its rendering is v1.2.0's release asset |
| D38 | `scripts/diagnostic_d38_which_half_carries_the_residue.py` and `diagnostics/d38-which-half-carries-the-residue.csv` | 2026-12-15 | `v1.5.1` | not run by the harness, and cited by nothing |
| D39 | `scripts/diagnostic_d39_eta_grid_convergence.py` and `diagnostics/d39-eta-grid-convergence.csv` | 2026-12-15 | `v1.5.1` | not run by the harness, and cited by nothing |
| D40 | `scripts/diagnostic_d40_recombination_grid_bias.py`, which wrote no record | 2026-12-15 | `v1.5.1` | not run by the harness, and cited by nothing |
| `tests/test_external_codes.py::test_criterion_5b_is_not_quietly_skipped` | read v1.0.0's release notes and failed if they claimed criterion 5b met while CAMB and CLASS were absent | 2026-12-15 | `v1.5.1` | it tested v1.0.0's notes, which are history: 5b has been closed since v1.2.0 on the bundle's own pipeline (S4c), so the codes are context, not evidence |
