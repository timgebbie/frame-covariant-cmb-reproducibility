# v1.6.0 — the second order in the shear

This is the release the repository is named for. It keeps Paper 1's
$\mathcal O(\varepsilon^2\ell)$ couplings, the products of two first-order
quantities that the linearised hierarchy drops, and computes them in the
exact $1+3$ radiation hierarchy. They are the hierarchy's own route to
gravitational lensing, so the expected result is standard lensing and nothing
beyond it: a contribution to $C_\ell$ that is quartic in $\Phi$. The test was
registered in supplement v1.6.2 before any of it was built, restated where the
build measured it (v1.6.3 to v1.6.13), and scored in v1.6.14; the tag carries
v1.6.15, which restates five of D44's quoted numbers at rounding. Every gate
passes. With its new terms switched off, v1.6.0 reproduces v1.5.1 bit for bit.

## How it is built

- **Step 1, the seamless control** (D49). The hierarchy's own second-order
  drift, from Paper 1's Table I, is integrated along the ray against each
  source lensed by its own $\psi$, with the aberration at emission, on 36
  pairs of modes named before the run. The other products of two first-order
  quantities, the remainder, are recorded beside it (D53).
- **Step 2, the production route** (D52). PLANCK's temperature and lensing
  potential come from the same modes through S24's interface. The lensing
  potential is built from $\Phi_A-\Phi_H$ of the bundle's own solve, and the
  whole sky is remapped after the primordial step. The source-distance bias is
  recorded (D50).
- **Step 3, the frame at second order** (D51). The CDM threading's drift is
  built from its own three parts and relabelled at the receiver. It must equal
  the Newtonian drift less the emitter's term.

## The registered test, scored

The registration is the supplement's `sec:v160-construction`; the scoring is
`sec:v160-scored`.

| gate | instrument | result |
|---|---|---|
| *(n)* the six coefficients, derived in symbolic $n$ | c18 | exact |
| *(o)* containment: the new terms off reproduce v1.5.1 | `check_containment.py` | bit for bit on CDM, ΛCDM and PLANCK, both threadings |
| *(p)* zero on FLRW, bilinear | **D49** | exact |
| *(q)* the drift is the deflection, counted once | **D49** | $3.8\times10^{-11}$ of the drift, against $10^{-2}$, on 36 pairs |
| *(r)* each half of the deflection is its own | **D49** | $1.9\times10^{-11}$, against $10^{-2}$ |
| *(s)* the same sky in two threadings | **D51**, **D52** | $4.0\times10^{-5}$ of the drift, against $10^{-2}$, both orderings; the control misses by at least 0.39; the lensed spectrum agrees to $5.4\times10^{-15}$, against $10^{-12}$ |
| *(t1)* quartic | **D52** | $3.78\times10^{-2}$, against $5\times10^{-2}$ |
| *(t2)* the variance is conserved | **D52** | $6.31\times10^{-4}$, against $10^{-3}$ |
| *(t3)* standard lensing | **D52** | $3.82\times10^{-10}$ of $C_\ell$, against $10^{-3}$, CAMB's all-orders correlation-function method run on the bundle's own inputs as a check |
| *(u)* polarisation held fixed | **D52** | $1.1\times10^{-16}$, against $10^{-10}$ |
| *(v)* the input range | **D52** | $8.19\times10^{-5}$, against $5\times10^{-4}$ |
| *(w1)*, *(w2)* the interface and the quadratic scaling | **D52** | $0$ and $3.2\times10^{-16}$, against $10^{-10}$ |
| *(w3)* the higher orders, recorded | **D52** | $1.14\times10^{-2}$ of $C_\ell$; 2.47 times *(t1)* in its measure, against $8/3$ for one next order |

*(t1)*'s 3.78% and *(t2)*'s $6.31\times10^{-4}$ are floors, not slack. Step 2
remaps the whole sky, so the deflection's higher orders are formed, and *(t1)*
and *(w3)* measure them by two independent routes that agree.

## Recorded, not gated

