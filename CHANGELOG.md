# Changelog

All notable changes to this bundle are recorded here. The version policy is in
`README.md` under *Version-control policy*.

## [Unreleased] — v1.9.0 in preparation

### D61's knots and each extremum read again on half of them

- **D61 states the knots its spline runs through** (every 15 in $40\le\ell\le1000$, read from the
  record's samples) **and reads each extremum again with every second knot dropped**, the measure
  `_interpolation_error` takes for $C_\ell$ (P1-T's ask). At the first three maxima the position moves
  by at most 0.107 (v1.8.0's density step, $\ell_2$), about eight times the full sampling's error, so
  the positions the ledger prints to a tenth stand on it. Recorded, not gated.
- **F10's caption** reads its $\eta_0$ column at $2.2\times10^{-14}$, v1.8.0's run, as the README now
  does; **F14's caption** names no role in its physics, as the supplement splices it.

### The TT feature ledger (D61, F14) and the README-numbers gate

- **D61, the temperature spectrum's features, release by release**
  (`scripts/diagnostic_d61_the_tt_features.py`), on P1-T's definitions and the signs registered
  for v1.8.0 on 29 December, before its records existed. Each release's column is read from that
  tag's own D52 and F11 records with git; the tree's join as a column of their own once they move;
  v1.8.0's two recorded steps come from D60, and the matched CAMB and CLASS spectra are a check.
  The scales come from the background and the transport ($\ell_A=\pi r_\theta/r_s$,
  $\ell_{\rm eq}$, $\ell_D$ at T-21's loaded rate), the curve's features from every multipole of
  the remapping's spline, extrema by `_peak`'s rule at their Lagrange vertices. Between v1.7.0 and
  v1.8.0: $\ell_A$ 268.1 to 302.6, $\ell_{\rm eq}$ 188 to 144, $\ell_D/\ell_A$ 7.52 to 7.03, the
  maxima 206, 490, 729 to 221, 536, 814 (the matched CAMB 221, 537, 816), $H_1$ 6.10 to 7.22.
  **Every registered sign that both columns carry is the sign read, 21 of 21**; the trough between
  the second and third maxima is not a trough of the photons-only series by the prominence rule,
  in the bundle and in CAMB alike. Recorded, never gated. `--replot` refuses a stamp this tree did
  not compute and inputs that have moved since the ledger read them.
- **F14** (`scripts/figure_f14_the_tt_features.py`), the ledger's figure: the current spectrum with
  its features marked, and each release over its predecessor with v1.8.0's two steps, drawn from
  D61's record. Caption in `captions/F14-the-tt-features.md`.
- **The README-numbers gate** (`scripts/check_readme_numbers.py`, `config/readme-numbers.toml`, in
  `run_all.py`'s gates and the suite): each number the README quotes from a record is read from
  it, the clause around it must name the comparison the record makes, the record must still state
  it, and on each covered row every number in scientific notation is accounted for. 30 quotes on
  nine rows to begin with; 11 quotes the README carries from earlier regenerations are listed as
  pending for P1-T (D50's three, D52's five, D54's control, F12's (s) and (t3)), a ratchet: a new
  stale quote fails, and so does one mended and still listed.
- **F11's caption read again from v1.8.0's record**, which carries the neutrinos: the late share is
  $+0.10$ at $\ell=2$ (it was $+0.20$ with the photons alone), negative at $\ell=7$ to 12, $+0.26$
  at $\ell=80$, $+0.09$ at the first maximum, $\ell=220$; the series at decoupling is at 12% of
  today's height; the $\eta_0$ column agrees to $2.0\times10^{-14}$ in v1.8.0's run. v1.7.0's
  readings are kept beside them. Missed at v1.8.0's landing; D61 found it.

### Supplement v1.9.2 and the README: v1.9.0 registered

- **Reionisation registered before any of it is built** (`sec:v190-construction`, gates G-46 to
  G-52): the band kept to the present set for two species first, its edge placed by measurement;
  the opacity's second epoch as an imported, labelled history at $\tau_{\rm re}=0.0544$, zero when
  off; the photons' local state at the second epoch from the transport's own integral solution; the
  reading rule on the first epoch's opacity, so every earlier exit is unchanged; each gate's route
  and comparator set stated; the ledger's expected directions fixed. The README's gate table gains
  G-46 to G-52.

### Supplement v1.9.1 and the README: the temperature spectrum's features

- **The features of the temperature spectrum, release by release** (`sec:feature-ledger`): one fixed
  set of features, each tied to the $1+3$ quantity that sets it, read by D61 from each release's own
  records and drawn as F14, on definitions and directions fixed before v1.8.0's records existed;
  21 of 21 directions read as fixed. Recorded, not gated. F14 spliced; F11 re-spliced to v1.8.0's
  record; D61 in the diagnostics register.
- **The README:** rows F14 and D61; eleven quotes carried from earlier regenerations brought to their
  records (D50, D52, D54, F12), with their entries in the README-numbers register; F11's row read
  from v1.8.0's record; F10's and F11's $\eta_0$ figures as v1.8.0's run reads them; v1.11.0's row
  described as the damping tail, as the supplement states it.

### Supplement v1.9.0 and the README: v1.9.0-dev opens

- **v1.9.0-dev is open** on v1.8.0's tag: reionisation, planned, with $\tau=0.0544$ imported; its
  first step sets the band of modes kept to the present for two species. Its test is registered
  before any of it is built.
- **v1.6.0, the release the associated paper cites, is marked** for readers coming from the paper:
  a note above the README's release table, its row, its records' names in bold, and a shaded frame
  around its boxes in Figure 1. c14 names the photons-only Planck model, and the theory audit is
  regenerated.

## [1.8.0] — 2026-12-31

Tag `v1.8.0` on `e16698e`. Archive `frame-covariant-cmb-reproducibility-v1.8.0.zip`, 495 files, SHA-256
`5ba546ba03044463b42f6cd7f954de43266728674478a4f95b4dd1d62881ddd3`, the same file built on
Windows and on Linux (T-218).

### The release commit

- **Version stamps to v1.8.0**, dated 31 December 2026: the README's labels and its *Last
  release* paragraph, `CITATION.cff`, and the supplement's computational version line.
- **The release status's three v1.8.0 rows at S:** the neutrinos on the released route, the
  background with them and its photons-only controls, and T-226's Legendre route.
- **The release notes,** `RELEASE-NOTES-v1.8.0.md`, with P1-T's *v1.8.0 and Paper 1* section;
  v1.7.0's move to `release-notes/`.

### v1.8.0's regeneration, landed

Every stamped record is remade under v1.8.0's code, in five run packages (P1-B's audited plan).
The packages ran on UCT and HOME from 30 to 31 December 2026, and each record was remade on the
machine that made its v1.7.0 predecessor. 230 core-hours measured (UCT 147, HOME 83), 212
without D58's rerun, against about 180 at v1.7.0. No job failed.

- **G-38, containment (D58):** with the neutrinos off, the released route returns v1.7.0's code
  bit for bit on all 4481 Planck modes and 4563 ΛCDM modes, in both threadings and the lensing
  potential. All 18 records on a predecessor's route, and Einstein–de Sitter's, are v1.7.0's,
  row for row.
- **G-39 to G-42 (D57):** the start, halved twice, agrees to 3.6e-11 and 4.6e-11, against 1e-5.
  The stress at every mode's start is within 1.1e-4 of $\tfrac25f_\nu$, and 3.6e-4 at $3a_i$,
  against 1e-2. $\mathcal R=-\tfrac53$ holds to 4e-16, and holds through equality to 1.4e-6. The
  energy constraint's largest over every production mode is 5.13e-10 on Planck and 5.31e-10 on
  ΛCDM, below v1.7.0's level on the same grids, 7.12e-10 and 7.65e-10.
- **G-43 (D60):** the neutrinos' closure from $\ell_{\max}=32$ to 48 moves Planck's $C_\ell$ at
  $\ell\le1000$ by 1.2e-8 of itself.
- **G-44 (D59):** the neutrinos' exit moves the transfer by 6.7e-5 of its largest, against 1e-4,
  on 104 modes. Both species leaving together is recorded: it passes $10^{-4}$ at two low-$k$
  modes, which is N-229.
- **The two recorded steps on Planck (D60).** From the photons alone to the neutrinos as a fluid,
  the maxima move up by 20 to 166 in $\ell$ and the first rises by 32%. From the fluid to free
  streaming, all five fall, by 11–21%, and move to lower $\ell$, as registered.
- **v1.7.0's gates on the released route keep their verdicts** with the neutrinos: D44 to D53 on
  Planck and ΛCDM, gate (o) on three backgrounds, and D52's (t1) to (w2) and (s), with (t3)
  against CAMB at 2.8e-10 and 2.9e-10.
- **D55's ladder, with T-226 repaired:** the control is shown converged at every rung, top rung
  included, to rank 764 on Planck, 779 on ΛCDM and 480 on Einstein–de Sitter.
- **Against the matched comparators,** F9's Planck maxima are at $\ell\simeq221$, 536 and 814,
  against CAMB's 221, 537 and 816. Relative to $\ell=30$ the heights are 0.5%, 2.4% and 5.6% above
  CAMB's. Over $750\le\ell\le990$ the curve is 4.0–5.8% above CAMB's, where v1.7.0 against the
  photons-only set read 3.3–8.9%. The residual above $\ell\simeq720$ stays open. F9's and F12's
  captions are brought to these numbers and name the set.

### The neutrinos built, held for the regeneration

- **The background carries them** (`functions/background/flrw.py`): `with_neutrinos` adds massless
  neutrinos at $N_{\rm eff}=3.044$ to a background, keeping $\Omega_m$ and $h$ and closing the
  curvature with $\Lambda$; `PLANCK_MODEL` and `LCDM_MODEL` carry them, so equality is at
  $z=3402.9$ and 3513.6, and v1.7.0's photons-only backgrounds stay as `PLANCK_MODEL_PHOTONS` and
  `LCDM_MODEL_PHOTONS`. CAMB and CLASS, given the same inputs, report $z_{\rm eq}=3402.9$.
- **The transition's solve carries them** (`functions/spectra/transition.py`): their rows, the
  photons' without the collision term and with the free-streaming closure at $\ell_{\max}=32$, or
  their first two alone as a fluid (the recorded step); their monopole, dipole and quadrupole in
  the constraints; the start exact on both constraints and normalised to $\mathcal R=-\tfrac53$
  (`_start_with_neutrinos`); their exit after the photons', by the photons' rule on their own share.
  Without the neutrinos their rows are absent and the solve is v1.7.0's bit for bit.
- **The released route alone carries them** (the PI's decision of 29 December, N-228): the
  environment refuses radiation beyond the photons unless the neutrinos' share is named, and
  refuses a named share on any route but the solved potential through A-5. The held predecessor,
  the released potential and every older record take the photons-only backgrounds by name.
- **The tight stretch at a hundredth of `rtol`** when the neutrinos are carried (N-227), so the
  energy constraint at $\eta_\ast$ stays below its photons-only level.
- **The start read without integrating** (`transition.start_readings`, `two_frame.start_readings`)
  and **a mode read off the environment's grid** (`two_frame.solved_mode`), from the one
  construction of the solve's arguments, for the start's gates in the radiation era.
- **The energy constraint on every production mode** is carried by the transfer's certificate
  (`energy_constraint`), so G-42 is read from the production's own solve.
- **T-226 repaired**: the drift rows from Legendre coefficients (`drift_control.legendre_coefficients`,
  `drift_rows(..., legendre=True)`), finite at any truncation; D49 uses them, and they equal the
  PSTF route to $10^{-12}$ where both are finite.

### The gates' records

- **D57**, the neutrinos' start and the constraints they enter: G-39 to G-42 on Planck and ΛCDM,
  with the stress ratio through equality beside the photons'. G-42 is read as registered, against
  v1.7.0's level: the energy constraint's largest over the production's grid with the photons
  alone, computed in D57's chunks (v1.7.0's code by G-38), against D52's with the neutrinos; on
  Planck the level is checked against D60's photons-only certificate.
- **D58**, G-38: the released route with the neutrinos off against v1.7.0's code, every mode of
  Planck and ΛCDM, on one machine; and the predecessor's records and Einstein–de Sitter's against
  v1.7.0's, their tables' digests at the tag registered in the script, the column that says when
  a row was computed left out and v1.7.0's `PLANCK_MODEL` read as `PLANCK_MODEL_PHOTONS`. Einstein–de Sitter's D49
  is not among them: T-226's repair moves its arithmetic below $10^{-12}$.
- **D59**, G-44 on D48's sample: the neutrinos' exit against them kept to $\eta_0$, as registered;
  both species' exits against both kept recorded beside it, the released route's check of the
  photons' exit (N-229 where it passes $10^{-4}$ at T-222's band edge).
- **D60**, G-43, the neutrinos' closure from $\ell_{\max}=32$ to 48 on Planck, and the two recorded
  steps: the photons alone to the neutrinos as a fluid, then to free streaming, each with its
  $\Delta\chi^2$ and its acoustic maxima.
- **D56's generator is retired** (`provenance/RETIRED-v1.md`): v1.7.0's containment against v1.6.0
  is v1.7.0's question. Its record stays as a frozen record, which the supplement's scoring cites.
- **D50** says what its steps between levels are: the largest difference over $\ell$ between two
  successive levels' records.

### The comparators, matched on each route

- **Two sets** (`scripts/make_reference_spectra.py --set`, `scripts/make_lensing_reference.py
  --set`): v1.2.0's and v1.6.0's with the photons alone, for the predecessor's routes, and
  v1.8.0's with three massless neutrinos ($N_{\rm eff}=3.044$, no massive species, $Y_P=0.245$,
  no reionisation), `reference/camb-tt-v1.8.0.csv`, `class-tt-v1.8.0.csv` and
  `camb-lensing-v1.8.0.csv`, stamped in `REFERENCE-STAMP-v1.8.0.md` (CAMB 2.0.5, CLASS 3.4.5).
  F9, F12 and D44 read v1.8.0's set and name it.

### Supplement v1.8.4 and the README: v1.8.0 scored

- **v1.8.0 is scored from its records** (`sec:v180-scored`): G-38 to G-45 pass as registered, with
  the four readings fixed before any record existed (what G-38 compares, T-226's repair beside
  G-38 and G-45, G-42's level, G-45 on the released route). The two recorded steps carry the
  registered signs at all five maxima, and the free streaming's height ratio, 0.79 to 0.81, meets
  $(1+\tfrac4{15}f_\nu)^{-2}=0.813$. Against CAMB and CLASS with the same neutrinos the maxima on
  Planck stand where theirs do; the difference above $\ell\simeq720$ stays open.
- **The README and the situations at v1.8.0**: rows D57 to D60, the working and open items, D44's
  current values, F9's comparison with the same neutrinos, and the abstract naming them.

### Supplement v1.8.3 and the README: references in scientific form

- **Papers are cited by author and year** in the supplement and in the README's prose; a gate or
  diagnostic is named by what it tests, with its label beside it as a link to its row. The gate
  register has one row per gate and says what each tests; a diagnostics register sits beside it;
  the README gains row anchors on its artefacts and a gate table. Tables keep their labels, and no
  heading carries a label, a paper's shorthand or a citation.
- **Criterion 5b's figure is read again from its record**, $2.5\times10^{-6}$ at five sites, and
  kept on its own comparison, the assembly order of the integral solution; the two routes to
  $C_\ell$ agree to the last bit and carry no tolerance.
- **The abstract** says what the bundle is and finds; its layout paragraph moves to Part I.
  **Figure 1** shows the transport column in dependency order and the two calibrations below the
  releases. **New:** the calibration against measured spectra, Calibration I and II, and
  Appendix F, nucleosynthesis and recombination along the matter world-lines.

### Supplement v1.8.2: v1.8.0 registered; the gate register

- **v1.8.0 is registered before any of it is built** (`sec:v180-construction`): the neutrinos,
  massless at $N_{\rm eff}=3.044$, carried by Paper 1's hierarchy with the collision term off;
  the constraints with their three lowest multipoles; the start exact on both constraints; the
  normalisation that keeps $A_s$'s meaning, $\Phi_A=\tfrac{10}9/(1+\tfrac4{15}f_\nu)$ in the
  radiation era; the exit on their own share. Gates G-38 to G-45: containment, the start halved
  twice, the stress outside the horizon, the curvature through equality, the constraints, the
  closure, the exit, and every v1.7.0 gate's verdict.
- **The gate register** (Part III) numbers every registered gate G-$n$ in one running sequence and
  maps the earlier labels (criteria 1 to 5b, G-a and G-b, (a) to (z2), scores (i) to (iv)) to their
  numbers. The labels stay as printed where they were registered.

### Supplement v1.8.1: Appendix E, the local expansion rate

- **Appendix E, *The local expansion rate: resolution, selection and depth*,** writes a local
  estimate of the expansion rate in Paper 1's variables: the redshift between two endpoint
  observers from the rate $\tfrac13\Theta+A_ae^a+\sigma_{ab}e^ae^b$ (Paper 1's Eq. (17)), its
  ranks and a selection's moments, the threading's change as an endpoint term (Eq. (I9)), the
  first-order kernel over depth and direction, where the unresolved scales enter (the source's and
  the observer's endpoints, the latter Paper 1's frame question at the observer), and the condition
  that a complete prediction does not depend on the resolution. It registers nothing and gives no
  estimate of $H_0$.
- **Paper 1's bibliography entry** names version 5 (v1.2.5), the source from v1.7.0, and version 4.
- **The README's F2 row** names *Annals II*'s Appendix E, so it is not read as the supplement's.
- **Headings name the physics, with no label and no equation number:** *Criterion 5b's tolerance* is
  now *The tolerance between the two assembly orders*, *The operation in (102)* is *The weight outside
  the derivative*, and *Annals II*'s (102) is named in headings as *the antecedent's integral*; 31
  headings change, the labels and equation numbers moving into the text where it did not already
  cite them. Check F gates both. The README's F3 section is headed *The almost-Friedmann–Lemaître
  spectrum*.

### Supplement v1.8.0 and the README: v1.8.0-dev opens

- **v1.7.0 is recorded as released,** and the v1.8.0-dev line is open: the neutrinos, massless
  at $N_{\rm eff}=3.044$, with their test to be registered before any of it is built. The
  README's header describes v1.8.0 as planned and its *Last release* paragraph describes v1.7.0;
  the main release-sequence table gains v1.8.0's row.
- **The README's figure sections are headed by what they show,** with no ordinal: F3's is now
  *The almost-Friedmann–Lemaître spectrum, Annals II's (186)*, F1's *The free-streaming recursion
  against external hierarchies*. Each section's first sentence names its figure as a link to the
  artefacts table.

## [1.7.0] — 2026-12-29

Tag `v1.7.0` on `9c87471`. Archive `frame-covariant-cmb-reproducibility-v1.7.0.zip`, 473 files, SHA-256
`b211b29cfa36e7c867ef3d49c0906a652b2e0dc89b5f48ee0b7964ada6c91bfe`, the same file built on
Windows and on Linux (T-218).

### The release commit

- **Version stamps to v1.7.0**, dated 29 December 2026: the README's labels and its *Last
  release* paragraph, `CITATION.cff`, and the supplement's computational version line.
- **The release status:** v1.7.0's four rows promoted to S with their evidence (T-222's exit,
  v1.6.0's construction on every background, the source's own width in distance, the observer's
  own frame), and its gate reads none, with D55's top rung a stated limit (T-226).
- **`RELEASE-NOTES-v1.7.0.md`** at the root; v1.6.0's notes moved to `release-notes/`.
- **`captions/F13-closed-form.md`**, with P1-T's caption, so the evidence section reads F13's
  caption from its file.

### v1.7.0's regeneration, landed

Three run packages from the held build, gated here on Linux: PLANCK and gate (x) on UCT
(25–26 December), ΛCDM, Einstein–de Sitter and the ladder on UCT (26 December), and D52 on all
three backgrounds on HOME (26 December), its grid by background (T-225).

- **(x), D56:** 4466 modes bit for bit against v1.6.0's code recomputed on UCT, in both
  threadings and the lensing potential; the 15 modes T-222 keeps equal their fully coupled
  reference bit for bit. **(o):** bit for bit on all three backgrounds.
- **D52 on every background, (t3) run here with CAMB:**

  | | PLANCK | ΛCDM | Einstein–de Sitter |
  |---|---|---|---|
  | (t1) quartic | 3.78e-2 | 3.77e-2 | 4.42e-2 |
  | (t2) variance | 6.31e-4 | 6.24e-4 | 3.83e-5 |
  | (t3) standard lensing | 3.82e-10 | 3.87e-10 | 1.68e-9 |
  | (v) input range | 8.19e-5 | 8.98e-5 | 3.38e-4 |
  | (s) production, two threadings | 5.41e-15 | 5.47e-15 | 8.74e-15 |
  | (w3) higher orders, recorded | 1.14e-2 | 1.16e-2 | 2.24e-2 |

  (u), (w1) and (w2) are below $10^{-15}$ on all three. On Einstein–de Sitter, **(z1)** the
  halves' $C^\psi_L$ agree exactly, and **(z2)** the lensing transfer is its geometric integral to
  $4.49\times10^{-5}$, against $10^{-4}$, the residual the transfer's own trapezoid in $\eta$.
- **D49 and D51 pass on ΛCDM and Einstein–de Sitter**; D48, D53 and D56 pass on PLANCK.
- **Recorded:** D50's primary bias (at most $3.7\times10^{-5}$, $3.8\times10^{-5}$ and
  $1.3\times10^{-4}$ of $C_\ell$ at 8 parts, the last not yet converged in value); D55's ladder
  (T-226); D54's observer's frame, redrawn here from the new PLANCK record; F13, where the closed
  form's accumulated $\Delta\chi^2$ reaches 0.1 at $\ell=858$, 849 and 665 and $\ell\sigma=1$ at
  1229, 1224 and 1013.
- **F12 and F13 redrawn here**; F13's legend and note moved clear of its curves, and F13 now runs
  F12's furniture check and fails on any label that touches a line.

### D52's grid of modes by background (T-225), and the ladder's top rung (T-226)

The backgrounds' regeneration on UCT returned every record but Einstein–de Sitter's D52:
the interface's guard refused its spectrum, its transfer still undamped at F9's top
$k=1500$. D52 now takes 2400 there and 1500 on Planck and ΛCDM, and is recomputed on all
three. The ladder's top rung reads its truncation check as not a number: the PSTF
normalisation overflows beyond 1030 rows (T-226), so the control is shown converged to
rank 384 on Planck, 391 on ΛCDM and 240 on Einstein–de Sitter, and at the top rung its
truncation is not tested. D50's steps between levels are the largest difference over
$\ell$ between the primary records at successive levels.

### D48: T-222's band edge is not a place

Score (i-b) counts neighbouring modes of F9's grid whose exits lie on different crossings of the
share's period mean, against the registered 51 (held) and 3 (a5). Under T-222 the modes below
$k\simeq4.75$ keep their photons to $\eta_0$ and have no crossing, so the pair at the band's
edge, $k=4.737\to5.072$, is not a move between crossings. The regeneration on UCT counted it,
52 and 4; D48 now lists it apart as T-222's edge, and the counts are the registered 51 and 3.
Read again on UCT's own caches in the cloud: every D48 score passes, score (ii) at
$9.4\times10^{-5}$ ($k=5.407$), the two modes that failed at v1.6.0 now kept and exact.

### The supplement's contents at their own pages

`scripts/build_supplement.py` ran pdflatex twice in a fresh directory, so every contents entry
carried the page of a document without its own contents: four pages out in v1.7.2, 0 of 136
entries right, and in every PDF since the contents grew, v1.6.0's included. It now runs at least
two passes, then until the contents stop changing, at most five, and fails if they still move.
v1.7.2 settles on the third pass.

### v1.7.0's build, against `sec:v170-construction`

Built in the cloud on supplement v1.7.2's registration, every `functions/` change before the one
regeneration (every stamp reads all of `functions/`).

- **Three backgrounds.** `scripts/_backgrounds.py` names them; Planck's records keep v1.6.0's
  names, LCDM's and Einstein-de Sitter's (the interface's `CDM`) carry `-lcdm` and `-eds`. D49
  to D52 take `--model`; on the two new backgrounds D49 and D51 run the 18 pairs in one role
  order, as registered, and D53 is not recomputed there.
- **(z1), (z2).** The interface stores each mode's $\Phi_A$ and $\Phi_H$ today with the halves.
  On Einstein-de Sitter D52 gates the halves' $C^\psi_L$ to $10^{-12}$ and the lensing transfer
  against $-2\Phi_A$ times its geometric integral by an independent quadrature to $10^{-4}$.
- **Each threading's attribution.** D49 records the Newtonian halves' skies; D51 the CDM threading's
  three, the sections' conformal factor, the shear's aberration and the tilt
  (`frame_control.cdm_second_order_sky(parts=...)`), as shares of the drift.
- **The primary source-distance bias.** `source_distance` splits the recombination shell at
  the visibility's quantiles into 2, 4 and 8 parts, each lensed by its own kernel
  (`primary_record`); D50 records it beside the secondary part.
- **The ladder, D55.** D49's scoring is split into the skies a pair reads, computable on every
  $n$-th row of the sky, and their assembly (one part reproduces the earlier scores bit for
  bit). D55 runs $k_T=60$, 120, 240 on each background, in 1, 2 and 8 parts, and records the
  rank to which the control is shown converged.
- **The observer's own frame, D54.** `functions/spectra/patch.py` is the key figure's patch,
  moved out of F12 (its lensed patch bit for bit), with the exact aberration and Doppler between
  two four-velocities at the receiver applied as a remapping. D54 records the local scale, the
  Doppler factor and the modes' decorrelation at five angles from the motion.
- **The finite map against its closed form, F13.** The whole-sky remapping's change less Eq. (78)'s closed form on each background,
  $\ell\sigma=1$ marked from each background's own lensing potential, cosmic variance shaded.
- **Gate (x), D56.** `scripts/check_release_containment.py` computes Planck's production transfer
  with this tree's code and with a reference tree's, each in its own process, mode by mode;
  T-222's modes are listed with their moves, and every other mode must agree bit for bit.
- **Settled before the packages, from the held stack's review.**
  - (z2)'s reference is read as converged when its two quadrature steps agree to below
    $10^{-6}$ of the transfer's largest, a hundredth of the gate. D52 records where the residual
    comes from: the transfer's own trapezoid in $\eta$, which falls fourfold squared on a grid
    four times finer.
  - The primary source-distance bias lenses each part at the middle of what it contains (where
    $W$ reaches the middle of its own snapped edges, the coarser parts unions of the finest),
    prints each part's share of $W$ against $1/n$, and prints the steps between levels and
    whether they converge.
  - The noise over a range is the accumulated $\Delta\chi^2=\sum_\ell\tfrac12(2\ell+1)
    (\Delta C_\ell/C_\ell)^2$ (`source_distance.accumulated_chi2`), a term entering the production
    path at 0.1. D50 prints it for the secondary and the primary parts at each level, and F13 for
    the orders beyond the second over $\ell\le1000$ and $\ell\le2000$, with the multipole where
    it reaches 0.1. F13 marks $\ell=1000$, where the recovered range ends, and records how far its
    curve moves with the inputs stopped at 2500.
  - D56 reads (x)'s third clause: on every mode T-222 keeps, the transfer equals its own
    reference with the photons kept to $\eta_0$, bit for bit.
  - Paper 1 is cited by v1.2.5's numbers in P1-B's code: Eqs. (42), (50), (61), (64) and (78)
    where v1.1.6's were (53), (61), (72), (75) and (90).
  - v1.7.0's planning letters are gone from the code, the records and the register: each thing
    is named by what it is.
- **The interface's remapping prose** is restated from the bundle's own records (gate (v) and the
  interpolation measure in D52), where it had been sized on a comparator's spectra.

### T-223: every script writes its text with LF

Twelve `write_text` calls in nine scripts now pass `newline="\n"`, so a
report written on Windows carries the same bytes as one written on Linux. A
new test, `tests/test_text_is_written_with_lf.py`, reads every script and
`functions/` module and fails on any `write_text`, `open` or `Path.open` that
writes text without fixing its line ending. The run package's LF on
collection stays, as a second guard.

### T-222: only a whole period decides the photons' exit

v1.7.0's first step (`functions/spectra/photon_exit.py`). Until v1.6.0, a window
that ran past $\eta_0$ was averaged over what was left of it, and an exit could
be decided on a part-period mean. That is what failed score (ii) at $k=3.063$
and $3.398$ (T-222). From v1.7.0 only a whole period's mean decides an exit;
where the period from $\eta$ runs past $\eta_0$, nothing is decided, and the
photons stay in the constraints to $\eta_0$, which is score (ii)'s own
reference. On Planck's environment, on both paths, the modes from $k=2.0$ to
4.75 now keep their photons to $\eta_0$, and every mode tested from $k=5$ to
900 exits where it did, bit for bit. The full list of modes that move comes
with the regeneration. Two tests: a toy whose last cut-short windows dip below
the fraction for every phase, which the old rule took as an exit; and the two
low-$k$ modes equal to their reference exactly.

### P1-B's housekeeping for the line

- **v1.6.0's tag line** with the archive's digest, under its heading.
- **The branches:** six merged or superseded branches deleted from GitHub
  (`a5-build`, `notation-strings`, `release-commit-v1.5.0`, `release-v1.4.0`,
  `status-rows`, `v1.6.0-dev-pending-regeneration`). Every commit they held is
  in `main` and in a tag, except the last branch's two, which are superseded
  by their rebased forms in v1.6.0. `main` is the one branch.
- **T-223**: four reports written on Windows carried CRLF. `.gitattributes`
  commits them as LF, but a manifest computed on the working copy before
  then does not match a clean clone. The run package now normalises text on
  collection; the scripts write `\n` at the line's first regeneration, since
  the change moves their stamps.
- **T-224**: the frozen weighting modes are compared to $10^{-6}$ of their
  largest value, where they were compared to $10^{-7}$. On the PI's machine
  `slot_split` moved by $1.0\times10^{-7}$ with no code change: the adaptive
  solve differs between machines at that level. Every real change the test
  has recorded moved a value by $6.6\times10^{-5}$ or more.

### Supplement v1.7.5: v1.7.0 scored; the physics map; Figure 2 kept current

- **v1.7.0 is scored on all three backgrounds,** and every gate passes: Steps 1 and 3
  hold on Einstein–de Sitter and ΛCDM as on Planck; Step 2's gates (t1) to (w2) and
  (s)'s production clause hold on each, with Einstein–de Sitter's (t1) at 88% of its
  allowance because its lensing potential is the strongest (σ = 3.39′); (z1) and (z2)
  hold; containment (x) holds bit for bit on 4466 modes. Recorded beside them: each
  threading's parts, the primary and secondary source-distance biases, the seamless
  control's ladder, the observer's own frame on a patch, and the finite map against
  Paper 1's closed form, which the noise rule puts in production above ℓ ≈ 850 on
  Planck and ΛCDM and ℓ ≈ 665 on Einstein–de Sitter (F13).
- **The physics map** is Figure 1: the physics in dependency order, each box with the
  section that treats it and the release that added it, planned work dashed.
- **The thermal-history figure, now Figure 2, is current:** the reduced transport with
  aB on the left as Eq. (transport-exact) has it, f̄₂ = 1/10, A-3 and A-5 built, the
  hierarchy read to 7.9η\*, and the visibility's width with helium, Δη = 0.0090 on
  Planck. Its caption no longer cites a file that never existed.
- **R(η\*) = 0.623** on Planck, with helium, replaces the 0.61 and 0.62 quoted before.
- **Part I, the abstract, the release record and the status table** describe v1.7.0 as
  scored; the status table gains the tight-coupling transition, the photon exit and the
  second order in the shear. F12 and F13 enter the evidence section.

### Supplement v1.7.4: headings that name their objects; the release record to v1.7.0

- **Headings name their objects.** A heading carries no status (*The test,
  scored* is now *Test scores*), no contrast (*Suppression, not truncation* is now
  *Thomson damping of the multipoles*), no parallel and no count in place of its
  object; 68 headings change. Check F gates the rule, with the old forms as its
  negative exemplars. *Annals II*'s equation numbers are named in the headings that
  cite them, so none can be read as Paper 1's.
- **The release record runs to v1.7.0:** v1.5.1 and v1.6.0 are described as
  released and scored, v1.7.0 has its entry, and the paragraph that called v1.6.0
  a planned endpoint is gone.
- **Paper 1's editions:** Part I's purpose and the scope name v1.1.6 for the
  releases v1.0.0 to v1.6.0 and v1.2.5 from v1.7.0; the pinned README of 25 October
  is no longer cited as the release sequence's authority.
- **The sign of the rank-lowering shear coefficient** rests on the covariant
  routes; Challinor and Lasenby's equation is a check of the translation.
- **The AI-use disclosure** matches the README's.
- **The current situation opens with the releases' physics,** as the PI wrote it: v1.6.0
  registered, then built and scored, every gate passing; what v1.5.1 changed; v1.7.0's
  tests registered. Release dates leave the text, since each release carries its own.
- **The contents** give two-digit subsection numbers room (29.10).

### Supplement v1.7.3: the physics in the order it is derived (structure only)

- **The first-order chain now comes before the extensions it supports.** Free
  streaming, the line of sight, the angular spectrum and the comparison precede the
  chapters of v1.4.0 to v1.7.0, so those chapters no longer cite results that come
  later. The free-streaming check follows free streaming.
- **Part III holds the evidence and sits before the references.** The figures and
  the release record move into it, and its sections are numbered, no longer
  lettered as appendices. The appendices stay after the references.
- **The master shows the architecture:** the part and appendix commands are in
  `main.tex`; the affiliation is in the title block.
- **No text changes**, except the abstract's sentence on the layout. The rendered
  words of v1.7.2 and v1.7.3 agree as multisets apart from that sentence and the
  letters E–G.

### Supplement v1.7.2: v1.7.0 registered before it is built

- **v1.7.0's test is registered** (`sec:v170-construction`), from Paper 1
  v1.2.5, before any of it is built: the photons' exit at low $k$ first
  (T-222); v1.6.0's three steps and gates on Einstein–de Sitter and ΛCDM, with
  containment on Planck, gate (x); the null on every background, (y); the two
  Newtonian halves equal on Einstein–de Sitter, (z1), and its lensing potential
  against a geometric integral, (z2); recorded, the all-orders change against
  Paper 1's closed form with the deflection's scale marked, the seamless
  control's ladder in rank, the primary source-distance bias, each threading's
  attribution of the deflection, and the observer's own frame on the patch.
- **Two staging principles, registered for every release from v1.7.0:** each
  new term placed in one of three sources of nonlinearity (the transport's, the
  map's, the matter's), and stated against the target noise, entering the
  production path only above it.
- **The Future situation** carries the recovery inventory with its noise
  column, recovery before extension in each sector, and the damping tail as
  v1.11.0.

### Supplement v1.7.1: Paper 1 cited by v1.2.5's numbers

- **The supplement cites Paper 1's second frozen edition, v1.2.5, from this
  edition**, with a crosswalk table: v1.1.6's Eqs. (52)–(85) are v1.2.5's
  (41)–(74), (87)–(91) are (75)–(79), (41)–(51) moved to Appendix J; Secs.
  V D to V H are V C to V G. Five citations renumbered; the passages that
  quote v1.1.6's collision term, its sign remark or its algebra check name
  v1.1.6; one passage that still described the collision term before v1.5.0
  as current put in the past; the registrations of v1.0.0 to v1.6.0 keep
  v1.1.6's numbers, as registered, with a dated note on v1.6.0's.

### Opening v1.7.0-dev, and supplement v1.7.0

- **v1.7.0-dev opens** (`scripts/bump_release.py --open 1.7.0`) on v1.6.0's
  tag: the three README labels, a v1.7.0 row in the release sequence marked
  current, and this section. The header describes v1.7.0, v1.6.0's
  construction on Einstein–de Sitter, ΛCDM and Planck, with Paper 1's source
  now its second frozen edition, v1.2.5; the README cites T-222 for the
  photons' exit at low $k$.
- **Supplement v1.7.0**, the line's first edition: v1.6.0 recorded as released
  on 24 December 2026, v1.7.0-dev open, its test to be registered before it is
  built. The next edition renumbers the supplement's citations of Paper 1 to
  v1.2.5's equations, citations only.

## [1.6.0] — 2026-12-24

Tag `v1.6.0` on `b2cff0f`. Archive `frame-covariant-cmb-reproducibility-v1.6.0.zip`, 436 files, SHA-256
`77acbe3105c511017a5fe55fd1b6afc30f3cb3c733ab6d9864a13847c5b15468`, the same file built on
Windows and on Linux (T-218).

### The release commit

- **Version stamps to v1.6.0**, dated 24 December 2026: the README's labels
  and its *Last release* paragraph, `CITATION.cff`, and the supplement's
  computational version line.
- **The release status:** v1.6.0's four rows promoted to S with their evidence
  (Steps 1, 2 and 3, and S24's interface), and its gate reads none.
- **`RELEASE-NOTES-v1.6.0.md`** at the root, with P1-T's section "v1.6.0 and
  Paper 1"; v1.5.1's notes moved to `release-notes/`.
- **T-222** recorded: D48's score (ii) fails on two low-k modes, where the
  exit's period runs past the present; it is a stated limit, registered for a
  later release.
- The pending-ruling test now states that it assumes a development tree, so it
  holds on a release tree too.

### Supplement v1.6.15 and the README: the numbers the regeneration moved
- **Five of D44's quoted numbers restated** in the supplement, all at
  rounding: one $C_\ell$ in the two frames $1.9\times10^{-14}$ (was
  $2.3\times10^{-14}$), each mode $6.1\times10^{-9}$, the scattering and
  gravitational conditions $5.1$ and $4.4\times10^{-16}$, registration (b)
  $4.0\times10^{-16}$; no verdict moves.
- **The README:** D44's value in its two places; the implementation status
  carries v1.6.0's test, the open remainder at $\ell=840$ beside the polarised
  feedback, and D48's low-$k$ limit; the diagnostics table gains D47 to D53;
  the artefact count reads twelve figures and forty diagnostics.

### The README: F12 is the key figure
- **F12, v1.6.0's figure, replaces F11 at the top**, captioned panel by
  panel with its numbers and its script; **F11 moves beside F9**, unchanged
  but for its heading; the figure table gains F12 and is ordered key,
  current, record, its columns unchanged.

### Supplement v1.6.14: v1.6.0 scored
- **Every gate passes** against the text registered before the build, read
  from the regenerated records: (n) to (w), with (s)'s control above a tenth of
  the drift on all 36 pairs and (w3) recorded, $1.14\times10^{-2}$ of $C_\ell$,
  2.47 times (t1) where one next order gives 8/3.
- **(t1) and (v) restated from the bundle's own records**, arguments and
  tolerances unchanged: $\Delta C_\ell$'s zeros on Planck from D52; (v)'s
  $8.19\times10^{-5}$ on the bundle's inputs. The readings first cited were a
  comparator's and stand only as checks.
- **Recorded:** the remainder (D53, the time delay leading, the rest
  indicative), the source-distance bias (D50, below $7.3\times10^{-6}$).
- **D48's score (ii) fails on two low-$k$ modes** ($k=3.063$, 3.398), where the
  exit's period runs past $\eta_0$; inherited from v1.5.1, registered for a
  later release.
- **The key figure's registration** no longer carries the draft (t3) value.

### v1.6.0's regeneration, landed

- **Every stamped artefact recomputed under v1.6.0's code** on the PI's machine
  (HOME, six workers, 23–24 December), with D50 and D52 recomputed in a
  second package after their reports changed; D53 computed here. Every
  returned file matched its checksum and every stamp the tree's sources.
- **Gates:**
  - D49 passes (p), (q), (r) and (v) on all 36 pairs, and the
    negative control misses by the drift's size;
  - D51 passes (s) in both orderings, with the control's miss beside each
    pair's relabelling (smallest 0.39 of the drift);
  - gate (o) passes for all three backgrounds in both threadings, bit for
    bit;
  - D52 passes:

    | gate | value |
    |---|---|
    | (t1) | 3.78e-2 |
    | (t2) | 6.31e-4 |
    | (t3) | 3.82e-10, CAMB's all-orders method on the bundle's own inputs, run here |
    | (u) | 1.1e-16 |
    | (v) | 8.19e-5 |
    | (w1) | 0 |
    | (w2) | 3.2e-16 |
    | (s) production | 5.4e-15 |

    (w3) is recorded at 1.14e-2 of $C_\ell$, 2.47 times (t1) in its
    measure.
- **Records:**
  - D50: below 7.3e-6 of $C_\ell$, an upper bound;
  - D53: the time delay plus a few per cent;
  - D44: the three-slot frame residual is 1.9e-14;
  - D45: the closure of the six is 6.7e-16.
- **D48's score (ii) fails on two modes of the low-k sample**, in both paths:
  $k=3.063$ at 2.2e-4 and $k=3.398$ at 1.6e-4, against 1e-4. Every other
  mode, and (i-a), (i-b) and (l), pass. The score is P1-T's.
- **F12** drawn from D52's record; two notes moved off the curves, (b)'s
  above them right of $\ell=30$ and (e)'s on the side the ratio leaves
  empty. The furniture check is clean.
- **On the PI's machine (AMD)**, `slot_split`, a frozen control
  configuration, moved by 1.0e-7 of its largest against 1e-7. It holds here
  on the same code: the solver's adaptive steps differ by machine at that
  level. Recorded, not changed.
- Supplement v1.6.13's PDF rebuilt on the regenerated figures (150 pp., 0
  errors).

### D52 records (w3) and the change itself; D50 printed as an upper bound

- **D52**: (w3) recorded beside (t1), on the whole-sky remapping: the spectrum
  at $2A_s$ less twice at $A_s$ departs from twice the change by the
  remapping's higher orders. Both measure the orders beyond the second, (t1)
  by scaling $\psi$ and (w3) by scaling $A_s$; with one next order alone
  (w3) in (t1)'s measure is $8/3$ of (t1). On the regeneration's record it is
  $1.14\times10^{-2}$ of $C_\ell$, $9.3\times10^{-2}$ in (t1)'s measure,
  2.47 times (t1): the two routes agree. The record now carries
  $\Delta C_\ell$ itself on Planck at every $\ell$ to the top (rows `delta`),
  so its zeros are read from the bundle, and says that CAMB enters only
  (t3), as a check on the bundle's own inputs.
- **D50** is printed as an upper bound falling with the split, below its
  16-shell value with 4 and 8 beside, and states that the recombination shell
  is lensed at $\chi_*$ in both the record and the production, so the
  visibility's own width in distance is not in it.

### D44's report reads its cache inside `with`

- **The regeneration's run stopped at D44's report**: T-220's closing put the
  cache in a `with` block, and the report still read the slots and the
  identity's column from it after the block had closed it. Every read now
  happens inside the block. Its computation is unchanged; its stamp moves, so
  D44's three backgrounds are recomputed with the rest of the run.

### v1.6.0's remainder, recorded beside the drift (D53)

- **`scripts/diagnostic_d53_the_remainder.py`**, against P1-T's specification
  registered in supplement v1.6.13; its operator is in the diagnostic, so no
  file under `functions/` moves and the regeneration's stamps hold. On Step 1's
  eighteen pairs, in both orderings and summed: the time delay L3, the
  expansion L1, the redshift L2, the Thomson products T1--T6 and the observer's
  conversion, carried in $Y$ with its monopole and projected along the ray with
  $W$, each as a share of the drift's largest angular amplitude, the total split
  at $2\eta_*$. Recorded, not gated.
- **The first-order field with its monopole**: $Y=-(F+\Phi_A)$, the three
  slots' field less its by-parts end point. Measured: the restored monopole
  meets the solve's $\delta T$ to $8\times10^{-4}$, weighted by the visibility;
  its dipole is $i\tau_1\hat{\mathbf k}$ and its quadrupole the solve's $\tau_2$, and
  $\mathbf v_B=iv_b\hat{\mathbf k}$. The record's drift is D49's to $4\times10^{-11}$ in
  both orderings.
- **What it records.** The time delay leads, as the page expected: summed over
  the orderings, the remainder is L3 to within $4\times10^{-3}$ to
  $7\times10^{-2}$ of the drift, and L3 runs from $4\times10^{-3}$ (the
  shortest lens mode, aligned) to $1.2$ (the longest, at right angles). The
  products that depend on the variable are large one ordering at a time (L2
  to $1.2$, the conversion to $0.34$) and cancel in the sum. T1--T6 reach
  $2\times10^{-2}$, and the conversion $0.34$: both above the page's estimates.
- **The remainder is the summed cross field**, as P1-T's reading of the record
  set it: the report prints it first, each ordering's shares beside it as
  recorded, and the caveat that the part other than the time delay depends on
  the variable at the level of the excluded terms and is indicative. The
  header states the products as $O(\varepsilon^2)$ products of two $O(\varepsilon)$
  quantities. The numbers are unchanged.
- **`tests/test_remainder.py`**: T1--T5 are the boosted Thomson term's mixed
  second difference (P1-T's check, replayed), and the table D53 integrates is
  those products on a plane wave. Wired into `run_all`.

### v1.6.0's regeneration list: (o) at full scale, D48's sample and quote, F6's title

- **`scripts/check_containment.py`, gate (o) at full scale.** S24's interface
  computes each background's unlensed spectrum, both threadings, at F9's
  multipoles on F9's grid, and must equal F9's record bit for bit on the same
  machine; F9 computes the released line of sight as v1.5.1 did. On a reduced
  grid ($k\le25$) all three backgrounds and both threadings agree bit for bit.
  Chunked for the run package. F9 itself is unchanged, so D15 and D37, F9's
  frozen diagnostic variants, stay as they are.
- **D48**: score (ii)'s sample gains every mode of F9's grid below $k=30$ (90
  modes), as supplement v1.5.6 registered for this regeneration; and gate (l)
  is read from D47's stamped record, refused if D47's sources have moved,
  rather than quoted in D48's text.
- **F6's title**, in its caption and its figure: *The cost of two
  approximations and one printed error*.

### v1.6.0's principal figure, F12, and the CAMB lensing reference

- **`scripts/figure_f12_principal_figure.py`**, the accepted draft built on the
  records: (a) the spectrum, unlensed and lensed, against CAMB and CLASS, with
  the frame inset (D44's three slots, the lensed spectrum in both threadings,
  the five-term assembly); (b) what is recovered at $\bar f_2=\tfrac1{10}$ and
  $\tfrac14$ against the CLASS--CAMB floor; (c) the change lensing makes beside
  CAMB's, the difference inset; (d) the simulated sky; (e) the deflection's two
  halves and their ratio. It draws D52's record and refuses one D52's sources
  did not compute; its furniture check fails the run on any label touching a
  line. `captions/F12-principal-figure.md`; wired into run_all.
- **`scripts/make_lensing_reference.py`**, ring-fenced as the 5b reference is:
  `reference/camb-lensing-v1.6.0.csv`, CAMB's unlensed and lensed TT and
  $C^{\phi\phi}_L$ for criterion 5b's cosmology with lensing on and linear, the
  context (c) and (e) draw.
- **`interface.Transfer.values_cdm`**: the CDM frame's transfer, kept, so D52
  scores (s)'s production clause, the lensed spectrum in both threadings.

### v1.6.0, Step 2 on the production route (D52); the interface in chunks

- **`interface.transfer_chunk` and `transfer(chunks=...)`.** A transfer runs on
  several workers: each chunk computes every $n$-th mode of the same plan, and
  `transfer` assembles them, refusing a chunk of another computation, overlaps
  and gaps; assembled, it is the single-worker transfer bit for bit. `transfer`
  is now its plan, its modes and its certificate, one definition each.
- **D52**, `scripts/diagnostic_d52_the_lensed_spectrum.py`: PLANCK's lensed
  spectrum through S24 on F9's grid at $\bar f_2=\tfrac1{10}$ and $\tfrac14$,
  scored on gates (t1), (t2), (t3) (CAMB's all-orders correlation-function
  method on the same inputs, as context code where installed), (u), (v) from
  the production's top raised by half, (w1) and (w2). Chunked for the run
  package. It records the deflection's two halves, $\Phi_A$ alone and
  $-\Phi_H$ alone, which F12's panel (e) draws: `transfer(halves=True)` stores
  them beside the lensing potential, from the same modes, summing to it.

### v1.6.0, Step 3: the frame relabelled at second order, built (D51)

- **`functions/spectra/frame_control.py`.** The CDM threading's drift from its
  three parts, never as the Newtonian drift plus their difference: the shear,
  $(\sigma^C\mathbf e)_\perp\cdot\partial_\mathbf e\tau$, from Eq. (72)'s three
  aberration rows kept apart and summed; the sections' conformal factor,
  $\Phi_C=\Phi_H+\mathcal Hv_c/k$, through Eq. (53)'s rows with
  $A\to-\nabla\Phi_C$; and the sections' tilt against the chart,
  $-\mathbf v_\perp\cdot\nabla\tau$, in direction space. $v_c$ is the solve's CDM
  velocity relative to the Newtonian frame. The receiver's relabelling is
  Eq. (75)'s rows at $\eta_0$, and the emitter's term the relabelling at the
  emission event of the Doppler slot and the in-scattered quadrupole.
- **Eq. (72)'s rows in closed form**: from source rank $n$, with
  $X=(\sigma\mathbf r)\cdot\nabla P$, $Y=\sigma_{bc}\partial^b\partial^cP$ and
  $Z=\sigma_{rr}P$ reduced to their harmonic parts by $\nabla^2Z=4X$,
  $\nabla^2X=2Y$; summed they are $(\sigma\mathbf e)_\perp\cdot\partial_\mathbf e F$
  to $10^{-12}$ (`tests/test_frame_control.py`), and the rank-preserving row is
  needed.
- **D51**, `scripts/diagnostic_d51_the_frame_control.py`, scores (s) on Step 1's
  pairs in both orderings, with the control (the relabelling switched off), the
  two recorded controls (the tilt off; the Newtonian sections), the CDM drift on
  the temperature mode's CDM dipole, the three pre-checks, and one pair with the
  time grid halved.

### v1.6.0, Step 2's source-distance record (D50), and D49 in both orderings

- **`functions/spectra/lensing.py`: Eq. (90) for two sources lensed by two
  potentials.** `cross_second_order_change` takes the sources' cross spectrum,
  the deflections' cross spectrum and each source's own deflection variance at
  zero lag (`deflection_variance`): the gradient term reads the deflections'
  cross correlation at the separation, the two curvature terms each source's
  own variance. With one source and one potential it is
  `second_order_change` to $10^{-14}$; its rotation matrices are held for the
  calls of one record, so a call costs a hundredth of the remapping's.
- **`functions/spectra/source_distance.py`.** The sky split by where the line
  of sight lays it down: the recombination shell, to where all but $10^{-2}$ of
  the visibility is behind ($\chi=3.08$, within 1.5% of $\chi_*$), lensed at
  $\chi_*$ as the production lenses it; then late shells equal in $\chi$ to the
  observer, each lensed by its own $\psi_s$ at its middle, at three levels,
  4, 8 and 16. The shells are `three_slots`' own accumulation in the Newtonian
  threading and sum back to the released transfer to $10^{-14}$; one solve per
  mode serves the shells and every lensing distance.
- **D50**, `scripts/diagnostic_d50_the_source_distance.py`, records the
  difference from the production's single remapping over $\ell=2$ to 1000 as a
  share of $C_\ell$, registered as recorded and not gated, expected below
  $10^{-3}$; beside it the split's three levels, the top tenth of the modes left
  out, and the late shells' spectra cut at $\ell=600$. Its chunks run on the
  PI's machine.
- **D49 in both orderings.** The eighteen pairs are scored also with the roles
  swapped (`drift_control.PAIRS_SECOND`), the drift's second ordering;
  (q) and (r) are registered on the first, the second recommended. The row
  that read the whole sky's gradient with $-\Delta\mathbf e_\perp$ is labelled the
  reading v1.6.9 withdrew, and the registered second form, the whole sky's
  gradient with $-(\Delta\mathbf e_\perp-\boldsymbol\alpha_s)$, is recorded beside
  it.
- **`interface.environment` and `interface.mode_grid`**: the transfer's
  environment and grid of modes, now shared with the record.

### v1.6.0, Step 1: the seamless control, built and scored (D49)

- **`functions/spectra/drift_control.py`.** The pair's first-order field at the
  time of the ray is the integral solution in direction space, the released
  three slots with the end-point moved from $\eta_0$ to $\eta_r$: its Legendre
  projection is `three_slots` at $\eta_r$ to $10^{-9}$, and it never reads the
  hierarchy's late multipoles, which its closure at $\ell_{\max}=32$ spoils
  after the free-streaming front passes. In the Newtonian threading $C_2\equiv0$,
  so the slots' end-point terms are a monopole the drift cannot see.
- **The drift from Table I's aberration rows**, Eq. (53) with $A\to G$, on the
  field's PSTF amplitudes and contracted back to direction space. The rows'
  $(G\cdot\mathbf e)$ parts cancel order by order and their transverse parts sum to
  $\partial_\mu F$: the multipole form is $G_\perp\cdot\partial_\mathbf e\tau$. The
  PSTF identity the rows are reduced by is checked against a spherical-harmonic
  projection.
- **The second-order field** is the drift's integral solution along the ray,
  and **(q)'s target** each source lensed by its own $\psi_s$ with the
  aberration at emission. Exchanging the two integrals makes them one, with the
  first term's gradient through the source's position; the full angular
  gradient adds $-\boldsymbol\alpha_s\cdot\partial_\mathbf e\tau_s|_{\rm intrinsic}$
  and misses by 1 to 5% (recorded; the reading is P1-T's).
- **D49**, `scripts/diagnostic_d49_the_drift_control.py`, scores the eighteen
  pairs named before the run ($k_T\in\lbrace15,30\rbrace$, $k_L\in\lbrace3,10,30\rbrace$, three
  angles) on (p), (q), (r), (v) and the negative control, by the angular
  amplitude over the control's range of $\ell$. Its pairs checkpoint outside the
  tree, so the run package spreads them over the workers.
- `tests/test_drift_control.py`, six checks on a small pair.
- **Every stamp moves**: this rides v1.6.0's regeneration with the rest of the
  held stack. The remainder (§1b) and Step 3 follow.

### F6's third series named for what it measures: B-18's cost

- `scripts/figure_f6_approximations.py`: the series that drops (153)'s
  $-aH\Phi_A$ is labelled B-18's cost, not the small-scale approximation, since
  B-18 rules the term out of the $1+3$ equations and (153)→(154) is exact. The
  measurement is unchanged. A changed generator moves F6's stamp, so this rides
  v1.6.0's regeneration; A-4 and F6's caption say the same.

### v1.6.0, Step 2 in S24: the spectrum lensed after the primordial step

- **`spectrum` lenses** where the transfer carries the lensing potential, and
  returns three spectra, named as the registration reads them: `unlensed`;
  `lensed`, the remapping to all orders in the deflection's dispersion, the
  production route; and `second_order_change`, Eq. (90)'s change, first order in
  $C^\psi$. One remapping gives both changes (`lensing.remap`, one pass;
  `lensed_change` and `second_order_change` read it). `quadratic`, `quartic`
  and `total` are gone: only the second-order change is quadratic in $A_s$, so
  the old names said something false of the lensed spectrum.
- **The remapping's inputs** at every multipole to 2000, splined in $D_\ell$ and
  $[L(L+1)]^2C^\psi_L$ from the transfer's samples, `TEMPERATURE_SAMPLE` (every
  15 above $\ell=40$; 147) and `LENSING_SAMPLE` (every 25; 95). With the lensing
  potential, `transfer` takes temperature multipoles to 3000
  (`LENSING_L_RANGE`); those above 1000 are the remapping's inputs only, and
  `spectrum` returns nothing there.
- **The interpolation measured, not assumed.** `transfer` records in the
  certificate, as `lensing_interpolation`, the change at the outputs with every
  second sample of both inputs dropped, worst over $n_s=0.80$, Planck's and
  1.40 at $A_s=2.1\times10^{-9}$; `spectrum` scales it to the $A_s$ asked for,
  since the lensing's share of $C_\ell$ is linear in $A_s$, and raises above
  $2\times10^{-4}$ of $C_\ell$. On CAMB's spectra over that range the measure is
  $2.8$ to $4.5\times10^{-5}$ and the full sampling's own error $1.9$ to
  $5.6\times10^{-6}$: the measure overstates it eight- to fourteenfold.
- **Gates (w1) and (w2) are identities of the code, tested.** The lensed
  spectrum at $2A_s$ is twice the remapping, by $C^\psi$ at $2A_s$, of the
  unlensed spectrum at $A_s$, to $10^{-10}$ of $C_\ell$: the remapping is linear in
  the temperature's spectrum. The second-order change at $2A_s$ is four times
  that at $A_s$: it is bilinear. (w3), the higher orders, is the lensed less
  the unlensed less the second-order change, recorded.
- **Cost:** a lensed `spectrum` call takes about 2 s, the remapping to 2000; an
  unlensed one, milliseconds.
- The certificate's `damping_at_k_max` is described as what it is, the
  envelope's estimate of the diffusion the hierarchy has done by the grid's top,
  applied nowhere. The $n_s$ test covers $C^\psi$.
- **Every stamp moves**, as any change under `functions/` moves them: this rides
  v1.6.0's regeneration with the rest of the held stack.
  `tests/test_interface.py`, 40 checks; `tests/test_lensing.py`, 9.

### v1.6.0, Step 2 begun: the lensing potential from the bundle's own potentials

- **The remapping**, `functions/spectra/lensing.py`: the temperature
  spectrum lensed on the full sky through the correlation functions, exact in
  the deflection's dispersion $\sigma^2(\beta)$ and to second order in its
  anisotropic part, the change integrated back on Gauss--Legendre nodes over
  the whole sphere with the unlensed part subtracted first. Every Wigner $d$
  comes from its recurrence. **It is CAMB's method, independently written:** on
  the same inputs (the reference cosmology's unlensed $C_\ell$ and linear
  $C^{\phi\phi}_L$ to 1500), it agrees with `camb.correlations.lensed_cls` on the
  whole sphere to $1.6\times10^{-10}$ of $C_\ell$ at $2\le\ell\le1000$.
- **Measured on those inputs:** the variance, $\sum(2\ell+1)\Delta C_\ell$ over
  the inputs' range, is $-9.8\times10^{-4}$ of $\sum(2\ell+1)C_\ell$ with inputs to
  1500, $-5.7\times10^{-4}$ to 2000 and $-2.8\times10^{-4}$ to 2500, the power
  carried past the top; inputs to 2000 move the change at $\ell\le1000$ by
  $1.1\times10^{-4}$ of $C_\ell$ against 2500, inputs to 1500 by
  $9.6\times10^{-4}$. Halving $\psi$ moves the change from a quarter by at most
  0.49% of its largest value, and pointwise by up to 29% where it crosses zero,
  near $\ell=648$: the next order in $C^\psi$ there is as large as the first.

- **`transfer(..., lensing_ells=)`** computes the lensing potential's transfer
  beside the temperature's, Paper 1's (87) with both halves:
  $T^\psi_L(k)=-\int d\eta\thinspace\frac{\chi_*-\chi}{\chi_*\chi}(\Phi_A-\Phi_H)j_L(k\chi)$
  between the observer and last scattering. Each mode is solved once and the
  solve is shared (`coefficient_sets(..., history=)`), so the temperature and
  the lensing are the same mode's; the temperature is unchanged, bit for bit,
  against F9's path.
- **Its own Bessel table, four times finer.** The kernel's $1/\chi$ weights
  the observer's end, where $x=k\chi$ is small and the temperature's table is
  good to $10^{-3}$ for $j_2$; at 48 points per period it is good to $10^{-5}$,
  checked against direct evaluation.
- **`spectrum` returns $C^\psi_L$** at the same $(A_s,n_s)$ with its own
  truncation sensitivity, recorded and not yet refused: the remapping that
  reads it is next. Against CAMB 2.0.5's linear $C^{\phi\phi}_L$ for the
  reference cosmology, a prototype on $k\le200$ gives 0.994 at $L=2$ and 0.87
  at $L=100$, and the deficit is the grid: the value still rises 0.8% and 12%
  between $k\le150$ and $k\le200$. The release grid runs to 1500.

### T-220 corrected where it lives: every resumed cache is closed before it is replaced

- F9, F10, D44, D46 and D47 resume from a cache and checkpoint by replacing
  it. Each now reads the cache inside `with np.load(cache) as held:`, so no
  handle is open when the replace comes and a run restarted on Windows carries
  on past its first checkpoint. D44's report reads its cache the same way.
- The run package's `sitecustomize`, which read each `.npz` into memory to
  work around this without touching a script, is no longer needed by these
  five. The correction waited for this regeneration because a changed script
  changes the stamp of what it made.

### S24's interface, in code (option (a), the PI, 12 October)

- **The released spectrum as two calls**, `functions/spectra/interface.py`:
  `transfer(model, configuration=, ells=, k_max=)` solves once per background,
  and `spectrum(transfer, a_s=, n_s=)` is (188)'s quadrature against a stored
  transfer, under a millisecond. $A_s$ and $n_s$ enter nowhere in the solve, so
  a fit that holds the background fixed pays for it once.
- **Every result carries what produced it.** A certificate measured on the run:
  the $k$ and $\eta$ grids' samples per period (T-56, T-3), the diffusion
  weight left at $k_{\max}$, and the two frames' agreement from one solve, the
  assembly's own falsifier. A configuration required at the call, `RELEASED`
  being F9's path, with the computation modules' run-time controls recorded
  beside it and the diagnostic ones refused (V14). Provenance: the digest of
  `functions/`, the commit, the configuration's digest.
- **$A_s$ is Planck's**, the curvature amplitude at the pivot
  $0.05\thinspace{\rm Mpc}^{-1}$: the transfer's potentials are $\Phi=1$ in the matter
  era as $k\to0$, $\tfrac35$ of the curvature perturbation, and its $k$ is in
  $H_0/c$, so (186)'s amplitude is $2\pi^2(\tfrac35)^2A_sk_p^{1-n_s}$
  (`primordial_amplitude`). Measured, not assumed: a release-scale PLANCK
  transfer at $A_s=2.1\times10^{-9}$ gives $C_\ell$ in $(\delta T/T)^2$ within
  $10^{-3}$ of CAMB's reference spectrum at $\ell=2$ to 30. Lensing needs the
  physical amplitude, because its size is the potentials' own.
- **An envelope that raises**: multipoles 2 to 1000, $0.80\le n_s\le1.40$, a
  positive finite $A_s$, the three backgrounds F9 validates, and a $k$ grid
  converged over the multipoles asked for, measured on the output by dropping
  its top 10% (T-16).
- **The quartic has its place and waits for v1.6.0's lensing.** Lensing makes
  the observed $C_\ell$ quadratic in $A_s$, so it acts after the primordial step:
  `spectrum` returns the quadratic, the quartic and their sum, formed here.
  Until v1.6.0 computes it the quartic is `None`.
- **A checkpoint closed before it is replaced.** A transfer can save its modes
  and resume when the code and the configuration match; the file is read with
  `with`, so Windows can replace it (T-220's cause, not repeated here).
- **One definition of the code.** `functions/provenance.py` holds the walk of
  `functions/` that the stamps and the interface both digest;
  `scripts/_fingerprint.py` now calls it, the digest unchanged in definition.
- **Every stamp moves**, as any change under `functions/` moves them: this
  lands with v1.6.0's regeneration. `tests/test_interface.py`, 28 checks.

### Supplement v1.6.13: the remainder's record named before it is built
- **The variable:** the brightness against the background monopole,
  $Y=\tfrac14(\Pi/\bar\Pi_\varnothing-1)$, whose first order is the solver's
  $\delta T/\bar T$ with its monopole; Paper 1's Eq. (16) holds for it as
  printed, and the normalisation to the observed monopole enters once, at the
  observer.
- **The products:** the expansion with the lapse, the redshift with $A_a$,
  **the time delay** (the coordinate speed of light $1+\Phi_A-\Phi_H$), and
  Thomson's products from the boosted baryon-frame term, **the rate's lapse
  and electron density** among them. The time delay and the rate were
  missing from v1.6.6's list. Thomson's products are checked against the
  exact boosted term and in the tight-coupling limit.
- **Outside v1.6.0:** every product acting on the background brightness, and
  the second-order field's own scattering. The time delay is expected to lead
  on the long lens modes at field level. Nothing is gated.

### Supplement v1.6.12: (s)'s control given its own gate; Paper 1's source boundary moved to v1.6.0
- **(s)'s control.** As written in v1.6.10 it required the unrelabelled
  difference to equal the receiver's term less the emitter's, which is (s)
  rearranged. Its gate, named before the regeneration runs it: unrelabelled,
  the CDM drift misses the Newtonian one by more than ten times (s)'s
  tolerance on every pair, each miss recorded beside the receiver's term; a
  pair that falls short is reported, never passed.
- **The two-pair prototype**, recorded beside the estimates: (s) to
  $9.7\times10^{-7}$ and $6.8\times10^{-6}$ of the drift, falling by four as the step
  halves; the control misses by 0.93 and 1.64 of the drift (estimated 0.3 in
  direction space); the emitter's term $0.7$–$1.1\times10^{-3}$, about ten times
  its estimate; the tilt off 0.18, the Newtonian sections 0.40–0.44.
- **Paper 1's source boundary** moves from v2.0.0 to v1.6.0: v1.1.6 (arXiv v4)
  for the tags v1.0.0 to v1.6.0, v1.2.5 (arXiv v5) from v1.7.0-dev on, in the
  supplement, the README and the source catalogue together.

### Supplement v1.6.11: (s)'s two-part sections cited to Paper 1's second frozen edition
- The tilt that v1.6.10 named is the change of free streaming that Paper 1's
  v1.2.5 states in its Sec. VI (a change of threading redistributes angular
  transport between the kinematic couplings and free streaming, the Gauss
  relation acquiring a shear contribution) and proves exactly in its App. I
  (Eqs. (I4), (I7), (I8)). v1.1.6 carries the same content in its pointwise
  argument and App. D without naming the term.
- The editions paragraph records this as the place v1.6.0 cites v1.2.5 by its
  own numbers.

### Supplement v1.6.10: (s) clarified before Step 3 is built
- **The CDM threading's sections have two parts.** Carried in the chart the
  first-order field is computed in, the CDM drift is the shear's aberration
  (all three rows of Paper 1's Eq. (72)), the sections' conformal factor
  $\Phi_H+HV$ from the Gauss relation with the CDM shear, and the tilt of the
  CDM rest spaces against the chart, $-v_\perp\cdot\mathrm D\tau$, which has no
  row because it is a term of the chart. Without the tilt a correct build
  fails (s) by about the relabelling's size.
- **The input** is the Newtonian first-order field for both drifts; the CDM
  frame's dipole brings terms bounded in $\ell$ but not in amplitude
  ($|v_c|=1.117\thinspace k|\Phi_A|$ today), which cancel only with the rest of the
  second-order transformation.
- **The target is exact:** the receiver's relabelling less the emitter's, the
  second near $10^{-4}$ of the drift. **The control** must find the
  receiver's term, $0.298$ of the coherent deflection at every $k$ on the
  bundle's modes; the tilt and the sections' $HV$ switched off are recorded
  as two further controls.

### Supplement v1.6.9: (q)'s first term clarified and the key figure registered, before either is built

- **(q)'s first term.** Exchanging the drift's integral along the ray with the
  sources' gives the switched field as $\boldsymbol\alpha_s\cdot\nabla^{\rm pos}_\theta\tau_s
  -\Delta e_\perp\cdot\partial_e\tau_s|_{\rm intrinsic}$, the first gradient through
  the source's position. Against the whole-sky remapping, which moves the
  source's direction dependence by $\boldsymbol\alpha_s$ too, the second term is
  $-(\Delta e_\perp-\boldsymbol\alpha_s)\cdot\partial_e\tau_s|_{\rm intrinsic}$, and that is
  the aberration at emission the remainder carries. Read with the remapping's
  first term and $-\Delta e_\perp$ together, the target counted $\boldsymbol\alpha_s$
  twice on the Doppler dipole and the quadrupole: on three of the control's
  pairs a correct field misses it by 2.0, 5.0 and 0.96% of the drift's
  maximum, against $2\times10^{-14}$ as now stated.
- **The key figure, registered before it is drawn:** what each of its
  five panels shows and may claim, and which gate it displays. None is a new
  prediction; (a)'s inset is first order until (s)'s production clause joins
  it at the release; (b) is v1.5.1's unlensed recovery, with no cause named
  above $\ell\simeq720$; (e)'s halves are the Newtonian threading's split.

### Supplement v1.6.8: (v)'s baseline and its inputs named before the build

- **The inputs of v1.6.7's readings, named.** They are CAMB's
  correlation-function method on Planck 2018's parameters with CAMB's
  defaults: $\tau=0.0544$, one massive neutrino and halofit's nonlinear
  $C^{\phi\phi}_L$. On the bundle's reference inputs, which carry none of the
  three, the same method gives $1.92$, $2.15$ and $1.62\times10^{-4}$, and the
  remapping gives the same: one method, two sets of inputs.
- **(v)'s baseline.** Raising the top by half is scored from the production
  range, whose top the record states as a number: the readings do not fall
  over the three tops tried, so the baseline is part of the criterion.
- **Recorded:** with the nonlinear $C^{\phi\phi}_L$ on the reference inputs the
  reading is $3.9$ to $4.7\times10^{-4}$, inside $5\times10^{-4}$ narrowly; it
  is for the release that brings nonlinear lensing, since v1.6.0's potentials
  are linear.
- **F6's caption lands, and the evidence page with it.** Restated in
  `captions/F6-approximations.md` beside A-4: its third series, once named the
  small-scale approximation, is the cost of (153)'s printed $-aH\Phi_A$, which
  B-18 rules out of the $1+3$ equations. The README's row says the same. The
  figure's own legend and title change with v1.6.0's regeneration.

### A-4 restated: `expansion_coupling=False` measures B-18's cost, not an approximation

- `provenance/SOURCE-APPROXIMATIONS-v1.md`, A-4: the switch that drops (153)'s
  $-aH\Phi_A$ was recorded as making the small-scale approximation (§5.5.4)
  measurable. B-18 rules the term out of the $1+3$ equations (the commutator's
  $H\tilde A_a$ in (147) is cancelled by the lapse term in the expansion
  gradient), so (153)→(154) is exact and the switch measures the cost of a
  printed error. The measurement stands; its name does not. F6's caption
  follows in the supplement's next edition, which regenerates the evidence
  pages from it, and F6's legend with v1.6.0's regeneration.

### Supplement v1.6.7: (v)'s input range restated before the build

- **(v)'s input range, beside v1.6.4's statement.** At $10^{-4}$ standard
  lensing fails it at every range tried: on CAMB's Planck spectra, all
  orders, raising the top of the inputs by half moves the lensed spectrum over
  $2\le\ell\le1000$ by $1.7$, $1.8$ and $1.6\times10^{-4}$ of $C_\ell$ from 2000,
  2500 and 3000, mostly from the deflection's power above the cut. Restated:
  less than $5\times10^{-4}$, half of (t3)'s tolerance, the half (t3) cannot
  see; the production's value recorded.

### Supplement v1.6.6: Step 1 clarified before it is built

- **What the drift acts on.** After decoupling the drift reads the
  first-order field's direction dependence at the time of the ray, up to
  $\ell\simeq k(\eta-\eta_*)$. The bundle's hierarchy, closed at
  $\ell_{\max}=32$, returns the released radiation's front down the ladder
  once it reaches $\ell_{\max}$, so Step 1 reads the integral solution at the
  time of the ray, or a hierarchy carried well above $k\eta_0$, never the
  closed hierarchy's own late multipoles.
- **The remainder's scope.** Step 2 leaves the bounded remainder to the
  hierarchy: its products of two first-order quantities are recorded on the
  control, and production forms no $\mathcal O(\varepsilon^4\ell^0)$
  contribution to $C_\ell$. The second-order kinematics on the background
  brightness, the second-order integrated Sachs–Wolfe and Rees–Sciama terms,
  need the second-order field equations and lie outside v1.6.0.
- **(q) and (r).** The drift, integrated along the ray, gives the
  remapping's first term and the aberration at emission (Paper 1's
  Eqs. (55) and (68)); switching it moves both. (q)'s target now includes the
  aberration at emission, and (r)'s each half's two terms; as first written a
  correct build could fail (q) at the control's lowest multipoles.

### Supplement v1.6.5: (t1) restated before the build

- **(t1), restated beside its original.** As registered it fails for
  standard lensing itself: where $\Delta C_\ell$ changes sign the second order
  in $C^\psi_L$ is comparable with the first, and the floor of $10^{-3}C_\ell$
  does not exclude those multipoles. On CAMB's own spectra for Planck's
  parameters, all orders, halving $\psi$ moves $\Delta C_\ell$ from a quarter by
  up to 17% at $\ell=730$, beside a zero at 735. Restated against the change's
  own size in $D_\ell$, so that the acoustic scales set it: the largest
  departure below 5% of the largest quarter-change over $2\le\ell\le1000$.
  The same spectra give 3.0%. In $C_\ell$ the maximum would fall at $\ell=2$
  and the test would not see the acoustic scales.

### Supplement v1.6.4: three readings of v1.6.0's test, before the build

- **(w1) is scored through the remapping's linearity** in the unlensed
  spectrum, which makes it exact on the production route with no second
  route: the lensed spectrum at $2A_s$ equals twice the remapping, by
  $C^\psi_L$ at $2A_s$, of the unlensed spectrum at $A_s$, to $10^{-10}$ of
  $C_\ell$. A lensing folded into the transfer fails it.
- **(t3)'s reference is named**: CAMB's full-sky correlation-function method,
  in its all-orders form, run on the bundle's own unlensed spectrum and
  $C^\psi_L$ as context code, as criterion 5b runs CAMB and CLASS. The
  identification of $\psi$ with CAMB's lensing potential is stated with its
  order.
- **(v) gains the input range.** The remapping's inputs extend beyond
  $\ell=1000$, and the lensed spectrum over $2\le\ell\le1000$ moves by less
  than $10^{-4}$ of $C_\ell$ when their top is raised by half. (t3) cannot see
  a short input range, because its reference takes the same inputs.
- `tests/frame/conformity.py`: a comment cites the split's guards by commit.

### Supplement v1.6.3: (w) restated before the build, and D41 beside D36

- **Gate (w), restated beside its original, before any of v1.6.0 is built.**
  As registered it asked the lensed spectrum at $2A_s$, less twice that at
  $A_s$, to equal twice the change at $A_s$, to $10^{-10}$ of $C_\ell$. That
  holds only for a change exactly quadratic in $A_s$, which the remapping
  carried to second order in the deflection is. The production route remaps the whole sky
  and is held to the correlation-function method, so its change carries
  $A_s^3$ and higher powers, and a correct build would fail the original by
  the third order. (w1) now scores the factorisation against the production
  route at $2A_s$ and at a second $n_s$; (w2) scores the quadratic scaling on
  that truncation, with the lensing folded into the transfer as
  its negative control; (w3) records the higher orders, which (t1) bounds.
- **D41's answer beside D36's measurement** (T-179). The Newtonian maximum of
  the (102) assembly survives a step of one multipole, at 59.81 against 60.65
  on D36's grid, with the CDM-frame peak unchanged to six figures. The
  sentence that left the question open is replaced, and both records stay
  frozen.

### The tip streamlined, the second pass (P1-T's rulings, 16 December)

- **D33 and D34 retire**, generators, records and grid entries: neither the
  supplement nor the README cites them, and D35 names D34 in prose and reads
  nothing of it. The harness runs two diagnostics fewer.
- **D36 and D41 become frozen records.** Both measured the (102) assembly
  v1.3.0 replaced; the supplement cites D36's record and a test reads D41's,
  so the records stay and their generators retire. They predate stamps, so the
  gate lists them as frozen and unstamped (`FROZEN_UNSTAMPED`) rather than
  invent a stamp for them. Nothing now awaits a ruling.
- **A live diagnostic is cited by the supplement or the README.** The README's
  tables cite the 21 the supplement does not, and the gate now counts both; one
  cited by neither is reported for a ruling. `provenance/RETIRED-v1.md` has the
  four new rows.

### The README states Paper 1's versions once

- **How to cite the versions** is the opening note, in one sentence, in
  order: v1 and v2 the legacy work, v3 the correction, v4 Paper 1, v5 Paper 1
  extended.
- **Which edition each release line computes from** is the paragraph beside
  `source/` under *Repository structure*, with what the extended edition adds,
  and that the sources of later lines are frozen there as each is
  registered.
- The Lean certification's two links and the citation table's row for the
  paper say no more than the link and the pointer.

### Supplement v1.6.2: v1.6.0's test, registered before any of it is built

- **`sec:v160-construction`**, a new piece in
  `supplementary-materials/part-II-physics/a-temperature/`, read against Paper
  1 v1.1.6. It tells apart the two things the antecedent's §5.5 discards:
  the $\mathcal O(t_c\varepsilon)$ term of the oscillator, which v1.5.0's
  transition carries, and the products of two first-order quantities, which
  are v1.6.0's. It writes the operator, Paper 1's Eqs. (19)–(22), with the
  sections' half of the deflection, Eqs. (57), (61) and (67). It divides it
  into the drift, taken as a remapping with both halves, and the bounded
  remainder, carried in the hierarchy. It states the three steps and the
  null, Paper 1 Sec. VII, and registers gates (n) to (w): the coefficients,
  containment, bilinearity, the deflection counted once, the two halves,
  frame covariance at one receiver, the null in $C_\ell$, polarisation held
  fixed, the closure, and S24's interface applying the lensing after $A_s$.
  Each gate carries its tolerance and its control, and the section says what
  a failure would mean.
- **`tests/frame/c18_second_order_operator.py`**, gate (n): the six kinematic
  coefficients of Paper 1's Eq. (16) derived from the Liouville operator by
  the Fischer decomposition on the sphere, at ranks 1 to 8 on every PSTF
  component and in closed form in a symbolic rank. MGE99's printed
  $-(\ell+2)$ is refused at every rank. It passes; `docs/THEORY-AUDIT.md`
  now reads 153 assertions across 18 instruments.
- **`sec:release-v160`** records the registration in the release sequence.
- **Paper 1's editions are stated once**, in *Current situation*: v1.2.5,
  arXiv v5, extends v1.1.6 by two results and corrects nothing, and is the
  source for the line after v2.0.0. *Purpose*, the scope and the Lean
  paragraph point there. The Lean certification is public and linked.
- **v1.6.0 is described by its terms** in *Future situation*; the
  frames section says v1.6.0 with its terms off returns v1.5.1, not v1.0.0.
- **The links show.** The contents, the cross-references and the citations
  are coloured links, and the repository and archive addresses are active.

### The tip streamlined, the first pass (the PI, 15 December)

- **The tip carries the current physics, its evidence and how to run it.**
  Every release is a tag with an archived zip and a DOI, and this changelog,
  `provenance/` and git keep the rest. What leaves the tip is listed in
  `provenance/RETIRED-v1.md`, new and append-only, with the last tag that
  carries it.
- **Earlier releases' notes are kept together in `release-notes/`**, and the
  root carries the current release's alone (the PI). At each release the
  previous notes move there.
- **Retired:** `SUPPLEMENTARY-MATERIAL-v1.2.0.tex`, kept at the root as
  history; D38, D39 and D40, which the harness did not run and nothing cited,
  with their records and grid entries; and the test that read v1.0.0's notes
  for criterion 5b, closed on the bundle's own pipeline since v1.2.0 (S4c).
  `run_all.py` points at the release status, not those notes.
- **The rule is a check** (`check_the_tip_is_current`). Every diagnostic and
  figure generator runs in the harness. Every tagged record belongs to a live
  generator or a frozen record. The root carries the current release's notes
  and the live source only, and `release-notes/` the earlier notes and nothing
  else. Every D or F tag the supplement or the README
  cites runs, or is in the register, and nothing in the register is back.
  `tests/test_the_tip.py` plants each kind of clutter and the check refuses it.
- **Awaiting P1-T's ruling:** D36 (the supplement cites its record) and D41 (a
  test reads its record), neither run by the harness; reported now, and a
  release fails while either is undecided. The check also lists the live
  diagnostics the supplement cites by no tag, for P1-T to cite or retire.

### The README's opening, in its original form

- **The opening paragraphs take their original form back**, with the shorter
  text kept: the dev line and the last release together, the supplement's
  line, the citation, the citation note as a blockquote, the supplement
  linked on its own line, its source, and the Lean certification linked in
  the same form.
- **arXiv v5 is cited**, in the note and in the citation table's row for the
  paper, after the versions before it and in their order. It is Paper 1
  extended, not corrected: v1.2.5, frozen in `source/source-v1.2.5/`, adds
  the source-distance lensing bias and an exact covariant proof that the two
  threadings give one sky. This release line computes from v4. The Lean
  certification's second programme, in development, is written against v5.

### The README lightened, and the Lean certification linked

- **The header** states the release, the last release, the supplement and the
  paper, in thirty lines where it took sixty-four. Process detail leaves the
  README for the project's private planning record; the physics sections are
  unchanged.
- **v1.6.0 is described by its terms**, Paper 1's
  $\mathcal O(\varepsilon^2\ell)$ couplings: the products of two first-order
  quantities that the antecedent's linearisation drops. The header, the
  release table's row, the paragraph after it and *Future situation* had
  described it by $\tfrac25\mathrm D^c\tau_{ac}$ through the tight-coupling
  quadrupole, which is first order in $\varepsilon$ and which v1.5.0's
  tight-coupling transition already carries (`functions/spectra/transition.py`,
  the dipole row's $-\tfrac4{15}k\tau_2$).
- **Current situation** keeps each release's physics and loses the supplement
  editions' bookkeeping; *Implementation status* moves the photons' exit,
  fixed in v1.5.1, from the open list to the checked one.
- **The Lean certification of Paper 1** is public at
  `timgebbie/frame-covariant-cmb-lean`, and the header and the citation table
  link it. Its first programme is proved against Paper 1 v1.1.6 (arXiv v4).
  Nothing here rests on it.
- The binding decisions stay summarised, as the README test requires: S19 in
  one sentence, S27 in the list.

### Supplement v1.6.1: the split, a pure move

- **The single file becomes `supplementary-materials/main.tex` and 35
  pieces**, each a contiguous part of v1.6.0's file cut at a section
  boundary: `common/` (the front matter, the AI-use disclosure, the
  references), `part-I-purpose/`, `part-II-physics/` (`scope/`, `chain/`,
  `a-temperature/` for A-3 and A-5, `discussion/`), `appendices/` and
  `part-III-evidence/`. The master carries the comments, the preamble and the
  title page, and inputs the pieces in reading order; only it inputs prose,
  and every path is read from the root, under the guards of `438740e`.
- **The move is checked as a move.** The pieces concatenate to v1.6.0's body
  byte for byte; `scripts/_supplement.supplement_text` inlines them back to
  it; and the rendered text, by `pdftotext`, differs from v1.6.0's in the
  edition label alone, at the same 142 pages, so every label and reference
  holds. No content changes.
- **The rendering is `SUPPLEMENTARY-MATERIAL-v1.6.1.pdf` at the root**, and
  the single file v1.6.0 leaves the tree; the tag of each release freezes the
  source it carries. `SUPPLEMENTARY-MATERIAL-v1.2.0.tex` stays as history.
- **Conformity F and G read the whole document** through
  `scripts/_supplement.py` in either layout, where they had read the highest
  root `SUPPLEMENTARY-MATERIAL-v*.tex`, which after the move would have been
  the history file.
- **The README** points at the master and the root PDF, and its suffix
  paragraph says what S36 now freezes.

### Paper 1's v1.2.5 source, frozen (the PI, 12 to 15 December)

- **`source/source-v1.2.5/`**: Paper 1 at its v5 arXiv freeze, the source
  bundle `TG-FrameCovariantCMBR-v1.2.5-arxiv.zip` with its independent checks
  (`scripts/independent_checks_v1.2.5.py`, its results and the TikZ-checked
  record), registered in the immutable manifest beside v1.1.6's: six frozen
  files.
- **The source catalogue is no longer frozen.** `source/README.md` lists the
  frozen editions and the computational lines each one is the basis of, and
  is held by the ordinary manifests; only `source/source-vX.Y.Z/` is
  immutable. `make_manifests.py` registers a new frozen file and refuses to
  replace or remove a recorded one (`check_frozen_history`, tested in
  `tests/test_portable_manifest.py`).

### The gate and its test, under the split and the frozen v1.2.5 source

- **The stale-rendering test leaves its file where a rendering is carried,
  in both places.** It wrote beside the live rendering, which under the split
  is the root, where `.gitignore` keeps every PDF but the edition's own stem
  out of the bundle: the gate rightly had nothing to refuse, and the test
  failed on the split (P1-T's v1.6.1, built on the guards). It now leaves an
  old stem under `supplementary-materials/` and a stale edition at the root,
  checks that each is carried, and asks the gate to refuse each, in either
  layout. The gate's message no longer cites S36's root `.tex`.
- **The no-hardcoded-names gate does not read frozen editions.** The frozen
  v1.2.5 source added on 13 December writes the paper's own
  `CMBR-figures-v1.2.5.tex`, which the pattern took for a supplement include,
  so `main` failed hygiene from that commit. A file under
  `source/source-vX.Y.Z/` is the paper as submitted and is never edited
  (`make_manifests.is_immutable`), so it is not this gate's; the bundle's own
  code is still held, and a test holds both sides.

### The split's guards, before the move

- **The supplement is read as LaTeX reads it** (`scripts/_supplement.py`): the
  `\input` graph walked from the master, every path read from the bundle root,
  where the build runs `pdflatex`, and commented lines skipped. The build stages
  what the walk finds and stops on a dead `\input` by name (T-174's class, which
  read one file deep). `supplement_text` gives the document as one string, each
  prose piece inlined where it is read; on the single file it is that file, byte
  for byte, and the readers of it in `tests/` now take it.
- **The hygiene gate fails on an orphan, a dead `\input` and prose input by a
  piece** (T-50's class; P1-T's seam rule, plan section 4.2). Its staleness check
  reads the whole tree; on today's file it finds the same 22 inputs.
- **The split layout's edition, master and rendering** (`scripts/_versions.py`):
  once `supplementary-materials/main.tex` exists the edition is the one its
  `\date{Supplement vX.Y.Z ...}` states, it is the master, and the rendering is
  `SUPPLEMENTARY-MATERIAL-vX.Y.Z.pdf` at the root. `.gitignore` keeps that PDF
  and no other root PDF, the manifests count it a rendering, and
  `bump_release.py` edits the master by its path.
- `tests/test_supplement_tree.py` builds both layouts in a temporary tree,
  including a split document built end to end with `pdflatex`. The supplement's
  own build is byte-identical before and after.

### Supplement v1.6.0: the v1.6.0-dev line's first edition

- **The *Current* and *Future situation* state v1.5.1 as released** on
  10 December, and the v1.6.0-dev line as open; `sec:release-v151` records
  the release beside its score. No equation's content changes.
- **The second step's record in the radiation era says it is the record made
  when the step was built.** Its numbers are that run's: (e) to
  $3.2\times10^{-15}$, halving $\eta_i$ at $4.0\times10^{-7}$, the stress
  extremum $-0.0432$, and the energy constraint failing at 2 to
  $4\times10^{-4}$ with $\Phi_A=-\Phi_H$. Today's D46 reads
  $1.86\times10^{-15}$, $1.49\times10^{-7}$, $-0.0435$ and 2.7 to
  $5.7\times10^{-4}$, helium, A-5 and the photons' exit having moved them
  since.

### Opening v1.6.0-dev

- **v1.6.0-dev opens** (`scripts/bump_release.py --open 1.6.0`) on v1.5.1's
  tag: the three README labels, the release sequence's v1.6.0 row marked
  current, and this section. The header describes v1.6.0, the second order in
  the shear, measured as a difference against v1.5.1 at a fixed treatment of
  polarisation, with the null and the deflection counted once; `Last release:`
  describes v1.5.1 (the T-16 class: the script flips the version token, not the
  prose beside it).

## [1.5.1] — 2026-12-10

Tag `v1.5.1` on `d1067b8`. Archive `frame-covariant-cmb-reproducibility-v1.5.1.zip`, 367 files, SHA-256
`8faee4017f6a1336f28e5216d98e882711af864e6fa34cb305666d5c24c58c00`, the same file built on
Windows and on Linux (T-218).

### The release commit

- **The release status promotes v1.5.1's row from R to S**, with its module,
  its tests and its harness entry verified: the exit decided over a period
  (`functions/spectra/photon_exit.py`, D48). The registered test of
  `sec:release-v151` passes as supplement v1.5.6 scores it: (i) as restated,
  (i-a) and (i-b); (ii); (iii); (iv). 30 artefacts at S.
- **The status shows v1.5.1 (T-221).** `scripts/make_release_status.py`
  rendered its sections from a typed tuple that stopped at v1.5.0, so v1.5.1's
  row, at R and then S, never appeared in `provenance/RELEASE-STATUS-v1.md`;
  T-87's class a third time. The releases are now read from the register,
  in version order, and `tests/test_release_status.py` holds the file to it.
- **The labels**, by `scripts/bump_release.py --to 1.5.1`: the README's
  header, *Current situation*, "Released as", the three tag checks and the
  release-sequence cell; the supplement's computational label (v1.5.6 keeps
  its edition); `CITATION.cff`'s version and date; this heading. "Last
  release" carries v1.5.1's date and v1.5.0's descriptor, and the README's
  one prose "v1.5.1-dev" reads v1.5.1.
- **This changelog, corrected in two places.** Supplement v1.5.6's line gave
  D45's five slots against three as "4.00 to 4.05" in a list of values before
  and after; the pairs are 4.02 to 4.05 on ΛCDM and 4.00 to 4.02 on Planck, in
  the band $k=2$ to 100. The regeneration's section said D44 and D45 "move at
  rounding"; three of their quoted numbers moved in the last digit, and the
  section now names them and D46's contrast to the stress.
- **D48's header quotes gate *(l)* at v1.5.0's $1.7\times10^{-8}$**; D47
  reads $1.79\times10^{-8}$. The header is in the script D48's stamp covers,
  so the correction waits for the next regeneration rather than costing one.
- `RELEASE-NOTES-v1.5.1.md`.

### Supplement v1.5.6: v1.5.1 scored

- **v1.5.1 scored against its registered test** (`sec:release-v151`), on the
  regenerated tree, from D48 and the list of every number the regeneration
  moved. (i-b): 51 places on the predecessor's path and 3 under A-5, the
  numbers registered. (i-a): the exit moves by at most $5.0\times10^{-11}$ and
  $5.9\times10^{-12}$ under tightened tolerances and $1.4\times10^{-11}$ and
  $9.3\times10^{-14}$ under changed steps, against $10^{-6}$, and by
  $1.7\times10^{-5}$ and $7.4\times10^{-6}$ when the quadrature doubles,
  against $2\times10^{-5}$; ten place modes cross at another minimum under the
  quadrature, (i-b)'s as registered. (ii): $1.65\times10^{-5}$ and
  $1.41\times10^{-6}$ of the maximum against $10^{-4}$, over the widened
  sample; below $k=30$, outside it, up to $3.5\times10^{-5}$, and the sample
  gains those modes from the next regeneration. (iii): $k=900$ beside $910$ to
  the last bit. (iv): no verdict changed. v1.5.1 passes.
- **Score (i), restated after the build.** Supplement v1.5.5 registered it as
  the exit epoch continuous in $k$ on F9's grid, with no scale; the scale first
  written, no jump larger than one period $2\pi/k$, had been dropped. Restored,
  it is failed by the patch as built, and stays on the record failed. (i) is
  scored as (i-a), the exit unchanged when the integrator's tolerances, steps
  and quadrature change, and (i-b), every place the exit moves to a later
  crossing listed, the count gated; (ii)'s sample takes in those places. The
  README's v1.5.1 row says the same.
- **Four quoted numbers moved by the regeneration, restated where they
  stand:** gate *(l)*, $1.7\times10^{-8}$ to $1.8\times10^{-8}$
  ($1.74\times10^{-8}$ to $1.79\times10^{-8}$); D44's rank-zero frame shift on
  ΛCDM, $1.8\times10^{-14}$ to $1.9\times10^{-14}$; D44's *(b)*,
  $4.1\times10^{-16}$ to $4.3\times10^{-16}$; D45's five slots against three
  in the band $k=2$ to 100, 4.02 to 4.05 on ΛCDM and 4.00 to 4.02 on Planck.
  F9, F10 and F11 move at no printed figure.
- **D45's two paragraphs restated against its report**, for numbers that were
  stale before the regeneration: the sum-back falls by 3.99 to 4.01, and by
  4.55 to 4.60 in one Newtonian-frame form above $k=400$; under the halving
  the slots move by $3\times10^{-4}$ and the direct integral by $10^{-2}$ to
  $9\times10^2$; $\int\mathcal V=0.99985$; $\mathcal V=W'$ moves the slots by
  $1.1\times10^{-3}$; the cross-spectrum at $\ell=2$ to 10 runs from $-0.37$
  to $-0.26$, and ΛCDM's is $-0.36$ at $\ell=2$. The README's D45 statements
  with them (23%, where it said 22%).
- **Recorded, not gated: the closure.** The places on the predecessor's path
  move with $\ell_{\max}$ and their count changes (7, 3 and 7 at 32, 48 and
  64), so they are the truncation's; A-5's (3, 0 and 3) return at 64 with the
  same moves, displaced by about 2 in $k$, and are not settled. Which closure
  replaces Ma and Bertschinger's, if any, is a question for a later release.

### v1.5.1: the photons' exit decided over a period (T-217, T-219)

- **The photons leave the potential's constraints where their share's mean
  over the coming period $2\pi/k$ falls below $10^{-4}$**, not at the first
  instant the share does. One helper, `functions/spectra/photon_exit.py`,
  decides it for `radiation_era.solve_mode` and `transition.solve_transition`
  alike, and states the tolerance beside the fraction (`EXIT_TOLERANCE`,
  $10^{-4}$ of the mode's largest transfer). The instant was a trough a sliver
  of a period wide, found or missed by the integrator's steps (T-219): at
  $k=900$ the exit fell at $\eta=0.113$ with the share's mean over that period
  34 times the fraction, at $k=910$ at $0.234$.
- **Score (ii).** Against a run keeping the photons in the constraints to
  $\eta_0$, the transfer moves by at most $1.6\times10^{-5}$ of its maximum on
  $k=30$ to $1400$ including $850$ to $920$, where v1.5.0's exit moved it by up
  to $2.0\times10^{-4}$. **Score (i).** From $k=899$ to $901$ the exit moves
  smoothly from $0.3764$ to $0.3758$. Where the mean's own slower modulation
  touches the fraction the exit still moves to the next crossing, at three
  places on $860\le k\le920$, by up to $0.050$; across each the transfer stays
  within $1.6\times10^{-5}$ (T-219 gives the measurement and why no threshold
  removes them).
- **Score (iii).** Gate *(k)* scores $k=900$ beside $910$. Its record was made
  again on the step-2 tree (`d11abfe`) with this exit applied and nothing
  else; v1.5.1's predecessor returns it to the last bit at all six points. The
  control that saw the grazing at $k=900$ now holds the opposite.
- **Under A-5 the photons are read to the read end**, $\eta=0.561$ for
  $k\ge400$ on Planck, and leave there under either criterion: F9's modes
  above that are unchanged, and those below move by under $10^{-6}$ of the
  maximum. The predecessor's modes cost about twice what they did.
- **The share's samples are registered** in the grid register: 64 per period,
  against 128 the exit moves by at most $5\times10^{-6}$ and the transfer by
  $7\times10^{-10}$ of its maximum.
- **The release status** carries v1.5.1's row at R, and v1.6.0 is scored
  against the A-5 baseline as v1.5.1 leaves it.
- **D48 scores the exit as re-registered**: (i-a), the exit epoch unchanged
  under `rtol` and `atol` tightened a decade, under the exit's integrator
  started and held to other steps, and under 128 samples a period; (i-b), the
  places on F9's grid where the exit moves to another crossing, counted on
  both paths and gated against `config/photon-exit.toml`; (ii), widened to both
  modes of every place; and, recorded, the places with the hierarchy closed at
  48 and 64. Its parts run outside the tree and resume; it is in the harness
  with `--replot`, and its CSV is stamped and in the hygiene gate. The place
  rule is tested on epochs whose places are known
  (`tests/test_d48_places.py`).

### v1.5.1: the regeneration

- **Every stamped artefact is regenerated under the exit decided over a
  period.** The long computations (F9 to F11, D44 to D47) ran as the first
  local run package, on six workers; the harness and the supplement ran on the
  release platform (141 pages, 0 errors). No verdict changed.
- **What moved, on the predecessor's path** (D46's table): the exit epoch, at
  $k=459$ from $0.229$ to $0.503$, at $829$ from $0.264$ to $0.329$, at $1500$
  from $0.215$ to $0.349$; below $k=30$, where the period runs into $\eta_0$,
  earlier, at $k=4.01$ from $2.587$ to $2.091$. D46's halving of $\eta_i$,
  $1.77\times10^{-7}\to1.49\times10^{-7}$ of the maximum; its frame gap,
  $2.52\times10^{-15}\to1.86\times10^{-15}$. D47's gate *(l)*: $\ell_{\max}$
  doubled $1.74\times10^{-8}\to1.79\times10^{-8}$, the read end
  $3.20\times10^{-5}\to3.19\times10^{-5}$. D46's energy constraint at the
  exit with $\Phi_A=-\Phi_H$, the contrast to the stress, at most
  $4.0\times10^{-4}\to5.7\times10^{-4}$ ($k=4.0$). D44 and D45 move in the
  last digit they are quoted to, at the three numbers supplement v1.5.6
  restates beside gate *(l)*.
- **F9 to F11 read as before** at every printed figure: under A-5 the
  photons leave at the read end above $k\simeq400$ under either criterion, and
  below it the transfer moves by under $10^{-6}$ of its maximum.
- **Below $k=30$** the period's mean leaves earlier than the instant did, and
  against the photons kept to $\eta_0$ the transfer moves by up to
  $3.5\times10^{-5}$ of its maximum ($k=7.25$; v1.5.0, $3.0\times10^{-5}$),
  within the tolerance the criterion states.
- **D48's first record**: 51 places on the predecessor's path and 3 under
  A-5, registered in `config/photon-exit.toml`; (ii) at most
  $1.65\times10^{-5}$ ($k=710.2$) and $1.41\times10^{-6}$; (i-a), the exit
  under the three legs, at most $5.0\times10^{-11}$, $1.4\times10^{-11}$ and
  $1.7\times10^{-5}$, with ten place modes changing crossing under the
  quadrature leg, (i-b)'s. The places move with the hierarchy's closure: in
  the bands about them, 7, 3 and 7 on the predecessor's path and 3, 0 and 3
  under A-5 at $\ell_{\max}=32$, 48 and 64, at other $k$ each time.

### The release archive is one file on every machine (T-218)

- **`scripts/make_release_archive.py` stores its members and names one system
  in every header.** v1.5.0's archive built on Windows and on Linux held the
  same 357 files with the same checksums and was two files, since each header
  named the system that wrote it and deflate's bytes are the zlib build's.
  The archive is 14.3 MB where it was 10.0, and its digest is the same
  wherever it is built; `tests/test_release_archive.py` builds it twice, once
  as Windows would.
- **v1.5.0's tag line** records the deposited archive's digest.

### Supplement v1.5.5: the patch registered, and the sequence after v1.5.0

- **`sec:release-v151`, new: v1.5.1 registered before it is built.** The
  photons' exit from the potential's constraints must not depend on where in
  an oscillation it falls (T-217). The score: the exit epoch continuous in $k$
  on F9's grid; against a run keeping the photons in the constraints to
  $\eta_0$, the transfer's change below the tolerance the exit criterion
  states, on a sample including $k=850$ to $920$; the transfer identity scored
  at $k=900$ beside $910$; every gate of v1.5.0 keeping its verdict, and every
  quoted number the regeneration moves named, before and after, and evidenced
  again. A verdict that changes makes the correction not a patch.
- **The *Future situation* states the sequence after v1.5.0** as the README
  does: the patch first; v1.6.0's test under three rules and the route the PI
  accepted; v1.7.0, v1.8.0 the neutrinos, v1.9.0 reionisation, v1.10.0 the
  polarised return at its effective coefficient as a labelled configuration,
  v1.11.0 only if still needed; calibration in a separate repository; the v2
  and v3 lines.
  The sentence designating v2.0.0 for the almost-EGS bounds is replaced: the
  v2 line now takes the trace-free model first.
- **The *Current situation* and `sec:release-v150`** state v1.5.0 as released
  on 9 December, and the exit's jump as the patch's to remove. No equation's
  content changes.

### Opening v1.5.1-dev, and the sequence after v1.5.0

- **v1.5.1-dev opens as a patch** (`scripts/bump_release.py --open 1.5.1`),
  at the PI's ruling of 9 December: the photons' exit from the potential's
  constraints (T-217) is corrected before v1.6.0, so that v1.6.0, with its new
  terms switched off, reproduces a tagged release. The release sequence gains
  the patch's row, the header describes the patch, and `Last release:` now
  describes v1.5.0 rather than v1.4.0 (the T-16 class: the script flips the
  version token, not the prose beside it).
- **The README's *Future situation* records the sequence after v1.5.0**, as
  the PI accepted it on 9 December. v1.6.0's test is registered under three
  rules: a difference against v1.5.1 at a fixed treatment of polarisation, at
  $\bar f_2=\tfrac1{10}$ and $\tfrac14$; the null, quartic in $\Phi$ and equal
  to standard lensing; and the deflection counted once, with the deflection
  taken as a remapping, the bounded remainder carried in the hierarchy, and
  the seamless route kept as a control on a reduced range of $\ell$. After it:
  v1.7.0 on every background; v1.8.0, the neutrinos, and v1.9.0, reionisation,
  as Part A physics before any calibration; v1.10.0, the polarised return to
  the temperature at its effective coefficient, $\bar f_2=\tfrac14$, as a
  labelled configuration beside the unpolarised reference; v1.11.0 only if
  still needed; calibration in a separate repository, temperature only, with
  an emulator; the v2 line, the
  trace-free model as a register entry and the almost-EGS bounds; the v3 line,
  Part B.

## [1.5.0] — 2026-12-09

Tag `v1.5.0` on `870557b`. Archive `frame-covariant-cmb-reproducibility-v1.5.0.zip`, 357 files, SHA-256
`1d4ed3da28cd11b2b4a9583769514268ddc7279ee6dc4fe833d131b93e88c77b`.

### The release commit

- **The release status promotes v1.5.0's four rows from P to S**, each with
  its module, its tests and its harness entry verified: helium (gate *(h)*),
  `LCDM_MODEL`'s photons, the transition (*(e)*, *(f)*, *(g1)*, *(h)* to *(m)*)
  and T-21's $k_D$ as the envelope gate *(i)* scores against. ΛCDM's photons
  had no test of their own; `test_lcdm_carries_its_photons_and_nothing_else`
  pins $\Omega_r=\Omega_\gamma h^2/h^2$ at the $h$ its figures use, flat, with
  Einstein–de Sitter's zero beside it.
- **Criterion 5b's external comparison is regenerated with helium**
  (`scripts/compare_criterion_5b.py`, outside the harness by design, last run
  on 31 October). Against the stamped CAMB and CLASS spectra, (102) as built
  stands 86.3% from them across the acoustic peaks (86.2%) and 868.8% in the
  plateau (857.4%); its first acoustic peak is at $\ell=265$ (254) against
  206 for both codes, which the 31 October table put at 198 under the
  estimator the bundle has since shared; the damping coefficient's part is
  18.0% (16.7%), and $z_\ast$ is 1088.1 against CAMB's 1088.5, where it was
  1079.4. The supplement inputs the table.
- **D18 reads its own run.** Its reading quoted $\kappa'(\eta_\ast)=3.82\times10^2$
  and $2.64\times10^2$ and a $k=300$ share of 0.51 as fixed text, from before
  T-108's units repair, under the words "read off this run"; the run printed
  $3.89\times10^2$ and $2.57\times10^2$ and a share of 0.75 on Einstein–de Sitter.
  The reading is computed from the run now, as D42's is (T-214).

### v1.5.0, step 3: the tight-coupling transition (A-5)

The construction, its gates and the released path's switch to it are in the
tree; every stamped artefact is regenerated under it, and the records land
with the regeneration.

- **The photons are carried through the end of tight coupling**
  (`functions/spectra/transition.py`; supplement, `sec:a5-construction`). The
  hierarchy of eq:a5-hierarchy in (F.1)'s $\tau_\ell$, with Thomson's term at
  $\bar f_2=\tfrac1{10}$ and the baryons' drag $\kappa'(\tau_1-v_b)/R$; before
  it, tight coupling to first order in $1/\kappa'$, slip and quadrupole in the
  momentum and stress constraints; the switch at the first of $k/\kappa'$ and
  $\mathcal H/\kappa'$ reaching $10^{-2}$; the photons kept in the constraints
  until $1-W\le10^{-4}$, at $7.9\eta_\ast$. $\kappa'(a)$ is continued above
  $z=3000$ in Saha (`RecombinationHistory.kappa_prime_at`). Where
  $\Omega_r=0$ the released potential is handed to the photons, and
  Einstein–de Sitter keeps it bit for bit, the restated *(g2)*.
- **The line of sight reads them** (`two_frame`, `transition="a5"`): the
  Sachs–Wolfe slot $\delta T=-\tau_0$, the Doppler slot the baryons' own
  velocity, $C_0$ and (106) the photons' own dipole, a fourth slot
  $\mathcal V\bar f_2\tau_2(K/3+K''/k^2)$, and no diffusion factor. The
  baryons' velocity is separate from the dipole in both frames' coefficients,
  and the boost moves both.
- **Gates.** *(k)*: the predecessor's configuration returns step 2's transfer
  exactly, in both frames, against a record taken on the step-2 tree. *(e)*:
  the two frames differ by rounding, $10^{-16}$, mode by mode. *(m)*: the
  energy constraint closes to $1.2\times10^{-10}$ of its terms at $\eta_\ast$,
  $k=0.5$ to 1500. *(j)*: the stress before decoupling is eq:a5-stress, and
  $-\tfrac89\Omega_\gamma/(\eta\kappa')$ outside the horizon to 1%. *(i)*: with
  the potentials off, the hierarchy damps at T-21's rate integrated from the
  start, to 1.7%, 0.75% and 0.55% of the exponent at $k=300$, 600 and 1000,
  for each $\bar f_2$ against its own coefficient and resolving the other two;
  at $k=150$, where $\mathcal H/k=0.15$, it meets the first-order rate with
  its $\mathcal H$ terms to 2.1% and T-21's to 6.7% (held as an expected
  failure). The registered exponents are T-21's integral from $z=3000$
  (T-209).
- **Two registered details changed in the build.** The slip's derivative is
  taken along the first-order solution: along the zeroth-order pair, as
  registered, the pair's total momentum is not conserved at second order in
  $1/\kappa'$ and the energy constraint opens by $2\times10^{-8}$ at $k=10$.
  The registered switch redshift 1358 is 1360.6 on the bundle's own
  $\kappa'$, and gate *(i)*'s epochs agree to 1%.
- **Notation** (T-210, M17): `radiation_era`'s docstring carries the solver's
  map $s_\ell=(-1)^{\ell+1}\tau_\ell$ and quotes Ma & Bertschinger's stress
  constraint as theirs, matched at first order; `photon_quadrupole` is $\tau_2$
  in both solvers.
- **The released path reads A-5.** F9, F10 and F11, D42, D44, D45 and the
  benchmark name `transition="a5"`; D46, A-3's instrument, names the held pair
  and step 2's factor, so its registered numbers are scored where they were
  registered. The hygiene gate fails a script that builds the one start
  without naming which photons it reads.
- **$f_2$'s one input is the unpolarised $\tfrac9{10}$** (T-206; the PI,
  26 November): `F2_DEFAULT` is `F2_ANISOTROPIC`, for A-5's collision term
  and fourth slot and for the factor where one remains. The predecessor and
  the nine frozen weighting configurations name the polarised $\tfrac34$ they
  were built with.
- **The fourth slot stands in every assembly**, three slots, five slots and
  the direct integral, read where it is and never integrated by parts.
- **The envelope from the start** (T-209): `diffusion_scale(start="big bang")`
  integrates T-21's rate from $\eta=0$, the envelope A-5 is scored against;
  $k_D(\eta_\ast)$ with $16/15$ at $R(\eta)$ is 0.13410 Mpc$^{-1}$ from the
  start and 0.13649 from $z=3000$.
- **A-5 in four** (`two_frame.A5_READING`), for the registered record: the
  factor removed, the hierarchy read with the photons' dipole in the Doppler
  slot, the baryons' own velocity, the fourth slot. Each key raises on the
  path it does not read on. Gate *(l)*'s read end at $10^{-5}$ is a solve
  option, and the read end is interpolated on the history's own grid.
- **D47** (`scripts/diagnostic_d47_the_transition.py`), A-5's spectrum
  instrument: gate *(l)* (the hierarchy closed at twice $\ell_{\max}$, both
  switch thresholds halved, the read end at $10^{-5}$, each against $10^{-4}$
  of the maximum of $D_\ell$) and the registered record (the heights against
  CAMB and CLASS before and after A-5, A-5 in four, and the polarised
  sensitivity beside the brackets). The brackets stand twice: at
  $k=\ell/r_\theta$, the registration's estimator, and on the spectrum, the
  step-2 spectrum's scattering slots under each envelope in place of v1.4.0's
  factor; A-5's heights are read against the second, since a height is a
  ratio of spectra. Nine Planck spectra, each checkpointed per mode;
  `--configuration N` fills one spectrum's cache, so they can run as separate
  processes.
- **What D47 measures on the regenerated tree.** Gate *(l)* passes: doubling
  $\ell_{\max}$ moves $D_\ell$ by $1.7\times10^{-8}$ of its maximum, halving
  the switch thresholds by $1.4\times10^{-5}$, reading to $10^{-5}$ by
  $3.2\times10^{-5}$. Relative to $\ell=30$, A-5's heights stand $+0.29$,
  $+1.92$, $+4.75$ and $+3.34$% from CAMB's at $\ell=210$, 480, 720 and 840,
  rms 3.67% over $30\le\ell\le990$, where step 2 stood $+5.99$, $-4.04$,
  $-0.42$ and $-18.43$%, rms 7.51%. A-5 over step 2 lies inside the bracket on
  the spectrum at all four: 0.946, 1.062, 1.052 and 1.267 against
  [0.937, 1.017], [0.841, 1.111], [0.830, 1.178] and [0.840, 1.280], rows that
  meet the restated registration's to $6\times10^{-4}$. With the polarised
  $\bar f_2=\tfrac14$ in place of the released $\tfrac1{10}$, recorded and not
  released, the heights stand $+0.01$, $+0.37$, $+0.51$ and $+3.09$% from
  CAMB's, rms 1.33%: at the first three maxima most of what separates A-5
  from CAMB is the polarisation this release does not carry.
- **A stamp covers the scripts its generator imports** (T-211), transitively,
  read from the source. D46 records *(g1)*: the solve is $D/a$ on
  Einstein–de Sitter to $2.6\times10^{-11}$ over 201 points. The hygiene gate
  names the two frozen records, `d15` and `d37`, whose stamps are the
  withdrawn controls'.
- **A-5's photons start where the predecessor's do** (T-213). On the
  released potential, which F10 draws on Planck, they were started on the
  matter era's adiabatic mode; they start on the radiation era's wherever the
  background has radiation, so A-5 changes their passage through the
  transition and nothing before it.
- **The hand-over fields move with ΛCDM's radiation**
  (`outputs/handover-params.txt`, the lensing kernel and the line-of-sight
  ray): $\chi_\ast=3.18505$ where it was 3.19388 ($-0.28$%), $\eta_\ast=0.0731$
  where it was 0.1112, and the ray's running excursion 1.2055 where it was
  1.1933. Every diagnostic `run_all.py` runs was rerun on the regenerated
  tree, and none fails; F1–F8 regenerate to the last byte.
- **Gate *(k)* is scored where the photons take one exit** (T-217). Between
  $k\simeq899$ and 901 the solved potential's photon envelope grazes the exit
  fraction and the exit epoch is decided by rounding, moving the transfer by
  $1.2\times10^{-4}$; the record at $k=900$ was made on another machine and
  failed here while the code path held to the last bit. The fourth point is
  $k=910$, recorded on the step-2 tree, and a test holds each point to one
  exit, with a control at 900.
- **F4's acceptance is the round trip's own roundoff bound** (T-215):
  $N\varepsilon\kappa_\ell$ at each multipole, with $\kappa_\ell$ the input
  spectrum's conditioning, in place of a fixed $10^{-13}$. $\Lambda$CDM's
  spectrum with its radiation is worse conditioned, 59 against 34, and its round
  trip came out at 1.24e-13. Both spectra sit at most 0.62 of the bound.
- **The model table's notes compute what they state** (T-216): $\Omega_r$ is
  zero on Einstein–de Sitter alone, and the $k_D$ note computes T-21's cost,
  $\ell_D$ 1823 as called against 2051 with $R(\eta)$ on Planck. The models
  and their scales move to `scripts/_model_scales.py`, which D42, D44, D45 and
  the table import, so a change to how the table reads no longer moves the
  diagnostics' stamps.
- **What moved the printed route's figures, measured commit by commit.** F2,
  F3, F5 and F6 compute the antecedent's printed formalism, (102) and (176),
  which reads neither A-5 nor the solved potential's photons. Helium (step 1)
  lowers standard CDM's $C_\ell$ by 21% at every multipole in F3 and by 16–26%
  in F5, through the visibility the printed weight puts on the sources; it
  raises F2's shear cost at $\ell=600$ from 33.8% to 36.2% and lifts F6's
  small-scale residual at $\ell\le7$ from $10^{-9}$ to $10^{-7}$.
  $\Lambda$CDM's radiation (step 2) moves its shape: F3's minimum from
  $\ell=6$ to 8. Step 3 moves F3 by under 1% to $\ell=200$, all of it
  $f_2=\tfrac9{10}$ (restoring $\tfrac34$ restores step 2's numbers to the
  last digit), and F5 by up to 3% at $\ell=400$; F7 moves by under 1%. The
  captions carry the regenerated numbers.
- **D42 reads its own run** (T-214). Its report ends with a reading computed
  from the run, where it gave v1.4.0's as fixed text. Under A-5 the four
  sources stay coherent and the frames agree to $2.5\times10^{-13}$; the
  Doppler source, which now reads the baryons' own velocity, drifts from
  quadrature with the Sachs–Wolfe source by up to 8.3% of $\pi/2$ at
  $k\sim500$, where the held pair kept it to 1.3%.
- **The diffusion factor has one definition** (T-212):
  `two_frame.diffusion_factor`, $e^{-(k/k_D)^2}$ on the held pair and 1 under
  A-5. Twenty call sites in seventeen scripts wrote it out from `damping_k`;
  they call it now, and the hygiene gate fails a script that writes its own.
  No number moves.
- **Three docstrings follow the code.** `transition` states the slip's
  derivative as built, along the first-order solution, with the registration's
  as the named control; `diffusion_scale` states its default $f_2$, the
  unpolarised $\tfrac9{10}$; and `acoustic` states that dropping (153)'s
  $-\mathcal H\Phi_A$ is exact (B-18), so `expansion_coupling=False` is the 1+3
  equation and not the antecedent's "small scale approximation".
- **The theory audit keeps its record when every result reproduces** (the
  PI's decision, 2 December). On a fresh clone a newer numpy patch release
  rewrote `docs/THEORY-AUDIT.md` for its version row alone, staled the
  manifests and stopped `run_all.py --strict` before F1, with every number
  unchanged. The generator now sets aside the environment rows, as it did the
  stamp, prints this run's environment beside the recorded one, and rewrites
  the document only for a changed result or a changed generator.
  `requirements.txt`'s header says what it pins: the ranges the bundle is
  tested within.
- **Cost.** A Planck mode takes 0.1 s at $k\le10$ to 2.3 s at $k=1500$: the
  hierarchy is integrated implicitly while the slip relaxes faster than
  $100\max(k,\mathcal H)$, and explicitly after. The cost of a whole spectrum
  is measured in the regeneration.

### v1.5.0, step 2: the radiation of ΛCDM

- **`LCDM_MODEL` carries its photons** (supplement, `sec:a5-construction`).
  $\Omega_r=\Omega_\gamma h^2/h^2=5.047\times10^{-5}$ at the $h=0.7$ its figures
  use (`LCDM_H`), $\Omega_m=0.3$ and $\Omega_\Lambda=0.7-\Omega_r$, so that
  $z_{\rm eq}=5943$, and it carries the solved potential of
  `sec:a3-construction`, as `PLANCK_MODEL` does.
- ***(g1)* and *(g2)* are measured on Einstein–de Sitter alone.** *(g2)* is
  restated: Einstein–de Sitter keeps the released potential bit for bit, and
  its spectrum moves by helium and by A-5 alone.
- **One helium number.** `decoupling.Y_P` is `flrw.PLANCK_Y_HE`, the value the
  CAMB and CLASS references are run with, so the two cannot drift apart.
- **Recorded.** With its radiation era, ΛCDM's start at $z=3000$ misses 0.501
  of the sound horizon (T-51's control), where the matter-only background
  missed 0.60–0.69; the band is now Planck's. The nine weighting
  configurations, on `LCDM_MODEL` at $k=60$, move by 0.12 to 0.36 of their
  largest values and are re-frozen. Criterion 5b's background moves with this
  step, and 5b is measured again at its gate in the regeneration.

### v1.5.0, step 1: helium in the recombination

- **Helium enters the recombination on every background** (T-208;
  supplement, `sec:a5-construction`). $Y_p=0.245$, the references' value,
  through $n_{\rm H}=(1-Y_p)\thinspace n_b$ in Saha, in the Peebles equation and in the
  Thomson scale (`decoupling.Y_P`); helium's own electrons, above
  $z\simeq2000$ where the visibility has no support, are not carried.
  `y_he=0.0` returns v1.4.0's hydrogen-only history bit for bit.
- **Gate *(h)* holds.** On `PLANCK_MODEL` the visibility maximum moves from
  $z=1079.44$ to $1088.08$, against the registered $1088.1$, and
  $k_D(\eta_\ast)$ at $R(\eta)$ with $16/15$ from 0.14304 to
  0.13649 Mpc$^{-1}$, against 0.1365: $2\times10^{-5}$ and $7\times10^{-5}$
  of the registered values, where the gate allows $10^{-3}$
  (`tests/test_helium.py`).
- **What moved with it, recorded.** On Planck, at $\eta_\ast$ with $R=0$,
  $k_D$ falls by 4.5% (643.18 to 614.53 with $4/5$, 557.01 to 532.19 with
  $16/15$) and T-39's ratio stays 0.866. The solve meets Kodama and Sasaki at
  its new $\eta_\ast$ to $10^{-8}$; the A-3 registration's 0.92539 and 0.37906
  are checked on the hydrogen-only recombination they were registered on. The
  nine weighting configurations, on `LCDM_MODEL` at $k=60$, move by
  $4.6\times10^{-4}$ to 0.21 of their largest values and are re-frozen;
  T-14's collapse reads 0.78, 0.75 and 0.75 at $\ell=2$, 5 and 10, where it
  read 1.15, 1.12 and 1.12, of order one still.

### Corrected in the v1.4.0 record

- **D42's summary** read the frames as agreeing to $2.5\times10^{-13}$, the
  value before the one photon density (T-201); its frame control on the
  release tree reads $3.3\times10^{-13}$, and the summary now quotes it. Every
  other number in the report reproduces bit for bit. The v1.4.0 entry below
  carries the earlier value.
- **D45's sum-back** falls by 4.00 in every band and both frames. The v1.4.0
  entry's "4.00 to 4.01" took its 4.01 from the five-against-three row, a
  different comparison.
- **The F5 record's readings are chosen by its table** (T-205).
  `provenance/FRAME-INVARIANCE-MEASUREMENT-v1.md` measures (102) in two frames
  with the coefficients as built, and its median disagreement is of order one
  at every $k$ (1.00 to 1.84). Its fixed sentences said the median fell
  "roughly like $1/k$", from 1.00e+00 at $k=1$ to 1.00e+00 at $k=1$, and
  printed an empty set of $k$ as a sentence. The record now says that (102) as
  built is not frame-invariant at any $k$ measured and points to D44's three
  conditions; `tests/test_frame_invariance_reading.py` holds a falling median,
  one of order one and the empty sets to their readings.
- **D24's carried $\ell_A$ follows the one photon density** to 266.720. The
  value D24 divides by is D20's column, which reads 266.72 since T-201, and
  the literal had stayed at 266.750. The target $206/\ell_A$ is 0.77235 (it
  was 0.77226). No verdict moves: D24's controls pass and every
  $\ell_{\rm peak}$ reproduces, and only the ratio column moves, by 0.011%.
  D27 imports the value.

### The supplement and the README (v1.5.0 to v1.5.4)

- **v1.5.0** (`2a8281f`): the v1.5.0-dev line's scope. v1.5.0 is A-5 alone,
  with T-21's $k_D$ and `LCDM_MODEL`'s radiation, and the second order in the
  shear moves to v1.6.0; the released quadrupole feedback is unpolarised and
  the polarised one a measured sensitivity. The README's key figure gains the
  formation surface written out as one equation.
- **v1.5.1**: v1.5.0 registered before any of it is built, in a new section
  between the first acoustic peak and free streaming, and as step 5 of the
  README's chain. Thomson scattering returns a tenth of the photon quadrupole,
  derived in index algebra (`c16`), so Kaiser's $f_2$ is $1-\bar f_2$ and
  *Annals II*'s printed $4/5$ is A-5's $\bar f_2=0$. The first-order slip and
  quadrupole damp the oscillator at T-21's rate, which the full hierarchy meets
  to $O(x^2)$ (`c17`), so A-5 removes the diffusion factor and keeps $k_D$ as
  the envelope it is scored against. The in-scattered quadrupole is a fourth,
  frame-invariant slot. Helium enters the recombination first, on every
  background, and `LCDM_MODEL` gains its radiation; the physics is gated and
  the heights recorded (the PI, 26 November). The polarised-coefficient
  paragraph called $4/5$ the released value, which it has not been since
  15 October, and is rewritten.
- **v1.5.2**: notation, and no equation's content changes. A symbol borrowed
  from a first-order gauge-invariant formalism brings an identification with
  a $1+3$ variable that holds at first order only and fails at
  $O(\varepsilon^2\ell)$, where v1.6.0 computes, so notation leakage is
  recorded as a failure mode (the PI, 26 November) and gated: check G of
  `tests/frame/conformity.py` reads the supplement, both READMEs and the
  instruments' audit prose, and fails on v1.5.1 at 56 sites. The tight-coupling
  construction is written in the covariant $\tau_\ell$, in the phase of (F.1)
  with $\tau_0=-\delta T$, where v1.5.1 wrote it in the solver's phase under
  the shear's letter; the fourth slot's standard form is read through the
  supplement's dictionary; the README's key figure names the transfer
  $T_\ell$, and its step 5 is written in $1+3$ form and cites no comparator's
  notation. `c17` derives in $\tau_\ell$ and reproduces its numbers to the
  last digit.
- **v1.5.3**: the A-5 regeneration, and no equation's content changes. The
  figure section is re-spliced from `captions/`, where F2–F7 and F9–F11 carry
  the regenerated numbers, and the model table it inputs computes its notes
  (T-216). The README's four references to the edition move with it.
- **v1.5.4**: v1.5.0's registration restated and scored, the edition the
  release carries. The restatement of 2 December, made before any record was
  read, lands: (i) from the start and against the first-order system's own
  rate, $k=150$ recorded; $\Delta'$ along the solution; the switch on the
  bundle's $\kappa'$; (h) and A-3's numbers as registered, with their
  from-start and helium values beside them. The brackets are stated in both
  estimators, on the spectrum and at $k=\ell/r_\theta$, and the heights are
  read against the spectrum's; three registered rows return to $5\times10^{-4}$
  and the fourth $0.0013$ to $0.0017$ lower, on a replica's history. Gate (k)
  carries the handed branch on a background with radiation (T-213) and scores
  at $k=910$, off a grazing photon exit (T-217). A new subsection scores every
  registered gate with the tests' own numbers and records the heights, A-5 in
  four and the polarised sensitivity, which falls below both of its expected
  rows. The polarised-coefficient paragraph called $16/15$ the released value,
  which since A-5 is $8/9$, and Einstein–de Sitter's minimum between its two
  maxima no longer meets the shared prominence rule, so registration (d) is
  not met there as scored; both are stated. Current and Future situation, the
  abstract, a v1.5.0 release subsection and the quotes the regeneration moved
  in D44, D45, D42, F9, F11 and criterion 5b follow v1.5.0. Check G reads code
  as well: every module under `functions/` and `scripts/` and the frame
  instruments. The README states v1.5.0 as built and scored.

### Changed

- **The release status follows the scope**: v1.5.0 lists its three registered
  steps, helium first, then LCDM's radiation, then the transition with T-21's
  $k_D$ as the envelope it is scored against; the quartic contribution, the
  nonlinear couplings and S24's factorised interface move to v1.6.0, gated on
  Paper 1 and on the A-5 baseline.
- **Found: the heights were read against references with helium** (T-208).
  F9's CAMB and CLASS carry $Y_{\rm He}=0.245$ and the recombination is
  hydrogen alone; helium moves the heights by $-0.3$ to $-4.9$%, which v1.5.0's
  first step puts right.
- **A copy of the bundle inside the working tree is not the bundle** (T-207).
  A clean-checkout clone made inside the tree stopped `pytest` on two
  `tests.conftest` modules, and the file list behind the manifests and the
  archive walked it as the bundle's own. A directory carrying its own `.git` or
  `FILE-MANIFEST-SHA256.txt` is now left out whole, `pytest.ini` collects
  `tests/` alone, and the walks that went round the one file list (the
  rendered-markdown tests, the hygiene gate's call-site count and
  build-artefact scan) follow it or skip a copy.
- **The damping coefficient and the quadrupole's collision term are one
  input** (T-206): $f_2=1-\bar f_2$, with $\bar f_2=\tfrac1{10}$ derived from
  the unpolarised Thomson phase function, so Kaiser's $\tfrac89$ is derived
  rather than imported and $\tfrac45$ is $\bar f_2=0$, A-5 itself. The
  released envelope is the polarised $\tfrac{16}{15}$ (`F2_DEFAULT`, the PI,
  15 October), which S31a had recorded as tight coupling; its row now says
  so. A-5 carries $\bar f_2=\tfrac1{10}$ and removes the envelope in the
  same change.
- **D3 is discharged** (S45), the last deferral. The sources against $k$ are
  D42's, linear in each mode, for the line of sight the bundle releases, and
  criterion 5b evaluates the antecedent's printed split, (177)–(179), against
  (102) mode by mode; `run_all.py` records the four things D3 would have
  measured and where each is measured now. The README's deferral guard reads
  the deferred set three ways --- the strict parser, a looser reading and
  `DEFERRED`'s keys --- and requires them equal, where it required the set to
  be non-empty and so failed on a tree with no deferral.
- `make_release_archive.py` takes its members in the bundle's one file order,
  POSIX parts (T-200), as the manifests do. For v1.4.0's 342 files the two
  orders agree, so that archive is unchanged.

## [1.4.0] — 2026-11-25

Tag `v1.4.0` on `50c8e2c`. Archive `frame-covariant-cmb-reproducibility-v1.4.0.zip`, 342 files, SHA-256
`7d97dcb836f12db32339556e1775e7838f47f79d116e1cd332dc853ae5a8d8d1`.

### The release regeneration: the hand-over's sign, one photon density, and every artefact re-stamped

- **The hand-over carries (F.1) with its own sign** (T-195, repaired). The
  pair's multipoles are $(-1)^{\ell+1}$ times (F.1)'s, the overall sign fixed
  by *Annals I*'s harmonics (supplement, `sec:a3-construction`), so
  `_continue_by_free_streaming` turns the monopole in and out and passes the
  dipole as it stands. Ranks 0 and 1 come back bit for bit; a quadrupole read
  from the continuation now has (F.1)'s sign. `radiation_era.py` states
  $(-1)^{\ell+1}$ and names the 1+3 derivation of the species, Ma &
  Bertschinger the comparator.
- **One photon density** (T-201). The oscillator's loading $R$ read the rounded
  $\omega_\gamma=2.47\times10^{-5}$ while the background derives
  $2.47298\times10^{-5}$ from $T_0=2.7255$ K; it reads the background's now,
  and $R$ falls by 0.12%. On Planck the first maximum stays at 205.5 and the
  maxima and the first minimum at 210, 480, 720 and 360; the heights relative
  to CAMB move from $+6.42$, $-1.41$, $+4.48$% to $+6.37$, $-1.35$, $+4.50$%,
  the rms over $30\le\ell\le990$ from 6.18 to 6.19% and $\ell=840$ from
  $-14.94$ to $-14.97$%; below $\ell\simeq30$ the curve stays within 1.8%
  (1.76% at $\ell=2$). ΛCDM's first maximum moves from 139.9 to 139.8. F11's
  late shares are unchanged to four places at $\ell=2$ and 90 (0.2059,
  0.1883) and move from 0.0830 to 0.0829 at 210.
- **Every stamped artefact regenerated** on the release tree, F1 to F11 and
  D44 to D46, and every diagnostic `run_all.py` runs, D0 to D42; their
  verdicts are unchanged. D44: the three conditions hold to
  $2.8\times10^{-13}$, the frames to $3.5\times10^{-14}$ in $C_\ell$, and
  Planck's maxima stay at 210, 480, 705 and 990 with the trough at 375
  ($\ell_A=266.7$). D45: the sum-back residual falls by 4.00 to 4.01 with the
  step, and $\int\mathcal V=0.99983$. D46: halving $\eta_i$ moves $D_\ell$ by
  $1.31\times10^{-5}$ of its maximum, the frames agree to $2.1\times10^{-15}$,
  and the energy constraint closes to $3.5\times10^{-10}$. Criterion 5b's gate
  (D8) reads $5.1\times10^{-6}$ against $10^{-3}$. Captions F4, F5, F9, F10 and
  F11 carry the regenerated numbers.
- **The diagnostics' checkpoints are keyed on the code** (T-202): D32 to D35
  had resumed rows of 26 and 27 October into the rerun, because a checkpoint
  resumed any row whose configuration it recognised. A checkpoint now names the
  sources that wrote it and resumes only this tree's rows, with a test that
  another code's row is recomputed; D32 to D35 are recomputed from scratch.
- **The model table is in the harness** (T-204). `make_model_table.py` stood
  outside `run_all.py` from 31 October, so the supplement's table of the three
  backgrounds printed $R(\eta_\ast)$, $r_s$ and $\ell_A$ from older code:
  regenerated, Planck's $R(\eta_\ast)$ is 0.627922 (was 0.628678), $r_s$
  0.0368363 (0.0368321) and $\ell_A$ 266.72 (266.75). The hygiene gate now
  checks the stamps of the table's three renderings as it does the CSVs'.
- **A stale stamp fails the hygiene gate** (T-203). It was listed under the
  PASS banner with exit 0, so from 19 to 25 November a tree on which none of
  the fifteen stamped artefacts was its code's read as passing, to the suite
  and to a clean checkout. A change to `functions/` now lands with the
  regeneration that re-stamps it.
- **B-18 registered**: (153)'s $-H\Phi_A$ is not in the 1+3 equations, since
  (149) drops the lapse term of the expansion gradient; the text is the
  supplement's (v1.4.11), gated by `c15`. `expansion_coupling=False` is the
  1+3 equation, and no released number moves.
- **The release status emits v1.4.0**, which the generator's tuple had left
  out (T-87's class): the radiation era, F9 and F11 at R, and v1.5.0's
  prototypes carry A-5, T-21 and `LCDM_MODEL`'s $\Omega_r$.

### The supplement and the README at the tag (v1.4.8 to v1.4.14)

- **v1.4.8** (`979cdc3`): the radiation era's third step on the record in four
  places, with the registered test's (f) the first maximum and the interior
  minimum and the heights recorded and gated nowhere; the regenerated figures
  read (F5's frames differ by a median of 89%, F2's cost 0.06% and 0.03%); and
  (F.1)'s overall sign fixed by *Annals I*'s harmonics, on which *Annals II*
  puts the pair: its multipoles are $(-1)^{\ell+1}$ times (F.1)'s.
- **v1.4.9** (`4fbcc16`): both documents in release voice. v1.4.0 is the
  radiation era alone; A-5, $k_D$ at the baryon loading (T-21) and
  `LCDM_MODEL`'s $\Omega_r$ move to v1.5.0; the reference runs set
  $N_{\rm eff}=0$, as the bundle does; D42's earlier numbers are cited as at
  `3bb4490` beside the restated instrument; a v1.4.0 subsection joins the
  release history. `2b0963f` restored two attribution tags in the frame
  instruments and added the README's AI-use disclosure; `c83a503` restored the
  current-situation label `bump_release.py` flips.
- **v1.4.10** (`ef1149a`): the claims and evidence tables brought to v1.4.0,
  `tab:status` reading the solved potential with a row for the radiation era
  (D46, `c14`); the figure section re-spliced.
- **v1.4.11** (`ee5c2e2`): the $-H\Phi_A$ of *Annals II*'s (153) is not in the
  1+3 equations, since (149) drops the lapse term of the expansion gradient
  (B-18); `eq:expansion-gradient`, and the fifteenth frame instrument `c15`,
  with two negative controls. The released `expansion_coupling=False` is the
  1+3 equation.
- **v1.4.12** (`13de4f2`): the figure section re-spliced from the regenerated
  captions. **v1.4.13**: the model table it inputs regenerated (T-204).
- **v1.4.14** (`d93fe65`): the release edition. Every number quoted from an
  artefact the regeneration moved is re-read against it, among them the two
  frames on Planck to $8\times10^{-15}$, the $\eta_i$ halving
  $1.3\times10^{-5}$, D44's conditions to $2.8\times10^{-13}$ and criterion
  5b's $5.1\times10^{-6}$ on the release tree; D18's $\kappa'(\eta_\ast)$ and
  D45's halving paragraph are brought to the shipped reports; B-18 enters at
  its sites.

### The sources at the visibility peak, D19 restated, and the suite on Windows

- **D42 reads the released sources in $k$** (T-199): the three frame-invariant
  slots' sources and $C_0$ at $\eta_\ast$, in F9's environment and with Paper
  1's signs, by a fit in acoustic windows (pedestal, amplitude with its slope,
  phase), each series' sound horizon calibrated on known waves of its own
  shape. The Sachs–Wolfe and Doppler sources oscillate through zero at the
  table's sound horizon (0.992, 0.991) and in quadrature to 1.3% of $\pi/2$.
  Against the 3 November environment (`--antecedent`) the radiation era
  multiplies the Sachs–Wolfe wave at $\eta_\ast$ by 8 at $k\sim200$ and 44 at
  $k\sim500$ and lifts it off its pedestal. The frames agree to
  $2.5\times10^{-13}$, and $C_0$ under Paper 1's source is the antecedent's
  bracket $C_0-a\mathcal B_0$ exactly. It had read the antecedent's matching,
  start and potential, with a column that was $C_1$'s Thomson half and a sign
  count that could not see phase. D42 now runs in `run_all.py`.
- **D19 measures the 3 November table** on the live coefficients: $\gamma$ is
  5/2 as printed, 1/3 with $\alpha_0$ alone, and 0 with $a\mathcal B_0$ beside
  it, under the antecedent's matching and under Paper 1's source; $C_1$ and
  $C_2$ do not move with the row, and the ledger is clean. It had asserted 0
  for `"corrected"`, which meant both corrections on 21 October.
- **The suite passes on Windows** (T-198, T-200): the weighting freeze
  compares values at $10^{-7}$ rather than bytes, which the integrators'
  step control makes a fact about the platform; and the bundle's file order is
  POSIX parts on every machine, where `sorted()` on Windows paths had ignored
  case and failed the manifests while naming no file.
- **Corrected:** at step 3 halving $\eta_i$ moved $D_\ell$ by
  $1.5\times10^{-5}$ of its maximum (it is $1.3\times10^{-5}$ on the release
  tree, T-201), and below $\ell\simeq30$ the Planck curve lies within 1.8% of
  CAMB's shape (1.75% at $\ell=2$); these read $1.6\times10^{-5}$ and 1.7%.
- **T-195 amended:** the supplement fixes (F.1)'s overall sign by the
  harmonics, $\tau_0=-\delta T$ with the dipole shared. The control
  continuation hands over $\delta T$ and $-\tau_1$, every rank with the
  opposite sign; it returns only $\delta T$ and $\tau_1$, so nothing computed
  moves. The hand-over is repaired in the release's one change to
  `functions/` (`c8190a2`; see the release regeneration above).

### D44 and D45 on the solved potential, and what one spectrum costs now

- **D44 and D45 read the solved potential** (`potential="solved"`), and D44's
  check (b) compares the integrated source with each mode's own
  $-(\Phi_A'-\Phi_H')$ from `mode_history`, the one place a mode's dynamics
  are computed, where it read the released potential times $T(k)$.
- **D44:** the three conditions hold to $3.0\times10^{-13}$ and (b) to
  $4\times10^{-16}$ on all three backgrounds, and the slots give one $C_\ell$
  in both frames to $3.9\times10^{-14}$. **On Planck the assembly carries the
  series:** maxima of $D_\ell$ by the shared prominence rule at
  $\ell=210$, 480, 705 and 990 with the first trough at 375, the first maximum
  at $0.77\thinspace\ell_A$, where on the released potential it carried a single
  maximum at $0.71\thinspace\ell_A$ and no trough. The integrated slot's
  auto-spectrum is at most 0.38 of $C_\ell$, at the quadrupole.
- **D45:** the sum-back residual falls by 4.00 with the step on ΛCDM and Planck
  in both frames, so it is the direct integral's quadrature; $\int\mathcal V$
  on Planck is 0.99983 against 1 and also falls by four. At the first maximum
  twice the cross-spectrum of the Sachs–Wolfe and integrated slots adds 21% of
  $C_\ell$, in phase; from $\ell=2$ to 10 it is $-0.38$ to $-0.27$. The maxima
  are the same with and without the integrated slot.
- **Compute cost, re-measured on the released path** (README, *Compute cost*):
  `benchmark_single_run.py` times the radiation-era solve, the coefficients and
  the three slots per mode in the CDM frame, where it had timed (102)'s path.
  One spectrum, 4480 modes to $k=1500$ and 39 multipoles to 990, takes 2152 s
  on one core: 479 ms per mode, 77.5% of it the solve and 21.2% the
  projection.

### F11: the formation surface with the radiation era solved, v1.4.0's lead figure

- `scripts/figure_f10_formation_surface.py --radiation-era` draws F10's two
  panels with both slots on the potential solved through the radiation era,
  to $\ell=910$ and $k_{\max}=1500$, F9's. The accumulation checkpoints per
  mode outside the tree (`F10_MODE_CACHE`) and took 54 minutes on one core;
  the $\eta_0$ column is the full integral to $3.4\times10^{-14}$.
- The acoustic series is in place at decoupling, at an eighth of today's
  height. The late integrated Sachs–Wolfe term deposits a positive share at
  every multipole: 21% of $C_2$, 6% at $\ell=16$, 19% at $\ell=90$ where the
  potential is still decaying after decoupling, 8% at the first maximum, and
  under 2% from $\ell\simeq330$. On the released potential (F10) the same
  count is negative from $\ell=2$ to 25: that cancellation was the incomplete
  radiation era's.
- F11 moves from `DEFERRED` to `STAGES` in `run_all.py`, replotted from its
  stamped CSV, and is the README's key figure. `--high-res`, whose outputs
  left the tree with (102), is retired into it.
- `provenance/RELEASE-STATUS-v1.md` regenerates again. F9's status row named a
  test renamed at Stage A, so `make_release_status.py` had refused since then,
  and the notes of the previous change had not reached the generated file.

### The figures regenerated, and every generated CSV names the code that wrote it

- **F2 builds again (T-196).** Its $k$ grid stopped at 1900, and once the
  scattering-rate correction moved $k_D$ to 890.3 its own damping gate needed
  $k_{\max}\ge1910.4$: from before the v1.3.0 tag the generator computed for
  seven minutes and raised. The grid runs to 2000, where
  $e^{-(k_{\max}/k_D)^2}=6.5\times10^{-3}$. F5 and F7 sat on the same grid with
  no gate; they now check it against their environment's own $k_D$.
- **Every generated CSV carries `# sources:` (T-197)**, the digest of
  `functions/` and its generator: F1 to F7 beside F9, F10, D44, D45 and D46, and
  F4 also names the F3 it summed. `check_release_hygiene.py` fails on an
  unstamped generated CSV and lists every stamp the tree no longer computes,
  with a control in `tests/test_release_hygiene.py`.
- **F1 to F7 and F10 regenerated.** F3 to F7 had been drawn in mid-October,
  before the line-of-sight weight, the dipole's normalisation, the scattering
  rate and the source signs were settled, and under the opacity weight on
  (178) and (179); the printed weight has been the default since 19 October
  (A-2). Regenerated:
  - F3: the Doppler source of (178) carries the spectrum. $D_\ell/D_2$ falls to
    $0.25$ (standard CDM) and $0.34$ ($\Lambda$CDM) at $\ell=6$ and to $1.7$
    and $1.3\times10^{-3}$ at $\ell=252$, with no Sachs–Wolfe plateau (A-2,
    T-69). The two routes agree to the last bit;
  - F5: the two frames' totals differ by a median of 89%, worst 99.9% (T-59);
  - F2: $\sigma_{ab}\to0$ costs 0.06% at $\ell=2$ and 34% at $\ell=600$;
  - F6: the small-scale approximation leaves $10^{-9}$ to $10^{-7}$ of
    $C_\ell$ at $\ell\le7$;
  - F7: the dipole stands on each curve at $1.00\times$, and T-31 stands;
  - F10, on the one radiation-era start and the released potential: the late
    term deposits 1 to 15% above $\ell\simeq30$ and cancels 4 to 48% of
    today's $C_\ell$ from $\ell=2$ to 25, 32% at the quadrupole.

  Axes, floors and annotations that had been fixed for the old numbers are
  taken from the data, and the captions, the README and the release status say
  what the figures now show. D44 and D45 are listed stale until they are
  recomputed on the solved potential.

### The radiation era, step 3: the baryons' own term, and the registered test

Step 3 of `sec:a3-construction`, and the test registered on 4 November scored
after it, as registered.

- **The baryons carry their own term in both constraints**
  (`radiation_era.solve_mode`, `baryons="own"`, the default):
  - their weight is $W_b=\tfrac43RW_\gamma$, so (152)'s loading and the
    constraint are one momentum budget;
  - they move with the photon pair until $\eta_*$, $v_b=\tau_1$ and
    $\delta_b'=k\tau_1-3\Phi_H'$, and are released there as dust from the
    pair's velocity;
  - the CDM is carried separately, and the CDM frame is its velocity.

  Step 2's construction stays as `baryons="dust"`, the null control of (g1).
- **The energy constraint closes.** The solve never integrates it, and it now
  holds to $3.5\times10^{-10}$ of its terms at $\eta_*$ at every $k$ and to
  $5\times10^{-11}$ where the photons leave, where step 2 left it open by up
  to 3% (D46).
- **The registered test, scored on F9 and D46:**
  - (e): on Planck the two frames agree to $7\times10^{-15}$ at every
    multipole, and D46's spectrum to $1.5\times10^{-15}$ of its maximum;
  - (f): the first maximum of $D_\ell$ is at 205.5, against $206\pm6$. By the
    shared prominence rule the maxima stand at $\ell=210$, 480 and 720, with
    the first interior minimum at 360, between 300 and 900. CAMB's fall on the
    same multipoles;
  - (g1): unchanged, $2.6\times10^{-11}$; (g2): Einstein–de Sitter and ΛCDM
    are bit-identical to steps 1 and 2.
- **F9 at step 3, Planck:**
  - relative to $\ell=30$ the heights are within 6.4% of CAMB's at the three
    maxima, with an rms difference of 6.2% over $30\le\ell\le990$ and 15% at
    most, at $\ell=840$ in the damping tail;
  - below $\ell\simeq30$ the curve lies within 1.8% of CAMB's shape;
  - the baryons' own term raised the heights by up to 30% from step 2's.
- **Recorded beside the test (D46):**
  - halving $\eta_i$ moves $D_\ell$ by $1.5\times10^{-5}$ of its maximum,
    against the registered $10^{-4}$ ($1.3\times10^{-5}$ on the release tree,
    T-201);
  - the photons' anisotropic stress moves $D_\ell$ by 1.3% of its maximum;
  - $(\Phi_A+\Phi_H)/\Phi_A$ after $\eta_*$ outside the horizon has its
    extremum at $-0.0432$ at $1.63\eta_*$, against $-0.042$ near $1.6\eta_*$
    from the two-fluid potential with decoupling taken instantaneous;
  - the dipole in the constraint tends to the matter era's
    $-(k\eta/3)\Phi_A$, at 1.154, 1.057 and 1.024 times it at 3, 10 and 30
    $\eta_*$;
  - the solved late-time transfer stands within 12% of (J.5) from $k=0.1$ to
    1500, now that the baryons do not cluster before $\eta_*$.
- F9's note in panel (b) sits in the upper left, clear of the Planck curve's
  second and third peaks.

### The radiation era, step 2: the potential solved

Step 2 of `sec:a3-construction`: on a background with radiation, each mode's
potential is integrated with the matter and the photons from the one start,
with the baryons as pressureless matter in the constraint, and that one
$\Phi(k,\eta)$ drives the oscillator and fills the Sachs–Wolfe and integrated
slots. (J.5) is not applied to it.

- **The solve** (`functions/spectra/radiation_era.py`):
  - $\Phi_H$ from the momentum constraint, with the energy constraint as its
    check;
  - the CDM and baryons as dust, $\delta'=kv-3\Phi_H'$ and
    $v'=-\mathcal Hv-k\Phi_A$;
  - the photon pair (152)–(153) until $\eta_*$, then a hierarchy with the
    rank-0 and rank-1 gravitational sources, carried until the photons' term in
    the momentum constraint falls below $10^{-4}$ of the sum;
  - after $\eta_*$, $\Phi_A$ from the photons' anisotropic stress,
    $k^2(\Phi_A+\Phi_H)=-\tfrac85\mathcal H^2\Omega_\gamma\tau_2$.

  It is integrated in $\ln a$ with the background's closed-form
  $\mathcal H(a)$, and normalised so that the matter-era potential at $k\to0$
  is 1, as the released one is ($\Phi_i=\tfrac{10}9$).
- **Wiring.** `two_frame.mode_history` is the one place a mode's potentials,
  photon pair and CDM velocity are computed, and `coefficient_sets` builds both
  frames from it. Use `build_environment(potential="solved")`. The CDM frame
  is the solve's own CDM velocity. Where $\Omega_r=0$ the released potential is
  kept, so those backgrounds cannot move (the restated (g2)). The line of sight
  still reads the photon pair held from $6\eta_*$, as at step 1.
- **The CDM frame carries the photons' stress.** Appendix G's shear equation
  takes $\pi=k^2_{\rm phys}(\Phi_A+\Phi_H)$, which is zero wherever
  $\Phi_H=-\Phi_A$. The frame guard is read against the mode's own scale where
  $v'$ passes through zero.
- **T-194, found and repaired before the solve was released.** The
  leading-order start excites a solution that the momentum constraint carries
  and the energy constraint forbids. It grows as $a$ in the radiation era, and
  it left $\Phi(\eta_*)$ 6% high on Planck at every $\eta_i$. The start now lies
  on both constraints.
- **T-195, found and repaired.** The free-streaming continuation, a control,
  handed over the dipole with its sign reversed. No released figure used it.
- **Scored as registered** (D46, F9):
  - (e): the two frames give one $D_\ell$ to $3.2\times10^{-15}$ of its maximum (D46),
    and F9's worst multipole on Planck agrees to $1.1\times10^{-14}$;
  - (g1): the solve equals $D/a$ to $2.6\times10^{-11}$ on both $\Omega_r=0$
    backgrounds, against Heath's integral at the exact $a(\eta)$;
  - (g2): Einstein–de Sitter and ΛCDM are unchanged, bit for bit;
  - at $k\to0$ on Planck:
    - $\Phi(\eta_*)=0.9253872\thinspace\Phi_i$, Kodama and Sasaki's value to
      $3\times10^{-10}$;
    - the Sachs–Wolfe source is $0.37906\thinspace\Phi_A(\eta_*)$;
    - the radiation era's integrated term is
      $-0.05473\thinspace\Phi_A(\eta_*)$, against the registered $-0.05487$;
      the difference is the photons' free streaming, which the two-fluid
      value does not carry;
  - halving $\eta_i$ moves $D_\ell$ by $4.0\times10^{-7}$ of its maximum, against $10^{-4}$.
- **The energy constraint as step 2's measure of step 3.** With the baryon
  loading removed from (152) it closes to $10^{-10}$ at every $k$. With the
  loading it fails by up to 3% of its terms at $\eta_*$, because the momentum
  the photons give the baryons is not in the constraint, where the baryons move
  with the CDM. That residual is the baryons' own term.
- **The photons' stress.** After $\eta_*$, $(\Phi_A+\Phi_H)/\Phi_A$ reaches
  4.3% outside the horizon. Without it the energy constraint fails at
  $2\times10^{-4}$ to $4\times10^{-4}$; with it the constraint closes. On F9's
  spectrum the stress moves $D_\ell$ by 1.6%, and $D_2$ by $-9.8\times10^{-4}$ of its maximum.
- **F9 at step 2**, on Planck:
  - the first maximum is at 204.6 ($0.767\thinspace\ell_A$), from 188.1,
    against CAMB's 206.1 and CLASS's 206.2;
  - the even peaks appear, a shallow second maximum near 510 and a third near
    690;
  - below $\ell\simeq30$ the curve lies within 1.4% of CAMB's shape, where it
    lay at 0.54 to 0.62 against 0.78;
  - the heights are 15 to 25% below CAMB's between $\ell=60$ and 550.

  Einstein–de Sitter and ΛCDM are bit-identical to step 1. (f) is recorded
  here and scored after step 3, as registered.
- The solved late-time $\Phi(k)/\Phi(k\to0)$ is recorded against (J.5) at the
  shape parameter F9 uses, without a gate. It stands above (J.5): by 24% at
  $k=60$ and 40% at $k=136$. Two things contribute: equality here is at
  $z=5756$, because the radiation is photons alone, and at step 2 the baryons
  cluster with the CDM.

### The radiation era, step 1: one start

The construction is the supplement's `sec:a3-construction`, built in three
registered steps, each scored against the one before. Step 1 is the start
alone, on the released potential.

- **Every mode starts at one $\eta_i$**, deep in the radiation era and
  outside every horizon. On Planck $\eta_i=6.7\times10^{-6}$, where
  $k_{\max}\eta_i=10^{-2}$ binds before $a_i=10^{-3}a_{\rm eq}$ does.
- **The state there is the adiabatic growing mode:** $\delta T=-\tfrac12\Phi_A$
  and $\tau_1=-\tfrac12k\eta_i\Phi_A$, or the matter-era mode where
  $\Omega_r=0$. The code is `acoustic.common_start_eta`,
  `acoustic.adiabatic_growing_mode` and `acoustic_start="radiation era"`, set by
  F9, F10, D44 and D45. The instruments that measure (102) keep the derived
  start.
- **T-192 repaired.** Planck's Sachs–Wolfe source at last scattering, over
  $T(k)$, is smooth across $2.7<k<5.4$: 0.3513, 0.3510, 0.3508, 0.3488, 0.3453
  and 0.3408 at $k=2.6$, 2.7, 2.8, 3.5, 4.5 and 5.5. The derived start jumped
  from 0.185 to 0.296. As $k\to0$ the source is
  $2\Phi_A-\tfrac32\Phi_A(\eta_i)$ under the visibility.
- **T-193, found and repaired.** The derived start set $\tau_1=0$, which is not
  the growing mode. On Einstein–de Sitter it moved $(\delta T+\Phi_A)(\eta_*)$
  by up to 13% at $k=60$; given the growing mode's dipole, the derived start
  agrees with the one start to $1.5\times10^{-3}$.
- **F9 at step 1**, recorded on every background:
  - the first maxima are 159.6, 139.9 and 188.1 ($0.705\thinspace\ell_A$),
    from 165.4, 143.8 and 188.5;
  - the two frames agree to $3.3\times10^{-14}$;
  - on Planck $D_\ell/D_{30}$ for $\ell$ from 4 to 11 is 0.54 to 0.62, where
    it was 0.44 and CAMB holds 0.78.

  The Ω_r = 0 backgrounds move only by the start, as the restated (g2)
  requires; their move is T-193's. F10, D44 and D45 carry the step-1 start
  and are recomputed once, after step 3.
- F9's first-peak annotation sits in the empty upper left of panel (a), off
  CAMB's curve. The comment on `TAU_CONTINUATION` states T-147's measurement
  in place of the reading T-147 refuted.

### Changed

- `scripts/bump_release.py --open` follows the supplement's edition scheme: it
  flips the tree's three labels and opens this section, and no longer copies,
  renames or deletes the supplement, whose editions are declared on the
  README's `Supplement:` line.
- `scripts/bump_release.py` flips the README release-sequence table's status
  cell: `--to` turns the shipped line's row to *released*, and `--open` makes
  the new line's row the one *current* row. `tests/test_readme_artefacts.py`
  checks the cell against the header.
- **`RANK_ONE_SOURCE` defaults to Paper 1's signs.** The two-frame sets take
  no default: `two_frame.coefficient_sets` requires `source`, which is
  `"as built"` for (102) and every instrument that measures it, and
  `"paper 1"` for the frame-invariant line of sight
  (`covariant_coefficient_sets`). `two_route` builds (102) under
  `"as built"`, and `coefficients.rank_one_source` is the one way to choose
  for a block of code. Nothing (102) reports moves.
- **D44 and D45 enter `run_all.py`.** `--report` writes every number the
  report prints to CSVs stamped with the sources. `--replot` rewrites the
  report and the figure from them alone and refuses a stamp this tree did not
  compute (T-54), as F9 and F10 do.
- **D45's stored-moment rows start at each mode's own start** (T-192). Before
  the start the stored moment is held, so the comparison measures (106)
  against the stored moment and not the start rule.
- F9's first-peak marker stops just above the curves, below the legend.
- `make_manifests.py --check` lists a residual file's drift with the
  renderings'. F1's residuals regenerate different digits on every machine by
  design, which keeps them out of the binding manifest; the drift report left
  them out as well and so said they had not moved. That is what the v1.3.0
  release route saw as F1's drift: two renderings and a residual bound, none
  of them release-blocking.
- **The PDF gate reads contents, not clocks.** `check_release_hygiene.py`
  judges each input of the supplement by its git blob at the PDF's last commit
  against its blob now, wherever git can speak for both, and by mtime only for
  an uncommitted file. The commit clock it replaced called a PDF current
  against a branch made before the rebuild and merged after it; a test now
  builds that history and requires the gate to fail on it. The figures the
  supplement draws count among its inputs.
- **A skipped supplement build is counted.** Without `pdflatex`,
  `build_supplement.py` exits 3 instead of 0, and `run_all.py` reports the
  build and its overhang gate as not run: a failure of `--strict`, a reported
  line of `--rerun`.
- **F9 carries the v1.4.0 stamp**, the release that last changed what it
  shows; its files, caption, README links and the supplement's include follow.
  D44 and D45 write their v1.4.0 reports.
- The figure captions are restyled to the supplement's voice: claims are
  stated as the captions' own sentences rather than set in bold, and F6 is
  *The cost of each approximation*.

### Fixed

- **The README described v1.3.0 as unreleased after it shipped.** The
  release-sequence table still marked v1.3.0 current, and the F10 and F9
  sections, their artefact rows and *Where the implementation stands* still
  described the spectra (102) drew before the release. They now describe the
  released figures: one $C_\ell$ in both frames, the odd acoustic peaks
  present and the even ones absent, the late integrated Sachs–Wolfe term
  restored, and the low multipoles and peak heights that wait for the
  radiation era (A-3).
- **T-191: one $\kappa$ on every line-of-sight grid.**
  `RecombinationHistory.weights_on` interpolates $\kappa'$ onto a grid and
  integrates $\kappa$ there, so $W=e^{-\kappa}$ and $\mathcal V=\kappa'W$ are
  one function and its derivative on it. `two_frame`, `pipeline`,
  `two_route` and the handover emission all use it. On Planck the separate
  interpolation left $\int\mathcal V-[W]$ at $-8.6\times10^{-4}$ at every
  step. It now falls by four per halving: $-2.1\times10^{-4}$,
  $-5.4\times10^{-5}$ and $-1.3\times10^{-5}$ at 16 000, 32 000 and 64 000
  points. A grid of 8000 points, which serves every $k_{\max}$ up to about 670,
  is the recombination grid's own and does not move. So F9, D44 and D45 are
  recomputed at v1.4.0, and F10 is not.
- F9's per-background checkpoint kept ten digits, so a background resumed
  from it read the two frames' $10^{-14}$ gap as zero. It keeps every digit
  now. The released F9 was computed without resuming and is unaffected.

### Removed

- The high-resolution F10 of 26 October (two renderings and a CSV). It was
  drawn from (102), which the frame-invariant line of sight replaced, and
  nothing cited it. `--high-res` remains.

### Measured

- **T-192**, `tests/test_the_per_mode_acoustic_start_is_physics.py`. The start
  of each mode is derived from $kr_s$, and on Planck it puts the modes with
  $2.7<k<5.4$ on the matter-era initial condition after their potential has
  decayed: the Sachs–Wolfe source jumps from 0.185 to 0.296 between $k=2.7$
  and $2.8$. This is what (106)'s departure from the stored moment measured,
  not a grid. The test is written to fail when the radiation era repairs the
  start and the initial condition together.
- **D45 at v1.4.0, with one $\kappa$.** On Planck $\int\mathcal V\thinspace{\rm d}\eta$
  is 0.999833 at the released step and 0.999958 at half of it, where
  $W(\eta_0)-W(\eta_{\rm start})=1$: the floor is gone and what remains falls by
  four. Replacing $\mathcal V$ by $W'$ now moves the slots by at most
  $1.5\times10^{-4}$, from $8\times10^{-4}$. The stored $C_1^{\rm grav}$ under
  $\mathcal V$ against (106) integrated from each mode's own start differs by
  $6.7\times10^{-4}$ of the transfer on Planck at $k\le100$; integrated from the
  grid's start it was $1.3\times10^{-2}$, which was T-192.
- **F9 at v1.4.0.** One $\kappa$ moves the spectrum's shape by at most
  $1.2\times10^{-3}$ on Planck and $4\times10^{-4}$ on the other two
  backgrounds. The first maxima stay at 165.4, 143.8 and 188.5, and the two
  frames still agree to $1.3$, $3.5$ and $1.1\times10^{-14}$.

### Planned

- **A-5, the tight-coupling transition**, moves to v1.5.0 (PI, 19 November
  2026): the photon pair carried through the transition, with slip and a
  growing quadrupole, in place of the held moments. It is the precondition of
  second order in the shear, whose coupling enters the oscillator through the
  quadrupole tight coupling suppresses, and its registration comes first.
  With it go $k_D$ at the baryon loading the oscillator runs at (T-21) and
  $\Omega_r$ in `LCDM_MODEL`. v1.4.0 is the radiation era (A-3) alone.
- D3 stays deferred to v1.5.0 (S45). F11, deferred to v1.4.0, is drawn and its
  deferral discharged.

## [1.3.0] — 2026-11-04

Tag `v1.3.0` on `0fd58a9`. Archive `frame-covariant-cmb-reproducibility-v1.3.0.zip`, 331 files, SHA-256
`57b095c81a16c388d3cc4b722000216afa11fed61e02436b19a0e040e8f31db7`.

### Added

- `functions/spectra/line_of_sight.py` — **the line of sight in
  frame-invariant slots**, the supplement's eq:assembly-invariant. With
  $G=C_1^{\rm grav}-C_2'$, $\int W\lbrace C_0K+C_1K'+C_2K''\rbrace$ becomes a Sachs–Wolfe
  slot $-\int\mathcal V GK$, a Doppler slot $-\int\mathcal V(\hat v_B+C_2)K'$
  and an integrated slot $\int W(C_0-G')K$, plus an end-point term that
  touches only $\ell\le1$. Each slot is invariant under a change of frame at
  every $\eta$, no coefficient holding $\kappa'$ is differentiated, and the
  photon moments are read only where photons scatter: in the Newtonian frame
  the integrated slot's source is $-(\Phi_A'-\Phi_H')$. `three_slots` is the
  physics; `slots` keeps the five-term form and the direct integral beside it
  as checks.
- `coefficients.RANK_ONE_SOURCE` — Paper 1's eq:B carries the rank-one
  gravitational source with the sign opposite to the Thomson term, and
  carries $a\mathcal B_0=-\tfrac k3\tau_1$ in $C_0$. The two are one switch
  because either alone breaks a frame condition.
  `two_frame.covariant_coefficient_sets` and `line_of_sight_inputs` build the
  slots' inputs under it; the module default stays `"as built"`, which is the
  antecedent (102) path, until the default is moved.
- **D44** — the assembly with Paper 1's signs, scored as registered on three
  backgrounds. The three frame conditions hold to $3\times10^{-13}$; one
  $C_\ell$ in both frames to $4.2\times10^{-14}$; the odd acoustic series on
  Einstein–de Sitter (165, 495; trough 360) and ΛCDM (150, 450), and one
  maximum on Planck, at $0.71\thinspace\ell_A$.
- **D45** — the slots summed back to the integral they rearrange. Built from
  one set of arrays, the three slots plus the end points against the direct
  quadrature: the difference falls by exactly four when the $\eta$ step
  halves, in every band to $k=1500$ and in both frames, so it is quadrature,
  and it sits in the direct integral; the slots move by at most
  $6\times10^{-5}$ when the step halves. The photon moments stored after last
  scattering move the direct integral by $10^2$ of the transfer and the slots
  by at most $1.3\times10^{-2}$. The slots' cross-spectra put Planck's
  cancellation at $\ell\lesssim30$, between the Sachs–Wolfe and integrated
  slots, and find none across the acoustic band. The one floor the step does
  not move is the visibility against the opacity's derivative, finding
  **T-191**.
- `scripts/figure_f10_formation_surface.py` — **F10**, and it is the release's
  new key figure. The fraction of today's $C_\ell$ already in place at each
  conformal time, six multipoles, three backgrounds, both frames. **Every curve
  is complete at recombination and the late share is 0.0000 everywhere**, where
  $\Lambda$CDM and Planck require $\mathcal O(0.1)$ at $\ell=2$ — the late
  integrated Sachs–Wolfe effect — and Einstein–de Sitter requires exactly zero.
  The EdS null control is what makes it a defect rather than a numerical
  artefact. *That was (102). Drawn with the assembly, the late share is
  restored; see* Changed. Mechanism: **B-17 (i)**, the bulk bracket carried at
  $\mathcal V\mathcal D$ where the by-parts wants $W$. Finding **T-128**.
  **F9 is not deprecated by it** and moves down one section: F9 says *where*
  the power lands in $\ell$, F10 says *when* it was laid down.
- `scripts/diagnostic_d30_formation_surface.py` — **D30**, F10's instrument,
  at twenty-four slices against the figure's sixteen. Two gates: the $\eta_0$
  slice must equal the released quadrature it decomposes (**1.15e-12**), and
  non-monotonicity is reported rather than assumed.
- `captions/F10-formation-surface.md` — F10's caption, which is its
  specification (**V15**), including what the figure does *not* establish.
- `scripts/_fingerprint.py` — one definition of the cached-artefact digest,
  shared by F9 and F10. Finding **T-129**.
- `tests/test_cache_fingerprint_is_path_independent.py` — eight tests holding
  T-129 shut, with the negative control **T-44** requires: the superseded rule
  is reproduced in four lines and shown to be blind to a lazily-imported
  module.
- `functions/spectra/integral_solution.py` gained `eta_slices` and
  `IntegralSolution.partial_bulk` — the bulk accumulated cumulatively in
  $\eta$ **inside the released quadrature**, one pass rather than one spectrum
  per slice, so there is no second definition of the integral to drift.

- `scripts/_versions.py` — the one module that says what version this tree is.
  `CITATION.cff` states the **released** version, `README.md`'s header states
  the **tree** version, and all three supplement filenames derive from them.
  Nine string literals naming the live supplement became zero.
- `scripts/check_release_hygiene.py` — release-blocking gate beside
  portability. Every text file must decode as **UTF-8 with no NUL byte**; the
  supplement's generated artefacts must name **only** the source the build is
  pointed at; and no script but `_versions.py` may spell a supplement filename
  as a string literal. Finding **T-50**.
- `scripts/bump_release.py --open X.Y.Z` — the symmetric half of `--to`. Flips
  the three tree labels and the README's supplement links, opens the changelog
  section, copies the supplement forward with its `\date` and its own `\input`
  repointed, and removes the previous release's build outputs (**S36**).
- `tests/test_release_hygiene.py` — four negative controls that rebuild each
  file that shipped in the v1.2.0 archive and assert the gate refuses it.

- `scripts/diagnostic_d9_acoustic_scale.py` — **D9**, the acoustic scale
  against *Annals II*'s own printed formula ℓ_j = |r_θ/r_s| jπ. Both sides are
  computable in this bundle with no external code, and nothing compared them
  until now. It disagrees by a factor of **2.0–2.8**. Finding **T-51**.
- `tests/test_acoustic_scale.py` — eight tests pinning T-51's measured values,
  **written to fail when the defect is repaired** so the record cannot go out
  of date quietly (**S33** clause (d) applied to a second finding).
- `run_all.py` `DEFERRED` carries T-51's fix targeted at **v1.3.0**, so
  `check_deferrals` refuses a v1.3.0 release that still has it. The T-47
  mechanism used for a *defect* deferral rather than an artefact one.

### Changed

- **F9 and F10 draw the assembly**, with Paper 1's source signs, in place of
  (102). F9's first maxima: Einstein–de Sitter 165.4, ΛCDM 143.8, Planck
  188.5, against CAMB's 206.1 and CLASS's 206.2; the two frames agree to
  $3.5\times10^{-14}$. F10 now shows the late integrated Sachs–Wolfe term
  that (102) could not carry: on Planck it deposits 22–54% of today's
  $C_\ell$ at $\ell=2$–$4$ after the visibility has closed. The even peaks
  are absent on every background, because the oscillator is not yet driven
  by the decaying potentials (A-3, deferred to v1.4.0).
- **The acoustic start is derived per mode from k** — `pipeline.run` takes
  `acoustic_start`, defaulting to `"derived"`: each mode is integrated from the
  η at which k·r_s(η) ≤ 0.1, which is what (180)'s δT(0,k) = −⅔Φ_A(0,k),
  τ₁ = 0 means by *at the big bang*. Peak spacing against *Annals II*'s own
  Δℓ = π r_θ/r_s: **0.995 (EdS), 0.999 (ΛCDM), 0.998 (Planck)**, from 2.95,
  2.85 and 2.11. The C_ℓ spacing for Planck parameters is **284** against
  CAMB's and CLASS's **285.5**, from 589.7. Decision **S40**, finding **T-51**.
  `acoustic_start="z_max"` reproduces the old behaviour exactly and is kept as
  an executable control.
- `potentials` takes `constant_below`, so Φ_A's normalisation comes from one
  reference rather than from the caller's first grid point — grid-independent
  to twelve figures, and the precondition for a per-mode start.
- `acoustic.sound_horizon`'s docstring claimed ∫₀^η and returned ∫_{η₀}^η. It
  now says so, and `sound_horizon_from_zero` is the quantity (180) means.
- New derived quantities: `acoustic_start_eta`, `required_acoustic_points`,
  `matter_domination_eta`. Four new grids registered (41 of 41).

### Found


- **T-51 — the acoustic oscillation starts at z = 3000 and discards half the
  sound horizon.** The PI asked whether the visibility over-damped the acoustic
  peaks; it does not touch them — (177) is a boundary term at η\*, never
  integrated against 𝒱, and k_D carries Silk diffusion alone. The peaks are not
  damped, they are **in the wrong place**: our period is 589.7 in ℓ against
  CAMB's and CLASS's 285.5, and a damping envelope cannot change a period.
  `pipeline.run` hands `solve_acoustic` a grid starting at
  `RecombinationHistory.build`'s `z_max = 3000.0`, which discards 51–64 % of
  r_s(η\*) = ∫₀^η\* c_s dη. Confirmed by construction: starting at z = 2×10⁵
  reproduces CAMB's spacing to 1.6 %. **Q8 is answered** — its ours/CAMB = 0.14
  at ℓ = 720 was our trough compared with CAMB's second peak.
- Criterion 5b could not see it: both its routes take the same
  `solve_acoustic` call on the same truncated grid, and
  `acoustic.sound_horizon` carries the identical truncation independently.
  **S4c vindicated concretely** — the external comparison, demoted from gate to
  context, is the only instrument in the bundle that could detect it.

### Fixed

- **F9's replot did not reproduce F9.** It weighted the $D_\ell$ shape by
  $\ell(\ell+1)$ a second time, which moved the printed first peak from 189 to
  278, and it read a frame gap of $3.5\times10^{-14}$ as zero from a CSV written
  to ten figures. F9 and F10 now draw from the CSV they write, F9's at
  seventeen figures, so the release route's replot is the figure. F9's legend
  sits in the north-east, in one column, above every curve.
- `scripts/bump_release.py` flips the supplement's computational label
  (`computational v1.3.0-dev`), which is where the `\date` line carries it since
  the supplement started numbering its own editions.
- **T-129 — the cached-figure guard digested the code *path*, not the code.**
  `source_fingerprint` hashed every `functions.*` module *present in
  `sys.modules`*, which differs between the compute branch and the `--replot`
  branch: `peebles` is imported lazily, so on the branch that **reads** the
  cache it was not in the digest at all. That is a false-validation hole inside
  T-54's own instrument — a changed recombination history would not have
  invalidated a cached spectrum there. Both callers now digest a declared set
  walked from disk. F9 and F10 are regenerated rather than waived.
- **The README artefact table was not being checked above one digit.**
  `tests/test_readme_artefacts.py`'s row regex read `[FD]\d`, so `**D10**`
  through `**D18**` matched nothing and were silently skipped while
  `test_the_table_is_not_empty`'s `>= 10` floor went on passing on the
  single-digit rows. Fixed to `\d+`, and a second, looser reading of the same
  table is now compared against the strict one — a count threshold cannot
  detect a parser that sees most of a table. That comparison immediately found
  a thirty-ninth row, **D9**, whose evidence cell contains an escaped pipe the
  cell pattern stopped dead at.
- **The README's diagnostic table was twelve diagnostics behind the tree.**
  D19 through D30 — the whole of the current line of investigation — were in
  the repository and not in the public table. Added, and the prose count
  corrected from "nine figures and eighteen diagnostics" to ten and
  twenty-nine.

- Three files entered the v1.2.0 release archive that nothing in the bundle can
  read or rebuild: a **UTF-16LE** `SUPPLEMENTARY-MATERIAL-v1.0.0.tex`, a
  `figures-v1.0.0.tex` byte-identical to its v1.2.0 successor, and a
  `supplement-v1.0.0.pdf` left behind when the build was repointed. All three
  are inert — the harness opens none of them and the archive reproduces — and
  **the v1.2.0 tag is not moved** (**S39**). Removed here. Finding **T-50**.
- `README.md`'s version-suffix paragraph stated one convention where two
  operate, and named v1.1.0 as the current documentation two releases on.
  Figures and tables carry the release they were *introduced* in; the
  supplement carries the release it *belongs to* (**S36**).

### Decisions

- **S36a** — S36 binds from v1.2.0 forward. No v1.0.0 supplement was ever
  frozen, so there is none to restore; the v1.0.0 document of record is the
  release asset at that tag and its archived DOI.
- **S39** — a released tag is never moved, and a patch release is not cut for
  content nothing reproduces against. A release is corrected by a new release,
  never by rewriting an old one.

## [1.2.0] — 2026-10-16

v1.2.0 is **the full linear source and the audit of it** (S26): an extension of
the linear theory in covariant $1+3$, and a check on the antecedent's own
algebra in the sectors its specialisation discards. Criterion **5b** closes
here.

### Added

- `functions/spectra/two_route.py` — the audit made executable. *Annals II*
  writes its integral solution **twice**, as (102) carried with a generic $u^a$
  and as the source assembly (177)–(179) in the Newtonian frame, and recovers
  the second from the first symbolically; nothing evaluates both and compares
  them. This evaluates both from one setup and states, in
  the module, every input they share — because a comparison that holds an input
  fixed cannot check that input (**T-3**).
- `scripts/diagnostic_d8_criterion_5b_gate.py` — **criterion 5b's gate**
  (decision **S4c**), in `run_all.py`. Three backgrounds, nine modes
  $0.3\le k\le600$, $2\le\ell\le600$: worst $9.5\times10^{-6}$, median
  $2.7\times10^{-8}$, gate $10^{-3}$.
- `functions/spectra/two_frame.py` — (102) evaluated in two frames, which is
  what F2, F5 and F7 are drawn from, with the transfer function driving the
  acoustic oscillation per mode (**T-37**).
- `functions/background/flrw.py` — `PLANCK_MODEL`, the stamped Planck 2018 VI
  column with a photon-only radiation era, $\Omega_\gamma h^2$ **derived** from
  $T_{CMB}$ rather than quoted. It reaches $z_{eq}=5756.0$ against CAMB's and
  CLASS's 5756.0 by an independent route.
- `scripts/make_reference_spectra.py` and `reference/` — CAMB 2.0.5 and CLASS
  v3.4.1 stamped, specialised **down** to what this bundle contains:
  $N_{eff}=0$, no reionisation, no lensing, no tensors, helium explicit.
- `scripts/make_release_status.py` — decision **S27**'s maturity ladder,
  generated and **verified**: a rung whose module, object, test or harness entry
  is missing fails the script rather than appearing in the record. It caught
  five of its own claims on its first run.
- Figures **F2**, **F5** and **F7**, each reporting what it measures rather than
  what it was expected to: F7's planned claim was false (**T-31**), and F2's
  caption was rewritten from its measured shape.

### Changed

- **S4c** — criterion 5b's tolerance moves onto this bundle's own pipeline, with
  CAMB and CLASS reported alongside as context. S4b's floor — the two codes'
  mutual difference, 0.370% across the peaks — is superseded as the threshold
  and kept as the scale: a slow-decoupling solution with no polarisation
  hierarchy and no neutrino anisotropic stress cannot meet two full Boltzmann
  codes, and a criterion that can only be failed is not a criterion.
- **S29/S29a** — the project's word for a choice of $u^a$ is **frame**;
  *threading* returns for the velocity field carried through the propagation,
  and *gauge* is not used.
- **S31a** — $16/15$ is *Annals II*'s own corrected coefficient, not a departure
  from it (**T-43**). `F2_DEFAULT` moves to the polarised value and the legacy
  constants are removed.
- **S28** — F5 is drawn in the rank decomposition $C_0,C_1,C_2$, which (89)
  produces and which is defined in every frame, rather than the Newtonian
  three-way split of §7.1.1.
- **S23 is falsified by its own premise** and recorded as such: at linear order
  every $\ell\pm1,\ell\pm2$ coupling is a product of two first-order quantities
  and is dropped, so there is no first-order generic-$u^a$ hierarchy to build.
  The $\ell\pm2$ shear couplings are v1.5.0's subject, where **S2** had them.

### Fixed

- **T-17**, **T-18** — an $\ell$ ceiling of 507 set by a quantity equal to one,
  and the 1.4 GB Bessel table it was hiding.
- **T-32** — every v1.2.0 figure was drawn on a $k$ grid stopping at the peak of
  the shear integrand. Raised to 1900; the lesson is to vary the *limit* and the
  *resolution* separately.
- **T-34** — F7 sized its $\eta$ grid for $k=140$ and integrated to $k=420$.
  `check_k` now refuses.
- **T-37** — the potentials had no $k$ in them, so nothing oscillated.
- **T-41**, **T-42** — the Sachs–Wolfe plateau on the two-frame path, diagnosed
  wrongly twice and settled as approximation **A-2**, a documented property of
  what (102) prints.
- **T-44** — criterion 5b's gate printed PASS on a `nan`, because
  `nan >= gate` is `False`. A gate that cannot fail is not a gate.
- **T-45** — the two-route agreement had been measured on a fixed 4 000-point
  grid and a frozen acoustic tail, on which both routes were un-converged *in
  the same direction*. The grid is derived from $k$ now, as everything else in
  this bundle is.

### Shipped as a stated limit

- **T-46 / Q7 / S33** — the recombination grid sets the primary source at
  $\eta_*$ and nothing derives it: refining it moves that source by **1.2%**,
  four times criterion 5a's measured 0.26%. Both routes share it, so criterion
  5b's gate cannot see it — **T-3** with the subject changed. **Measured,
  declared, and scheduled**: decision **S33** derives the grid immediately after
  the v1.2.0 tag, with five acceptance conditions, so the release closes on the
  numbers it was measured with. Every tolerance v1.2.0 states is wider than the
  bound.

### Raised, not taken
- **T-38 part (1)** — the portable manifest canonicalises by rounding to a
  string, which cannot express a tolerance. Three designs recorded.

## [1.1.0] — 2026-10-12

### Added

- `functions/spectra/peebles.py` — **Peebles recombination**, the effective
  three-level atom, and v1.1.0's named deliverable. Freeze-out comes out at
  $2.15\times10^{-4}$ against the standard $\sim2\times10^{-4}$, and it moves the
  visibility peak from $z\simeq1300$ (Saha) to $z\simeq1107$, against a standard
  1080–1100, while **widening the function by about 40%**. The width is what
  fixes the Silk damping envelope, which is why criterion 5b was blocked on this
  (S18). What is *derived* and what is *imported* is tabulated in the module
  docstring: the ODE structure and $\beta_B$ by detailed balance are derived, and
  $\alpha_B$, the atomic constants and the RECFAST fudge factor are imported with
  their sources. **The fudge is a named parameter, not a buried coefficient**, and
  `tests/` measures what it is worth.
- `functions/spectra/decoupling.py` — a `Recombination` enum. **`SAHA` remains
  the default**: flipping it changes every number in every released figure, which
  is a decision to be taken once with the before-and-after in view, not a side
  effect of adding a module.
- `functions/spectra/frame_transform.py` — the threading change made numerical.
  $\tilde\Phi_A=0$ and the Weyl invariant $\Phi_A-\Phi_H$ both hold to
  $1.1\times10^{-16}$.
- `functions/frames.py` — the curvature half of criterion 2:
  `weyl_invariance_residual` is identically zero, **with a negative control**
  showing it fails for any other potential rule, plus the dipole and
  $\ell\ge2$ statements as callable functions.
- `scripts/make_release_archive.py` — finding **T-13** closed. It found a real
  defect on its first run: `dist/` was not gitignored, so a release archive
  would have entered the fingerprint it was an archive of.

### Fixed

- `functions/spectra/sources.py` — a docstring that asserted a frame invariance
  the equations cannot have. Finding **T-14**.

### Changed

- **S21**: F5 and F7 move from v1.1.0 to v1.5.0, and F2 joins them — all three
  wait on the generic-$u^a$ hierarchy, not on figure work.

## [1.0.0] — 2026-10-05 *(tag date; the GitHub **release** is dated 9 Oct)*

> **The two dates are not in conflict and neither is verified here.** This
> heading was written on 2026-10-20 from the supplement's own front matter,
> *"First public analytical reproducibility release: v1.0.0, 5 October 2026"*.
> The GitHub releases page, read the same day, dates the **release object**
> 9 Oct — and v1.1.0 shows the same pattern, tagged 12 Oct (`dist/`) and
> released 14 Oct. A tag and its release are different events. **Neither date
> has been read off `git log`**, which is the artefact that settles it:
> `git log -1 --format=%ai v1.0.0`. Until it is, this line is the supplement's
> date and says so.

### Added

- `functions/background/flrw.py` — the expansion law **derived** from the $1+3$
  covariant energy constraint, so that (185) and (G.3) are checks on this bundle
  rather than sources for it. `CDM_MODEL` and `LCDM_MODEL` are *models*; the CDM
  *frame* is the total-energy frame and lives elsewhere (decision S8).
- `functions/spectra/sources.py` — the three temperature sources (177)–(179) and
  the integral solution (176), which returns $\alpha_\ell^{-1}\tau_\ell$ and is
  checked against the free-streaming projection of `functions/harmonics/`.
- `functions/spectra/decoupling.py` — optical depth, visibility (101), the
  diffusion scale (168), and **both** weightings of the integrated source.
- `functions/spectra/acoustic.py` — the acoustic pair (152)/(153), with the
  printed oscillator (154) recovered symbolically and the dropped term named.
- `functions/spectra/transfer.py` — (J.1), (J.3) and the transfer function (J.5).
- `functions/spectra/angular.py` — (186), (187) and (188): both routes to
  $C_\ell$, computed rather than asserted to agree.
- `functions/harmonics/external.py` — **Wilson Eq. (8)** as a fourth external
  hierarchy, integrated complex and as printed, in the imaginary convention.
- `provenance/EQUATION-NUMBERS-ANNALS-II-v1.md` — the generated label→number map
  from the accepted manuscript, which caught a tight-coupling mis-citation.
- `provenance/SOURCE-APPROXIMATIONS-v1.md` — **deliberate narrow choices of the
  source**, kept separate from defects (decision S15, approximation A-1).
- `COLD-START.md` — the resume file. **Removed again before release**: it was
  working scaffolding, not a reader's artefact. It carried a session status
  block that went stale within days — at removal it reported the wrong
  acceptance-criteria set, contradicted itself on the findings count in a single
  cell, named one figure where three had been generated, and listed as "next"
  two stages that were done — and it opened by telling a reader to read it
  first. Its durable content was already elsewhere: the run instructions in
  `README.md`, the rules in `provenance/DECISIONS-v1.0.0.md`, the `k_com`/
  `k_phys` discipline in the corrections record. Nothing was lost.

### Changed

- Findings renumbered **G1–G10 → B-1–B-10**: Annals II's own appendix equations
  are (G.1)–(G.3) and the two collided (decision S13).
- `delta_over_pi` → `delta_over_four_pi`. It returned $\Delta_\ell/(4\pi)$ while
  its name said otherwise; the two-route $C_\ell$ comparison caught the resulting
  factor of four before it reached a figure.
- Criterion 1 restated for **four** external hierarchies in two normalisations
  *and* two phase conventions; F1 redrawn with four panels.
- Criterion 5b: compare against CAMB and CLASS with a **measured** tolerance
  (decisions S4a, S4b).
- $\Lambda$CDM corrected from v2.0.0 to **v1.0.0** in the supplement's
  interpretive limits, where stale text had survived the scope decision.

- House layout, root files and licences: MIT for code, CC BY 4.0 for the
  supplement, text, captions, generated figures and generated tables.
- `provenance/ANNALS-II-ANTECEDENT-AND-CORRECTIONS-v1.md` — the corrections
  record, with findings B-1 and B-2.
- `provenance/OPEN-QUESTIONS-v1.0.0.md` — specification questions raised before
  code was written rather than resolved in flight.
- `functions/harmonics/weights.py` — PSTF weights as exact rationals, each cited
  to a published equation number.
- `tests/test_appendix_f_chain.py` — the Appendix F acceptance spine as
  arithmetic on the printed equations; no convention imported.
- `scripts/run_all.py`, `scripts/make_manifests.py`, `scripts/sync_conventions.py`.
- *Disclosure of AI assistance* in `README.md`.
- `captions/FIGURE-PLAN-v1.0.0.md` — the agreed specification for the figure set
  F1–F8 and the diagnostics, with colour roles and panel structure.

- `config/implementation-register.toml` and `scripts/make_tables.py` — the audit
  spine: published equation → provenance → `.py` file and object → test, generated
  into `tables/` and included by the supplement.
- `tests/test_register.py` — resolves every reference in the register, so the
  audit tables cannot drift from the code.
- `functions/harmonics/free_streaming.py`, `functions/harmonics/external.py` —
  the recursion in three normalisations, and the external hierarchies as
  printed in their own papers.
- `functions/plotting/style.py` and figure **F1**, the Appendix F match.

### Changed

- Figure set revised with the PI: the released set is now F1–F8, organised around
  the angular autocorrelation, the source decomposition of §7.1.1 drawn in two
  frames, and frame specialisation from a generic $u^a$.
- The $\pm(\ell+2)$ control is **withdrawn from v1.0.0** and replaced by a
  relative-sign control on the free-streaming bracket, in `diagnostics/`. The
  $\pm(\ell+2)$ term is second order and is not in this release's physics.
- v1.5.0 restated as a **recovery and check** of v1.0.0 rather than an extension
  of it, in the version-control policy and the supplement.
- Palette re-validated against the house surfaces rather than inherited.
- Criterion 5's range derived and closed: $2\le\ell\le20$ at 5%, generated by
  `scripts/derive_ell_range.py` rather than asserted.
- Finding **B-3** recorded: Annals II's Bessel identity (199) is correct only at
  even $m$; (204) and (205) inherit a constant error.
- `make_manifests.py` now distinguishes **append** from **rewrite** on the
  corrections record. Hash-freezing it raised a release-blocking alarm every time
  a finding was added — an alarm that fires on success trains people to ignore
  it. The guard now fails only if recorded bytes change.

### Notes

- Equation numbers in this bundle are **published** numbers, resolved from the
  published PDFs. The published and arXiv numberings differ, and not by a
  constant offset.
