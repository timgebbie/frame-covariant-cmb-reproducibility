# v1.8.0 — the massless neutrinos

v1.7.0 carried the second order in the shear to every background, with the photons as the only
radiation. v1.8.0 adds the second species: massless neutrinos at $N_{\rm eff}=3.044$, carried by
the photons' own transport with Thomson scattering switched off. Their density moves
matter–radiation equality, and their anisotropic stress enters the shear and the electric part
of the Weyl tensor. They are carried on the released route, the solved potential through the
tight-coupling transition. Every earlier route keeps v1.7.0's photons-only backgrounds, as named
controls. The test was registered in supplement v1.8.2 before any of it was built and scored in
v1.8.4, which the tag carries. Every gate passes as registered. With the neutrinos switched off,
v1.8.0's code returns v1.7.0's bit for bit.

## How it is built

- **The background carries them** (`functions/background/flrw.py`). `with_neutrinos` adds them at
  $N_{\rm eff}=3.044$, keeping $\Omega_m$ and $h$ and closing the curvature with $\Lambda$. Planck's
  equality is at $z=3402.9$, which CAMB and CLASS also give, from the same inputs.
  `PLANCK_MODEL_PHOTONS` and `LCDM_MODEL_PHOTONS` are v1.7.0's backgrounds.
- **The transition's solve carries them** (`functions/spectra/transition.py`):
  - their hierarchy, the photons' rows without collisions, closed at $\ell_{\max}=32$;
  - their monopole, dipole and quadrupole in the constraints;
  - a start exact on both constraints and normalised to $\mathcal R=-\tfrac53$;
  - their exit after the photons', by the same rule on their own share.
- **The released route alone carries them** (N-228). The environment refuses radiation beyond
  the photons unless the neutrinos' share is named, and refuses a named share on any other route.
- **The drift rows from Legendre coefficients** (T-226). These are finite at any truncation, so
  D55's top rung is now tested.
- **The comparators, matched on each route.** CAMB and CLASS have a v1.8.0 set with the same
  neutrinos ($N_{\rm eff}=3.044$ massless, $Y_P=0.245$, no reionisation), and the photons-only set
  is kept for the earlier routes. Every comparison names its set.
- **The regeneration ran as five run packages** on the PI's two machines, 230 core-hours in all.
  Each record was remade on the machine that made its v1.7.0 predecessor, and gated on Linux.

## The registered test, scored

The registration is the supplement's `sec:v180-test`; the scoring is `sec:v180-scored`.

| gate | what | reading |
|---|---|---|
| G-38 (D58) | containment with the neutrinos off | bit for bit on 4481 Planck and 4563 ΛCDM modes against v1.7.0's code on one machine; 18 of 18 records on an earlier route, and Einstein–de Sitter's, are v1.7.0's |
| G-39 (D57) | the start halved twice | $3.6\times10^{-11}$ and $4.6\times10^{-11}$, against $10^{-5}$ |
| G-40 (D57) | the stress outside the horizon | $1.1\times10^{-4}$ of $\tfrac25f_\nu$ at every start, $3.6\times10^{-4}$ at $3a_i$, against $10^{-2}$; $\mathcal R=-\tfrac53$ to $4\times10^{-16}$ |
| G-41 (D57) | the curvature through equality | $1.4\times10^{-6}$, against $10^{-3}$ |
| G-42 (D57) | the energy constraint at every mode | $5.13\times10^{-10}$ on Planck and $5.31\times10^{-10}$ on ΛCDM, against v1.7.0's level on the same grids, $7.12\times10^{-10}$ and $7.65\times10^{-10}$ |
| G-43 (D60) | the neutrinos' closure, $\ell_{\max}=32\to48$ | $1.2\times10^{-8}$ of $C_\ell$ at $\ell\le1000$, against $10^{-4}$ |
| G-44 (D59) | the neutrinos' exit | $6.7\times10^{-5}$ of the transfer, against $10^{-4}$ |
| G-45 | v1.7.0's gates | every one keeps its verdict on ΛCDM and Planck with the neutrinos; Einstein–de Sitter returns v1.7.0's values, D49 within round-off (T-226) |

## Recorded, not gated

- **What the neutrinos do, in two steps on Planck (D60).**
  - From the photons alone to the neutrinos as a fluid, the maxima move up by 20 to 166 in $\ell$,
    and the first rises by 32%.
  - From the fluid to free streaming, all five maxima fall, by 11–21%, and move to lower $\ell$,
    by 5 to 13, as registered.
- **D55's ladder:** the control is shown converged at every rung, to rank 764 on Planck, 779 on
  ΛCDM and 480 on Einstein–de Sitter (v1.7.0: 384, 391 and 240).
- **Against the matched comparators,** Planck's first three maxima stand at $\ell\simeq221$, 536
  and 814, against CAMB's 221, 537 and 816.

## Stated limits

- **Both species leaving together** (N-229). The transfer moves by up to $1.7\times10^{-4}$ of
  its largest value at $k=5.072$ and 5.407 ($\ell\approx15$), above the $10^{-4}$ the photons' exit
  is held to. G-44 as registered passes. The band's edge is set for two species in v1.9.0.
- **The residual above $\ell\simeq720$ is open.** Relative to $\ell=30$ the spectrum lies 4.0–5.8%
  above CAMB's over $750\le\ell\le990$, with the same neutrinos in both. The polarised return's
  effective coefficient, ¼, exact only in the tight-coupling limit, is one candidate.
