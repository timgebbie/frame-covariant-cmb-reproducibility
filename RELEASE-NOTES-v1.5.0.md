# v1.5.0 — the tight-coupling transition

This release carries the photons through the end of tight coupling on their
own hierarchy (approximation **A-5**). v1.4.0 held them in two moments after
$6\eta_\ast$ and applied the diffusion as a factor. Here they are carried by
the hierarchy in *Annals II*'s (F.1) $\tau_\ell$, with Thomson scattering's
term at $\bar f_2=\tfrac1{10}$ and the baryons' drag. The line of sight reads
the hierarchy directly. The Doppler slot reads the baryons' own velocity, the
in-scattered quadrupole stands as a fourth slot, and the diffusion is the
hierarchy's own, with no factor applied. Helium enters the recombination on
every background, and `LCDM_MODEL` carries its photons. Each step was
registered in the supplement before it was built, and each passes as
registered. With these in place the release establishes the bundle's
temperature-only baseline, against which v1.6.0's second order in the shear
will be scored.

## Three registered steps

The construction is the supplement's `sec:a5-construction`. Each step is
scored against the one before it.

1. **Helium** (gate *(h)*). $Y_p=0.245$ enters through
   $n_{\rm H}=(1-Y_p)\thinspace n_b$, in Saha, in the Peebles equation and in
   the Thomson scale. This matches CAMB and CLASS, whose spectra F9 draws.
   On Planck the visibility maximum moves from $z=1079.4$ to $1088.1$ and
   $\ell_A$ from 266.72 to 268.06. $k_D(\eta_\ast)$ lands within $7\times10^{-5}$
   of its registered value.
2. **ΛCDM's radiation.** `LCDM_MODEL` carries $\Omega_r=\Omega_\gamma h^2/h^2$
   at the $h=0.7$ its figures use. Its potential is solved as Planck's is,
   and its spectrum now carries the full series of maxima.
3. **The transition** (gates *(i)* to *(m)*). Tight coupling is carried to
   first order in $1/\kappa'$, with slip and quadrupole held in the
   constraints. At the switch ($z=1360.6$ on the bundle's own $\kappa'$) the
   hierarchy takes over. The photons stay in the constraints until the
   visibility still to come falls below $10^{-4}$, at $7.9\eta_\ast$. The
   implementation is `functions/spectra/transition.py`. The line of sight
   selects it by name, `transition="a5"`.

## Measurements

| claim | instrument | result |
|---|---|---|
| *(e)* one spectrum in both frames | **F9**, the suite | rounding, mode by mode; $1.9\times10^{-14}$ at every multipole on any background |
| *(f)* the first maximum where the physics puts it | **F9** | on Planck $\ell=206.0=0.768\thinspace\ell_A$ against the registered $206\pm6$; maxima at 210, 480 and 720 and the first interior minimum at 360, where CAMB's fall |
| *(g1)* the null control | **D46** | the solve is $D/a$ on Einstein–de Sitter to $2.6\times10^{-11}$ |
| *(h)* helium | **D46**, the suite | the visibility maximum at $z=1088.08$; $k_D$ within $7\times10^{-5}$ of the registered value |
| *(i)* the hierarchy damps at T-21's rate | the suite | to 1.7%, 0.75% and 0.55% of the exponent at $k=300$, 600 and 1000, each $\bar f_2$ against its own coefficient |
| *(j)* the stress before decoupling | the suite | the first-order form, to 1% |
| *(k)* the predecessor is returned exactly | the suite | step 2's transfer in both frames at $k=30$, 150, 400, 910 and 1400 |
| *(l)* convergence | **D47** | $D_\ell$ moves by $1.7\times10^{-8}$ (doubled $\ell_{\max}$), $1.4\times10^{-5}$ (switch halved) and $3.2\times10^{-5}$ (read end $10^{-5}$) of its maximum |
| *(m)* the energy constraint, never integrated | the suite | closes to $1.2\times10^{-10}$ of its terms at $\eta_\ast$, $k=0.5$ to 1500 |
| the frame conditions with Paper 1's signs | **D44** | $\le3.6\times10^{-13}$ on all three backgrounds; one $C_\ell$ in both frames to $2.3\times10^{-14}$ |
| the slots sum back to the integral they rearrange | **D45** | the residual falls by a factor of four when the $\eta$ step halves: quadrature |

