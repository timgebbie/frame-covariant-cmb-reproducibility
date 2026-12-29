# v1.7.0 — the second order in the shear on every background

v1.6.0 kept Paper 1's $\mathcal O(\varepsilon^2\ell)$ couplings on PLANCK and found standard
lensing and nothing beyond it. v1.7.0 takes the same construction through the full chain on
Einstein–de Sitter and ΛCDM, and records where the second-order description stops: the closed
form's departure from the all-orders map (F13), the seamless control's reach in rank (D55), the
source's own width in distance (D50) and the observer's own motion (D54). It also repairs the
photons' exit where its window runs past the present (T-222). The test was registered in
supplement v1.7.2 before any of it was built and scored in v1.7.5, which the tag carries. Every
gate passes on all three backgrounds. Against v1.6.0's code recomputed on the machine that ran
the release, v1.7.0 changes no mode outside T-222's band.

## How it is built

- **v1.6.0's three steps on every background.** D49 (the seamless control), D51 (the frame at
  second order) and D52 (the production route) run on ΛCDM and Einstein–de Sitter as on PLANCK,
  each with the threading's attribution recorded: the Newtonian drift's two halves, and the CDM
  drift's sections, shear and tilt.
- **The photons' exit decided over whole periods only** (T-222). Below $k\simeq4.75$ the exit's
  window runs past $\eta_0$ and the photons are kept to the present. The two modes on which
  v1.6.0's score (ii) failed are now kept and exact.
- **Einstein–de Sitter's grid of modes to $k=2400$** (T-225), where its reach in $k\chi_\ast$ and its
  damping at the top are PLANCK's at 1500: its last scattering is nearer and its damping scale
  higher.
- **The regeneration ran as three run packages** on the PI's two machines and was gated on Linux.

## The registered test, scored

The registration is the supplement's `sec:v170-construction`; the scoring is `sec:v170-scored`.

| gate | instrument | result |
|---|---|---|
| *(x)* containment: v1.6.0's code on the same machine | **D56** | 4466 modes bit for bit, both threadings and the lensing potential; the 15 modes T-222 keeps equal their fully coupled reference bit for bit |
| *(o)* the new terms off reproduce the predecessor | `check_containment.py` | bit for bit on all three backgrounds, both threadings |
| *(y)* v1.6.0's gates on ΛCDM and Einstein–de Sitter | **D49**, **D51**, **D52** | every gate passes on both, as on PLANCK |
| *(z1)* Einstein–de Sitter's two halves give one $C^\psi_L$ | **D52** | exact, against $10^{-12}$ |
| *(z2)* Einstein–de Sitter's lensing transfer is its geometric integral | **D52** | $4.49\times10^{-5}$, against $10^{-4}$ |

D52 on the three backgrounds:

| gate | PLANCK | ΛCDM | Einstein–de Sitter | against |
|---|---|---|---|---|
| *(t1)* quartic, in $D_\ell$ | $3.78\times10^{-2}$ | $3.77\times10^{-2}$ | $4.42\times10^{-2}$ | $5\times10^{-2}$ |
| *(t2)* the variance is conserved | $6.31\times10^{-4}$ | $6.24\times10^{-4}$ | $3.83\times10^{-5}$ | $10^{-3}$ |
| *(t3)* CAMB's correlation-function method on the bundle's own inputs | $3.8\times10^{-10}$ | $3.9\times10^{-10}$ | $1.7\times10^{-9}$ | $10^{-3}$ |
| *(u)* polarisation held fixed | $1.3\times10^{-16}$ | $1.7\times10^{-16}$ | $7.2\times10^{-16}$ | $10^{-10}$ |
| *(v)* the input range's top raised by half | $8.2\times10^{-5}$ | $9.0\times10^{-5}$ | $3.38\times10^{-4}$ | $5\times10^{-4}$ |
| *(w1)*, *(w2)* the interface and the quadratic scaling | $0$, $3.0\times10^{-16}$ | $0$, $2.8\times10^{-16}$ | $0$, $3.0\times10^{-16}$ | $10^{-10}$ |
| *(s)* production, the lensed spectrum in two threadings | $5.4\times10^{-15}$ | $5.5\times10^{-15}$ | $8.7\times10^{-15}$ | $10^{-12}$ |
| *(w3)* the higher orders, recorded | $1.14\times10^{-2}$ | $1.16\times10^{-2}$ | $2.24\times10^{-2}$ | recorded |

Einstein–de Sitter's lensing potential is the strongest of the three ($\sigma=3.39'$ against
$2.80'$), so its (t1) and (w3), which measure the orders beyond the second, are the largest: (t1)
stands at 88% of its allowance and (v) at 68% of its tolerance.

## Recorded, not gated

- **Where the closed form stops** (F13). Paper 1's Eq. (78), truncated at second order, against
  the lensed spectrum to all orders: accumulated over multipoles, the departure reaches
  $\Delta\chi^2=0.1$ at $\ell=858$ on PLANCK, 849 on ΛCDM and 665 on Einstein–de Sitter, so the
  finite map belongs in the production path from there, and the production lenses to all orders.
  $\ell\sigma=1$ falls at 1229, 1224 and 1013.