- **The remainder** (D53), the summed cross field of both orderings: the time
  delay plus everything else, the latter at most $7.4\times10^{-2}$ of the
  drift. The time delay reaches 1.2 of the drift where the lens mode is longest
  and at right angles; its share of $C_\ell$ is an estimate, below $10^{-4}$ of
  lensing, and v1.6.0 does not form it.
- **The source-distance bias** (D50): below $7.3\times10^{-6}$ of $C_\ell$ at
  16 late shells, an upper bound that falls as the split is refined
  ($1.2\times10^{-5}$ at 8, $2.3\times10^{-5}$ at 4), against the expected
  $10^{-3}$.
- **The frame at first order** (D44): the three-slot frame residual is
  $1.9\times10^{-14}$; D45's closure of the six is $6.7\times10^{-16}$.

## Stated limits

- **D48's score *(ii)* fails on two modes** of the photon exit's sample
  below $k=30$, added at this regeneration: $k=3.063$ at $2.2\times10^{-4}$ and
  $k=3.398$ at $1.6\times10^{-4}$ of the mode's largest transfer, against
  $10^{-4}$. There, from $k\simeq2$ to 5, the exit's period runs past
  $\eta_0$. The failure is inherited from v1.5.1, not made by v1.6.0, and it
  is registered for a later release (T-222).
- **The temperature only.** The Thomson return is unpolarised, at
  $\bar f_2=\tfrac1{10}$; $\tfrac14$ is a measured sensitivity. Above
  $\ell\simeq720$ the polarised return does not close the distance to CAMB,
  and that cause is open.
- **No neutrinos and no reionisation** in the matched inputs: $N_{\rm eff}=0$.
- **The scalar sector only**: the tensor shear is not computed.
- **No claim to match CAMB or CLASS.** They are comparators: drawn beside the
  bundle's curves and run as a check on its own inputs, never a source.

## Also in this release

- **F12, the key figure**, in three rows:
  - (a) the spectrum, unlensed and lensed, with the frame inset;
  - (b) what is recovered at both polarisation settings;
  - (c) the change lensing makes;
  - (d) a simulated $10^\circ$ sky;
  - (e) the deflection's two halves in the Newtonian threading.

  It is drawn from D52's record, and its furniture is checked.
- **The tip streamlined:** earlier release notes are in `release-notes/`,
  dead diagnostics are retired to `provenance/RETIRED-v1.md` with the tag that
  last carries each, and the keep-or-retire rule is a gate.
- **The supplement is split** into `supplementary-materials/main.tex` and its
  pieces; its edition for this release is **v1.6.15**, which restates five of
  D44's quoted numbers at rounding after v1.6.14 scored the test.
- **D44's report** reads its cache inside `with` (T-220's closing); the
  regeneration found it.
- **The regeneration ran as two run packages** on the PI's machine and was
  gated on Linux. On that machine a frozen control configuration,
  `slot_split`, moved by $1.0\times10^{-7}$ of its largest against
  $10^{-7}$, and it holds on Linux on the same code.

## v1.6.0 and Paper 1

Paper 1 — T. Gebbie, *Frame covariance of CMBR lensing in the exact 1+3 covariant radiation
hierarchy*, arXiv:astro-ph/9912072v5, accepted for publication — derives the angular transport
that produces lensing inside the exact 1+3 radiation hierarchy. v1.6.0 computes that transport,
built from first 1+3 principles, and tests the paper's claims as gates registered before the
build (supplement v1.6.2 to v1.6.13) and scored in supplement v1.6.14; the tag carries v1.6.15, which
restates five of D44's quoted numbers at rounding. Every gate passes.