At $k=150$ gate *(i)* meets the first-order rate to 2.1% and T-21's to 6.7%.
It is held as an expected failure, as the restated registration says it
would be.

## The spectrum

On Planck, F9's first maximum is at 206.0, against 206.1 for CAMB and 206.2
for CLASS. Below $\ell\simeq30$ the curve lies within 0.07% of CAMB's shape.
Relative to $\ell=30$, the heights stand $+0.29$, $+1.92$, $+4.75$ and
$+3.34$% from CAMB's at $\ell=210$, 480, 720 and 840, with an rms of 3.67%
over $30\le\ell\le990$. v1.4.0 stood at $+6.4$, $-1.4$, $+4.5$ and $-15.0$%.
The heights are recorded, not gated.

D47 takes the change apart in four. Removing the diffusion factor raises the
heights by 6, 43, 73 and 132%. Carrying the hierarchy through the transition
takes back 0.2, 19, 30 and 39% of what remains. Reading the baryons' own
velocity in the Doppler slot takes back a further 10, 9, 13 and 12%. The
quadrupole slot moves them by under 3%.

With the polarised $\bar f_2=\tfrac14$ in place of the released
$\tfrac1{10}$ (recorded, not released), the heights stand $+0.01$, $+0.37$,
$+0.51$ and $+3.09$% from CAMB's. At the first three maxima, most of what
still separates A-5 from CAMB is the polarisation this release does not
carry. ΛCDM's first maximum is at 204.0 and Einstein–de Sitter's at 153.4.

## Stated limits

- **Photons are the only radiation, and they are unpolarised.**
  $N_{\rm eff}=0$, as in the CAMB and CLASS runs drawn beside the spectrum.
  The polarised collision term is a measured sensitivity, not released.
- **No claim to match CAMB or CLASS.** They are context, and the distance is
  measured, not minimised.
- **Einstein–de Sitter no longer counts a trough.** On this control background
  D44 finds the odd maxima at $\ell=150$ and 495. The minimum between them is
  still in the curve, but it stands under a tenth of the first maximum below
  the second, so the shared prominence rule counts none. Frame conditions
  *(a)* to *(c)* hold there, so by registration *(d)*'s own reading this is
  not a frame defect.
- **The photons' exit from the constraints is discontinuous in $k$** (T-217).
  Gate *(k)* is scored where the exit is fixed. A criterion that does not
  depend on where in an oscillation $\eta$ falls is ruled for after v1.5.0.
- **The Doppler source drifts from quadrature.** Reading the baryons' own
  velocity, it drifts from quadrature with the Sachs–Wolfe source by up to
  8.3% of $\pi/2$ at $k\sim500$ (D42). The held pair kept it within 1.3%.

## Also in this release

- **$f_2$ has one input** (T-206). `F2_DEFAULT` is the unpolarised
  $\tfrac9{10}$ for A-5's collision term and its fourth slot. Criterion 5b and
  the frozen weighting configurations keep the $\tfrac34$ they were built with.
- **A stamp covers the scripts its generator imports** (T-211). The models'
  scales live in `scripts/_model_scales.py` (T-216), so a change to how the
  model table reads no longer moves a diagnostic's stamp.
- **Check G reads code.** `tests/frame/conformity.py` now reads every module
  under `functions/` and `scripts/` for notation borrowed from a first-order
  formalism.
- **D42, D18 and the model table compute what they state.** D42 is T-214 and
  the model table T-216. Criterion 5b's external comparison is regenerated
  with helium: $z_\ast=1088.1$ against CAMB's 1088.5, where it was 1079.4.
- **The release status** places v1.5.0's four artefacts at S, each with its
  module, tests and harness entry verified.
- The supplement's edition for this release is **v1.5.4**, and it carries its
  own revision history.

## Reproducing

```bash
python scripts/run_all.py --strict     # regenerate, fail on any drift
pytest -q
```

F9 to F11, D44 to D47 checkpoint per mode outside the tree and print their
own instructions. A Planck mode under A-5 takes 0.1 s at $k\le10$ and 2.3 s
at $k=1500$.

## The archive

`frame-covariant-cmb-reproducibility-v1.5.0.zip` is built by
`scripts/make_release_archive.py`. The script extracts the archive and runs
the portability and manifest gates inside it. The archive's SHA-256 is
recorded with the tag.