- **The seamless control's reach** (D55): converged at $k_T=60$ and 120 on all three backgrounds,
  to rank 384 on PLANCK, 391 on ΛCDM and 240 on Einstein–de Sitter. At the top rung its
  comparison holds to about $10^{-12}$ of the drift, but its truncation is not tested (T-226).
- **The source's own width in distance** (D50's primary part): $3.7\times10^{-5}$,
  $3.8\times10^{-5}$ and $1.3\times10^{-4}$ of $C_\ell$ at eight parts, every $\Delta\chi^2$ far
  below 0.1. On Einstein–de Sitter it converges in its steps and not yet in its value. The
  secondary bias stays below $1.1\times10^{-5}$.
- **Each threading's parts.** In the CDM threading the parts of the drift are not small and they
  cancel: the shear's aberration reaches 5.9 times the drift on ΛCDM. Only the sum, relabelled at
  the receiver, is the same sky in both threadings, and (s) gates the sum.
- **The observer's own frame** (D54): at $\beta=1.2\times10^{-3}$ on the key figure's patch, the
  local angular scale changes by $\beta\cos\theta$ to $9.2\times10^{-7}$ and the Doppler factor at
  the centre is $\gamma(1+\beta\cos\theta)$ to $1.6\times10^{-6}$; at $\beta=0$ the relabelling is
  the identity to $3.8\times10^{-10}$.

## Stated limits

- **D55's top rung** is not tested for truncation: D49's doubled truncation needs 1080–1684 rows,
  and the PSTF normalisation's reciprocal overflows double precision beyond 1030 (T-226). The
  repair, in Legendre coefficients, comes with v1.8.0.
- **The temperature only.** The Thomson return is unpolarised, at $\bar f_2=\tfrac1{10}$.
- **No neutrinos and no reionisation** in the matched inputs: $N_{\rm eff}=0$.
- **The scalar sector only.**
- **No claim to match CAMB or CLASS.** They are comparators, never a source.

## Also in this release

- **F13**, the finite map against its closed form on the three backgrounds, drawn from D52's
  records; F13 and F12 fail on any label that touches a line.
- **The supplement** in the order the physics is derived (v1.7.3), with headings that name their
  objects (v1.7.4), and the physics map as its Figure 1 (v1.7.5). Its contents are at their own
  pages: the build runs LaTeX until they stop moving.
- **The model record** states the visibility's full width at half maximum with helium on each
  background, and names $R(\eta_\ast)$'s current value.
- **Every script writes its text with LF** (T-223), so a record written on Windows is the file
  written on Linux.
- **The frozen control's tolerance** is $10^{-6}$ (T-224), above the two machines' difference.

## v1.7.0 and Paper 1

Paper 1 — T. Gebbie, *Frame covariance of CMBR lensing in the exact 1+3 covariant radiation
hierarchy*, arXiv:astro-ph/9912072v5 — derives the angular transport that produces lensing inside
the exact 1+3 radiation hierarchy. v1.6.0 tested its claims on PLANCK; v1.7.0 tests the same
claims on three backgrounds and records where the paper's closed form stops.

| Paper 1 (v1.2.5) | v1.7.0: gate or record | read |
|---|---|---|
| Linearisation about FLRW removes the $O(\ell)$ couplings | (x), (o) | bit for bit |
| Two halves of the bending in the Newtonian threading | (r) on every background; (z1) | 0.500 of the drift each; exact on Einstein–de Sitter |
| Which terms carry the factor of $\ell$ | (q) on every background | passes, as on PLANCK |
| The same sky in two threadings (Eqs. (61), (64)) | (s) on every background | the lensed spectrum to $8.7\times10^{-15}$ at most |
| The correction to $C_\ell$ is quartic | (t1), (t3) on every background | (t1) at most $4.42\times10^{-2}$; (t3) at most $1.7\times10^{-9}$ |
| Remapping preserves the one-point variance | (t2) on every background | at most $6.31\times10^{-4}$ |
| The lensing efficiency for each source distance | D50's primary and secondary parts, recorded | at most $1.3\times10^{-4}$ of $C_\ell$ |
| The second-order closed form, Eq. (78) | F13, recorded | $\Delta\chi^2=0.1$ at $\ell=858$, 849 and 665 |
| The exact aberration at the receiver (Sec. VI B) | D54, recorded | $\beta\cos\theta$ to $9.2\times10^{-7}$ |

**Editions.** v1.7.0 is the first tag computed from Paper 1 v1.2.5 (arXiv v5); its citations use
v1.2.5's equation numbers. Nothing in this release rests on the Lean certification bundle, and
CAMB and CLASS enter only as comparators.

## Reproducing

```bash
python scripts/run_all.py --strict     # regenerate, fail on any drift
pytest -q
```

The long computations checkpoint outside the tree and resume. Each takes `--chunk`, `--pair` or
`--part` for a run package and `--replot` to report from its stamped record, and D49 to D52 take
`--model` for their background. D52's *(t3)* runs CAMB where it is installed.

## The archive

`frame-covariant-cmb-reproducibility-v1.7.0.zip` is built by `scripts/make_release_archive.py`,
which extracts the archive and runs the portability and manifest gates inside it. Built from the
same tree on any machine, it is the same file, and its SHA-256 is recorded with the tag.