| Paper 1 | v1.6.0: gate or record | read | Lean, Programme I |
|---|---|---|---|
| One direction derivative gives every $O(\ell)$ coupling (Table 1) | (n): the six coefficients derived in symbolic $n$ | exact | C1 |
| Linearisation about FLRW removes them | (o) containment, bit for bit against v1.5.1; (p) zero on FLRW, bilinear | pass | — |
| Two halves of the bending in the Newtonian threading | (r) | $1.9\times10^{-11}$ each, against $10^{-2}$ | C3 |
| The lensing efficiency for each source distance | Step 2's kernel; the source-distance bias recorded (D50) | below $7.3\times10^{-6}$ of $C_\ell$, an upper bound | C4 |
| Which terms carry the factor of $\ell$ | (q), the deflection counted once; the remainder recorded (D53) | $3.8\times10^{-11}$, against $10^{-2}$ | C5 |
| The same sky in two threadings (Eq. (64), App. I) | (s) at one receiver; first order: D44, C13b | $4.0\times10^{-5}$, against $10^{-2}$; the lensed spectrum $5.4\times10^{-15}$, against $10^{-12}$ | C2 |
| The correction to $C_\ell$ is quartic; the $\ell^2$ terms cancel | (t1), (t3), (w) | $3.78\times10^{-2}$, against $5\times10^{-2}$; (t3) $3.82\times10^{-10}$, against $10^{-3}$, a check of the implementation against CAMB's method on the bundle's own inputs | C6 |
| Remapping preserves the one-point variance | (t2) | $6.31\times10^{-4}$, against $10^{-3}$ | C7 |
| Tensor shear uses the same operator | not in v1.6.0, which is scalar only | — | C8 |

**Beyond the paper, where it says it stops:** the nonlinear hierarchy evolved in two threadings
at $O(\varepsilon^2\ell)$ (Step 3); the hierarchy's own route as a control on a reduced range of
$\ell$ (convergence at high $\ell$ stays open, and the production route remaps); the terms without
the factor of $\ell$, and the source-distance bias, recorded.

**Limits.** The tensor sector. Polarisation: the temperature only, with the unpolarised Thomson
return as the reference. Eq. (79)'s residual at small $L/\ell$, which the paper's own script checks
on prescribed spectra, not a v1.6.0 gate. The remainder's share of $C_\ell$, not formed. The
primary's own spread in source distance (the visibility's width), not resolved. The bundle's
matched inputs, without neutrinos or reionisation. One limit is inherited from v1.5.1, not made
by v1.6.0: on the photon exit's sample below $k=30$, added at this regeneration, score (ii) fails on
two modes ($k=3.063$ and 3.398, at 2.2 and $1.6\times10^{-4}$ of the mode's largest transfer,
against $10^{-4}$), in the band where the exit's period runs past the present. It is registered
as a defect for a later release.

**Editions.** v1.6.0 is the last tag computed from Paper 1 v1.1.6 (arXiv v4). Where it rests on
what only v1.2.5 (arXiv v5, the accepted text) proves — App. I's threading equivalence and App.
H's source distance — it cites v1.2.5 by its own numbers. The paper's reference to this bundle
cites this release.

**The Lean certification bundle** (`timgebbie/frame-covariant-cmb-lean`; Programme I, Lean
v1.8.0, doi:10.5281/zenodo.25182502) certifies eight of the paper's claims as kernel-checked
theorems under stated hypotheses, against arXiv v4; Programme II, against v5, is in development.
The three are independent: the paper argues the derivation, the Lean bundle checks its
statements, and this release checks that they hold in solved cosmologies. Nothing in this
release rests on the Lean bundle, and CAMB and CLASS enter only as comparators.

## Reproducing

```bash
python scripts/run_all.py --strict     # regenerate, fail on any drift
pytest -q
```

The long computations, F9 to F11, D44 to D53 and gate (o), checkpoint outside
the tree and resume. Each takes `--chunk` or `--pair` for a run package and
`--replot` to report from its stamped record. D52's *(t3)* runs CAMB where it
is installed.

## The archive

`frame-covariant-cmb-reproducibility-v1.6.0.zip` is built by
`scripts/make_release_archive.py`, which extracts the archive and runs the
portability and manifest gates inside it. Built from the same tree on any
machine, it is the same file, and its SHA-256 is recorded with the tag.