- **The temperature only.** The Thomson return is unpolarised, at $\bar f_2=\tfrac1{10}$.
- **No reionisation and no massive neutrinos.**
- **The scalar sector only.**
- **No claim to match CAMB or CLASS.** They are comparators, never a source.

## Also in this release

- **D56's generator is retired**, and its record is kept as v1.7.0 wrote it. G-38 is v1.8.0's
  containment.
- **G-42 is read against the level its registration names**, measured on the same grid of modes,
  and not against another gate's tolerance.
- **The release's records print the gate register's numbers** beside their labels, e.g.
  G-31a (t1).
- **The defect prefix N-** continues T-'s numbers: N-227 to N-229.

## v1.8.0 and Paper 1

Paper 1 — T. Gebbie, *Frame covariance of CMBR lensing in the exact 1+3 covariant radiation
hierarchy*, arXiv:astro-ph/9912072v5, accepted for publication — derives the exact 1+3 radiation
hierarchy and the lensing it carries. v1.8.0 puts in a second radiation species, the massless
neutrinos at $N_{\rm eff}=3.044$. They are carried by the paper's own transport, Eq. (16), with the
collision term, Eq. (38), removed: one derivation, two species. The paper's lensing claims are
then re-read with the neutrinos present.

| Paper 1 (v1.2.5) | v1.8.0: gate or record | read |
|---|---|---|
| The exact hierarchy, Eq. (16), with no collision term, for a second species | G-43, the closure at $\ell_{\max}=32$ against 48; G-44, the exit | $1.2\times10^{-8}$ of $C_\ell$ at $\ell\le1000$; $6.7\times10^{-5}$ of the transfer |
| The quadrupole as an anisotropic stress in the shear and the Weyl tensor's electric part | G-40, the stress outside the horizon; G-41, the curvature through equality | $1.1\times10^{-4}$ and $3.6\times10^{-4}$ of $\tfrac25f_\nu$; $1.4\times10^{-6}$ |
| The constraints carried by the hierarchy's lowest ranks | G-42, the energy constraint | $5.13\times10^{-10}$ on Planck and $5.31\times10^{-10}$ on ΛCDM with the neutrinos, against $7.12\times10^{-10}$ and $7.65\times10^{-10}$ with the photons alone |
| The same sky in two threadings (Eqs. (61), (64)) | G-30 (s), with the neutrinos | $4.3\times10^{-15}$ and $4.7\times10^{-15}$ |
| The correction to $C_\ell$ is quartic | G-31a (t1), G-31c (t3) | (t1) $3.12\times10^{-2}$ on Planck and ΛCDM, $4.42\times10^{-2}$ on Einstein–de Sitter; (t3) $2.8\times10^{-10}$ and $2.9\times10^{-10}$ of $C_\ell$ |
| Remapping preserves the one-point variance | G-31b (t2) | at most $3.8\times10^{-4}$ |
| What the free streaming does | D60's second step, recorded | the maxima fall to 0.79–0.81 of the fluid's at maxima two to five, against $0.813$ from the potentials at horizon entry, and move to lower $\ell$ by 5 to 13 |

**Editions.** v1.8.0 is computed from Paper 1 v1.2.5 (arXiv v5), and its citations use v1.2.5's
equation numbers. Nothing in this release rests on the Lean certification bundle.

**Comparators.** CAMB and CLASS are checks only, run with the same neutrinos: CAMB with
$N_{\rm eff}=3.044$ massless, CLASS with $N_{\rm ur}=3.044$ and no massive species, both with
$Y_P=0.245$ and no reionisation. The reference spectra are kept by version, and each comparison
names its set. On Planck the first three maxima stand at $\ell\simeq221$, 536 and 814, against
CAMB's 221, 537 and 816 and CLASS's 221, 537 and 815; relative to $\ell=30$ the heights lie 0.5%,
2.4% and 5.6% above CAMB's at the maxima and 4.0 to 5.8% above it over $750\le\ell\le990$. Matching
the neutrinos did not close that difference, so above $\ell\simeq720$ its cause stays open; the
polarised return's effective coefficient, ¼, exact only in the tight-coupling limit, is one
candidate.

**The Planck model.** `PLANCK_MODEL` now carries the neutrinos. The photons-only model is kept as
`PLANCK_MODEL_PHOTONS`, a named control, and every earlier tag's Planck numbers, and any document
quoting them, refer to it.

**Limit.** With both species leaving the equations together, the transfer moves by up to
$1.7\times10^{-4}$ of its largest value at two modes, $k=5.072$ and $5.407$ ($\ell\approx15$), above
the $10^{-4}$ the photon exit is held to (N-229). G-44 as registered, the neutrinos' exit alone,
passes at $6.7\times10^{-5}$. Both modes lie orders of magnitude below the noise, and the edge of
the band kept to the present is set for two species in v1.9.0.

## Reproducing

```bash
python scripts/run_all.py --strict     # regenerate, fail on any drift
pytest -q
```

The long computations checkpoint outside the tree and resume. Each takes `--chunk`, `--pair` or
`--part` for a run package and `--replot` to report from its stamped record. D49 to D52 take
`--model` for their background. D52's *(t3)* runs CAMB where it is installed. D58 needs v1.7.0's
`functions/` beside it, as `--reference`.

## The archive

`frame-covariant-cmb-reproducibility-v1.8.0.zip` is built by `scripts/make_release_archive.py`,
which extracts the archive and runs the portability and manifest gates inside it. Built from the
same tree on any machine, it is the same file, and its SHA-256 is recorded with the tag.
