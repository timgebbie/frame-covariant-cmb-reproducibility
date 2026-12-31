# 1+3 covariant CMB anisotropies reproducibility bundle

Version: **v1.8.0-dev** — the neutrinos, built and scored: massless at
$N_{\rm eff}=3.044$, a second, collisionless species carried by the photons'
own transport with Thomson scattering switched off. Its anisotropic stress
enters the shear and the electric part of the Weyl tensor, and its density
moves matter–radiation equality. Every gate registered for it, G-38 to G-45,
passes, and on Planck the first three maxima stand where CAMB's do with the
same neutrinos.
**Last release: v1.7.0** — 29 December 2026: the second order in the shear on
every background. v1.6.0's construction, the deflection taken as a remapping
and the bounded remainder carried in the hierarchy, through the full chain on
Einstein–de Sitter, ΛCDM and Planck, with each source lensed on its own path,
each threading's attribution of the deflection and the observer's own frame
recorded. Every gate passes on all three backgrounds, and the finite map
departs from the associated paper's closed form enough to matter above $\ell\simeq850$ on
Planck and ΛCDM, where the production already lenses to all orders.

Supplement: **v1.8.4** — `supplementary-materials/main.tex`, rendered as
`SUPPLEMENTARY-MATERIAL-v1.8.4.pdf`. The supplement has its own version line.
An edition records the state of the documentation and does not assert that
the computational release above has advanced.

Supplementary code and materials for: Tim Gebbie, *"Frame covariance of CMBR
lensing in the exact $1+3$ covariant radiation hierarchy"* (Paper 1),
University of Cape Town, 2026, arXiv:astro-ph/9912072v4
([doi:10.48550/arXiv.astro-ph/9912072](https://doi.org/10.48550/arXiv.astro-ph/9912072)), submitted 2026-10-16, CC BY 4.0.

> Cite the identifier with its version: `v1` and `v2` (December 1999) are the
> legacy work, `v3` (3 October 2026) the correction that withdrew the 1999
> claim of a new effect, `v4` (21 October 2026) Paper 1, and `v5` Paper 1
> extended. An unversioned reference resolves to the newest.

The supplementary-materials document is included here:

> [SUPPLEMENTARY-MATERIAL-v1.8.4.pdf](SUPPLEMENTARY-MATERIAL-v1.8.4.pdf)

Its source is `supplementary-materials/main.tex`, which inputs the document's
pieces in reading order from `supplementary-materials/`. It carries the scope,
the theory-to-computation map, the acceptance spine, the conventions and
translations tables and the derivation behind each step of the chain below;
its appendices carry the derivations off that chain and the interpretive
limits. Read it before the code to see what this release does and does not
claim.

The machine-checked certification of the associated paper is a separate public repository:

> [timgebbie/frame-covariant-cmb-lean](https://github.com/timgebbie/frame-covariant-cmb-lean). Nothing here rests on it.


## Key figure: the temperature spectrum and the change lensing makes

![F12 — v1.6.0's key figure: (a) D_ell, 1+3 covariant, unlensed and lensed, against CAMB and CLASS, its inset the frame equivalence of the Newtonian and CDM threadings at first and second order; (b) the unlensed spectrum against CAMB at the two polarisation settings, inside the floor CLASS against CAMB sets; (c) the change lensing makes against CAMB's, the inset their difference; (d) a 10 degree patch simulated from (a) and (e); (e) the lensing potential's two halves in the Newtonian threading, with their ratio](figures/f12-principal-figure-v1.6.0.png)

Figure [F12](#artefacts) is the temperature spectrum computed from first $1+3$ principles,
and the change gravitational lensing makes to it: Planck 2018's parameters,
without neutrinos or reionisation. Panel (a) is $D_\ell$, unlensed and lensed,
beside CAMB's and CLASS's unlensed spectra. Its inset is frame equivalence:
The associated paper's three slots at first order agree between the Newtonian and CDM
threadings to $2.3\times10^{-14}$ ([D44](#d44)), and the lensed spectrum to
$4.7\times10^{-15}$ (gate [(s)](#g-30)). Panel (b) is the unlensed spectrum against
CAMB at $\bar f_2=\tfrac1{10}$ and $\tfrac14$, inside the floor CLASS against
CAMB sets; it is v1.5.1's spectrum, not v1.6.0's. To $\ell\simeq720$ the excess
is the unpolarised return, Part A's stated limit, and above it the cause is
open. Panel (c) is the change lensing makes: the remapping of the bundle's
spectrum by its own lensing potential, to all orders in the deflection,
beside CAMB's change on its own inputs. On identical inputs the remapping meets
CAMB's full-sky method to $3.8\times10^{-10}$ of $C_\ell$ (gate [(t3)](#g-31c)), a check of
the implementation, so the difference drawn is the inputs'. Panel (d) is one
simulated $10^\circ$ patch, unlensed, its deflection, lensed, and the
difference; it illustrates and claims nothing. Panel (e) is $C^\psi_L$ from
$\Phi_A$ alone, the explicit aberration's half, and from $-\Phi_H$ alone, the
sections' half, in the Newtonian threading. The halves agree to $10^{-4}$, and
the split is the threading's: only their sum is invariant, which gate [(s)](#g-30)
tests. Every v1.6.0 gate passes, as the supplement scores them. Generated by
`scripts/figure_f12_principal_figure.py` from [D52](#d52)'s record,
`diagnostics/d52-the-lensed-spectrum.csv`.

## The angular spectrum

![F9 — the normalised angular spectrum D_ell/D_30 for CDM (Einstein–de Sitter), ΛCDM and the Planck 2018 set on a logarithmic multipole axis, panel (a) in the CDM frame against CAMB and CLASS as context, panel (b) the same spectra in the Newtonian and CDM frames](figures/f9-acoustic-spectrum-v1.4.0.png)

Figure [F9](#artefacts) is the angular power spectrum for the three backgrounds this bundle
ships, CDM (Einstein–de Sitter), ΛCDM and the stamped Planck 2018 set, as
shape: $D_\ell$ renormalised at $\ell=30$. The line of sight is the
supplement's `eq:assembly-invariant`, built from the coefficients with Paper
1's source signs: the Sachs–Wolfe and Doppler terms where photons scatter, the
integrated Sachs–Wolfe term along the path, each invariant under a change of
frame, and no coefficient that holds the scattering rate differentiated.
Generated by `scripts/figure_f9_acoustic_spectrum.py` from
`functions/spectra/line_of_sight.py`, and drawn from
`outputs/f9-acoustic-spectrum.csv`.

Panel (a) draws the spectra in the CDM frame. Every mode starts at one
conformal time deep in the radiation era, on the adiabatic growing mode (step 1
of the radiation era's construction), and on Planck each mode's potential is
solved with the CDM, the baryons and the photons from that start (steps 2 and
3), so one $\Phi(k,\eta)$ drives the oscillator and fills both slots. Since
v1.5.0 the photons pass through the end of tight coupling on their own
hierarchy (A-5), and no diffusion factor is applied. The first
maximum on Planck is at $\ell=206.0$, which is $0.768\thinspace\ell_A$, against
206.1 for CAMB and 206.2 for CLASS; each maximum is the vertex of a parabola
through three multipoles 30 apart, so it carries $\pm15$. By the shared
prominence rule the Planck maxima stand at $\ell=210$, 480 and 720 and the
first interior minimum at 360, which are CAMB's on the same grid. Relative to
$\ell=30$ the Planck heights are within 4.8% of CAMB's at the three maxima,
the rms difference over $30\le\ell\le990$ is 3.67%, and the largest, 8.9% at
$\ell=990$, is in the damping tail. Below $\ell\simeq30$ the Planck curve lies
within 0.07% of CAMB's shape, where at v1.4.0's step 1 it lay at 0.54 to 0.62 against
CAMB's 0.78: the solved potential carries the radiation era the matter-era one
omitted. The baryons' own term in the constraint (step 3) raised the heights
by up to 30% from step 2's, where the baryons moved with the CDM. The photons'
anisotropic stress after decoupling, which the solve carries, is worth 1.3% of
the largest $D_\ell$ ([D46](#d46)). Einstein–de Sitter and ΛCDM have no radiation era
and keep the released potential, so their curves do not move: the first maxima
stay at $\ell=159.6$ and $139.8$, and the second at 489 and 438, three times
the first, so each is the third peak. An undriven, baryon-loaded oscillator
predicts this: with no radiation-era driving the zero point of the oscillation
is set by the baryon loading, and an even peak stands at about $(1+6R)^{-2}$ of
its odd neighbours. The one start removed the old start rule's bump below
$\ell\simeq30$ (T-192) and its zero initial dipole, which had moved every
background's first maximum by up to 3.5% (T-193).

CAMB and CLASS are drawn as context and not as a target (decision **S4c**). They
share a first peak at $\ell\simeq206$ and agree with each other to 0.3%.
The assembly-order test ([criterion 5b](#g-5b)) is gated on this bundle's own pipeline: (102) against
(177)–(179), agreeing to $2.5\times10^{-6}$ against a gate of $10^{-3}$
($9.5\times10^{-6}$ when it closed at v1.2.0). The
itemised distance to the external codes, as it stood at v1.2.0, is in
`provenance/CRITERION-5B-v1.md`.

Panel (b) draws the same spectra in both frames. Both come from one solve: the
coefficients are carried with a generic $u^a$ and the frame is chosen at the
end, so the Newtonian and CDM curves are two projections of the same
coefficients rather than two calculations. They coincide to
$2.3\times10^{-14}$ at every multipole. A first-order change of frame moves
only the dipole, and the figure shows it moving nothing at $\ell\ge2$. A
gauge-fixed treatment cannot draw this panel, since it fixes the frame at the
start of the derivation rather than choosing it at the end.

## The formation surface, with the radiation era solved

![F11 — the angular autocorrelation as it forms with the radiation era solved, Planck 2018 in the CDM frame: panel (a) D_ell against ell to ell = 910 at fourteen conformal times from the start of recombination to today, panel (b) C_ell(eta)/C_ell(eta_0) over the plane of multipole and conformal time past recombination](figures/f11-formation-surface-v1.4.0.png)

Figure [F11](#artefacts) shows the angular autocorrelation at a sequence of conformal times
and the surface it sweeps: Planck 2018, CDM frame, 79 multipoles from $\ell=2$
to $\ell=910$, fourteen epochs from the start of recombination to today. Both
slots read the potential solved with the CDM, the baryons and the photons from
one start deep in the radiation era (steps 1 to 3 of the radiation era's
construction, as in F9). Panel (a) is $D_\ell$ against $\ell$ epoch by epoch,
normalised once by the maximum of today's curve, so it shows growth and shape
together. Panel (b) is $C_\ell(\eta)/C_\ell(\eta_0)$ over the plane of $\ell$
and $(\eta-\eta_\ast)/(\eta_0-\eta_\ast)$. The line of sight is the
supplement's `eq:assembly-invariant` with the associated paper's source signs, each slot
accumulated to each epoch. Written out, the curve at epoch $\eta$ is the three
frame-invariant slots of step 8 integrated from the start up to $\eta$:

$$C_\ell(\eta)\propto\int\mathrm dk\thinspace k^2P(k)\thinspace T_\ell(k;\eta)^2,\qquad T_\ell(k;\eta)=\int_{\eta_{\rm i}}^{\eta}\left[W(C_0-G')K-\mathcal V\thinspace G\thinspace K-\mathcal V(\hat v_B+C_2)K'\right]\mathrm d\eta'$$

with $K=j_\ell(k(\eta_0-\eta'))$ and $T_\ell(k;\eta)$ the transfer of step 9
accumulated to the epoch $\eta$. The visibility $\mathcal V$ confines
the Sachs–Wolfe and Doppler slots to last scattering. The integrated slot
carries the optical-depth weight $W$, so it keeps adding power after the
visibility closes, wherever the potentials still change. The $\eta_0$ column
reproduces the full integral to $2.2\times10^{-14}$. Generated by
`scripts/figure_f10_formation_surface.py --radiation-era` from
`functions/spectra/line_of_sight.py` and `functions/spectra/radiation_era.py`;
the accumulation is committed as `outputs/f11-formation-surface.csv`.

The acoustic series is in place at decoupling, at 13% of today's height,
and grows into today's first three maxima as the visibility closes.
Counting what is laid down after
$(\eta-\eta_\ast)=0.01\thinspace(\eta_0-\eta_\ast)$, when the visibility has
closed, the integrated Sachs–Wolfe term deposits a positive share at every
multipole but $\ell\simeq520$ to $620$, where it takes back at most 0.1%:
20% of today's $C_2$, falling to 5% at $\ell=16$; 19% at
$\ell=90$, where the potential is still decaying after decoupling, radiation
being a fifth of the matter density at last scattering; 8% at the first
maximum; and under 2% from $\ell\simeq330$.

F10 is the same figure on the released potential, to $\ell=300$. There the
late share is negative from $\ell=2$ to $25$, $-4$ to $-49$% of today's
$C_\ell$ and $-33$% at the quadrupole: the late term cancels part of what
recombination laid down. With the radiation era solved the cancellation is
gone, so it was the incomplete radiation era's (A-3) and not the line of
sight's. Every version of F10 drawn from the antecedent's line-of-sight
solution (102) showed no late power at all, on every background (T-128). (102)
carries its integrated term at the visibility $\mathcal V$ where the exact
integration by parts wants the optical-depth weight $W$ (B-17, discrepancy
(i)), and $\mathcal V$ vanishes after recombination. The assembly that
replaced (102) carries that term at $W$ and restores the late integrated
Sachs–Wolfe effect. Einstein–de Sitter, whose potential is exactly constant,
is the null control: there the late share must be zero.

## The physics

We compute the CMB angular power spectrum from the exact $1+3$ covariant
radiation hierarchy, not from a gauge-fixed perturbation theory with a
covariant gloss. The chain below runs from the hierarchy to $C_\ell$, and each
step names the module that implements it.

### Notation

Every symbol in the chain is defined here once. Equation numbers in the tags
are those of Gebbie et al. (2000) as published; the full conventions sheet is
`provenance/conventions.md`.

The wavenumber $k$ is comoving throughout. Appendix F's recursions and the
integral solution (102) are written in the comoving wavenumber, so
$k_{\rm phys}=k/a$, and `functions/harmonics/free_streaming.py` records that
the two differ by a factor $a$ in precisely these equations.

An overdot is the derivative along the fundamental congruence, $u^a\nabla_a$;
a prime is $\mathrm d/\mathrm d\eta$, with $\eta$ conformal time. The transport
equation of step 1 is written in conformal time throughout.

| symbol | meaning |
|---|---|
| $u^a$, $e^a$ | the fundamental 4-velocity; a unit direction on the sky, so $T(x,e)$ is the temperature seen looking along $e^a$ |
| $\eta$, $\eta_0$, $\eta_\ast$ | conformal time; today; last scattering. $\Delta\eta\equiv\eta_0-\eta$ and $\Delta\eta_\ast\equiv\eta_0-\eta_\ast$ |
| $a$, $\mathcal H$ | scale factor; conformal Hubble rate $a'/a$ |
| $k$, $r_s$ | comoving wavenumber; comoving sound horizon at last scattering |
| $\ell_A$ | the acoustic scale $\pi r_\theta/r_s$, with $r_\theta$ the comoving distance to last scattering |
| $\mathrm D_a$ | spatial derivative, projected orthogonal to $u^a$ |
| $\langle\thinspace \cdots\thinspace \rangle$ | the projected, symmetric, trace-free (PSTF) part of the enclosed indices |
| $A_\ell$ | the multi-index $a_1\ldots a_\ell$ |
| $A_a$ | the acceleration $\dot u_a$, a different object from $A_\ell$ that shares a letter |
| $\tau_{A_\ell}$, $\tau_\ell$ | PSTF temperature multipoles; the mode coefficient of the same |
| $T$, $\delta T$ | the temperature, defined as the monopole of $T(x,e)$; its perturbation |
| $T_\ell(k)$ | the transfer function, which carries a multipole index and is not the temperature |
| $O^{A_\ell}$, $\beta_\ell=\ell!/(2\ell-1)!!$ | the PSTF direction tensor; its normalisation $O^{A_\ell}O_{A_\ell}$. $\beta_0=\beta_1=1$, $\beta_2=\tfrac23$ |
| $\alpha_\ell=(2\ell+1)/\beta_\ell$ | the normalisation in which (F.4) takes the Ma & Bertschinger form. $\alpha_0=1$, $\alpha_1=3$, $\alpha_2=\tfrac{15}2$ |
| $\mathcal B_{A_\ell}$, $\mathcal S_{A_\ell}$ | the gravitational source; the in-scattered Thomson source |
| $\sigma_{ab}$, $\sigma_T$ | the shear; the Thomson cross-section, again one letter for two objects |
| $\kappa'=an_e\sigma_T$ | differential optical depth, with $n_e$ the free-electron density |
| $W=e^{-\kappa}$, $\mathcal V=W\kappa'$ | the optical-depth weight; the visibility function, with $W'=\mathcal V$ |
| $\mathcal D$, $k_D$ | the diffusion (Silk) damping factor $e^{-(k/k_D)^2}$ and its scale. $\mathcal D$ is not $\mathrm D_a$ |
| $\Phi_A$, $\Phi_H$ | the acceleration and curvature potentials of the frame $u^a$. Each shifts by $(v'+\mathcal Hv)/k$ under a change of frame; their difference, which sets the electric Weyl tensor, does not |
| $\rho_b$, $\rho_\gamma$, $R=3\rho_b/4\rho_\gamma$ | baryon and photon energy densities; the baryon loading |
| $\hat v_B$, $q_a$ | the baryon velocity; the energy flux, which the CDM frame sets to zero |
| $v^a$, $v_{A_\ell}$ | the frame tilt $\tilde u^a-u^a$; its PSTF part of rank $\ell$, identically zero for $\ell\ge2$ |
| $c_\pm$ | coefficients of $\tau_{\ell\pm1}$ in the $O(\ell)$ aberration coupling. Subscripts $\mathrm N$ and $\mathrm{CDM}$ label the two frames throughout |
| $f_\ell$ | the multipole profile the $O(\ell)$ stencil differentiates, as $\ell\thinspace \partial_\ell f_\ell$ |
| $C_0,C_1,C_2$; $p_0,p_1,p_2$ | the matching coefficients of (89); their exact rational prefactors |
| $C_1^{\rm grav}$, $C_1^{\rm scatt}$ | the gravitational and Thomson halves of $C_1$, with $C_1^{\rm scatt}=-\kappa'\hat v_B$ |
| $K$, $G$ | the kernel $j_\ell(k(\eta_0-\eta))$, a prime on it the derivative in $\eta$; the combination $G\equiv C_1^{\rm grav}-C_2'$ |
| $j_\ell$, $P(k)$, $C_\ell$ | spherical Bessel function; primordial power; the angular power spectrum |

### The chain

#### 1. The hierarchy

The photon distribution is expanded in PSTF temperature
multipoles $\tau_{A_\ell}=\tau_{a_1\ldots a_\ell}$ about a chosen 4-velocity
$u^a$. The exact transport equation is Eq. (67) of Gebbie et al. (2000), written in
conformal time:

$$\tau_{A_\ell}'+a\left[\tfrac{\ell+1}{2\ell+3}\mathrm D^a\tau_{A_\ell a}+\mathrm D_{\langle a_\ell}\tau_{A_{\ell-1}\rangle}\right]+a\mathcal B_{A_\ell}+\kappa'\tau_{A_\ell}=\kappa'\mathcal S_{A_\ell}\quad(67)$$

The gravitational source stands on the left, as it does in (67). Both
streaming couplings carry a plus sign, since both come from the one operator
$e^a\mathrm D_a$, and only that form reduces to Appendix F's (F.1). `functions/spectra/` carries the equation, and `tests/`
holds the Appendix F chain against four external hierarchies.

#### 2. The source

The gravitational source closes at rank two. It vanishes identically for
$\ell\ge3$, and its three ranks are

$$\mathcal B_0=-\tfrac13\mathrm D^a\tau_a,\qquad \mathcal B_a=\mathrm D_a\ln T+A_a,\qquad \mathcal B_{ab}=\sigma_{ab}\quad(68)$$

a monopole from the dipole divergence, a gradient-plus-acceleration at rank
one, and the shear at rank two. Because the chain terminates, a closed-form
integral solution exists, and the shear entry is why this repository is called
`NonlinearShear`. In the mode coefficients Gebbie et al. (2000) defines after its
Eq. (7), $a\mathcal B_0=-\tfrac k3\tau_1$, $a\mathcal B_1=k(\delta T+\Phi_A)$
and $a\mathcal B_2=a\sigma$. The associated paper's linear redshift source, its Eq. (37), is
the same source written on the right, $\mathcal B^{\rm P1}=-\mathcal B$, and it
stands against the Thomson Doppler term with the opposite sign. The matching's
rank-one row needs that sign: (89) prints $-(a\mathcal B_1+\kappa'v_B)$, the
frame conditions of step 8 select $a\mathcal B_1-\kappa'v_B$, and the two
agree once $a\mathcal B^{\rm P1}_1=-k(\delta T+\Phi_A)$ stands in
$\mathcal B_1$'s place, which is how the code carries it.
`functions/spectra/coefficients.py`.

#### 3. The frame law

Under a change of fundamental congruence
$\tilde u^a=u^a+v^a$, GDE99 (37) gives

$$\tilde\tau_{A_\ell}=\tau_{A_\ell}-v_{A_\ell}, \qquad v_{A_\ell}\equiv0\ \ (\ell\ge2)\quad(GDE99 37)$$

so only the monopole and dipole move. Every multipole with $\ell\ge2$ is a
frame invariant at first order, and not because a boost cannot reach it: those
multipoles are already first-order small, so what a boost generates from them
is second order. Only $\tau_0$ is of order one, which is why the dipole moves
and nothing above it does. The bundle computes the spectrum in the Newtonian
frame, $\tilde\sigma_{ab}\simeq0$, and in the CDM frame, and the two must
agree, so a disagreement is a defect and not physics. F5 and [D6](#d6) measure that
for (102), and [D44](#d44) for the assembly of step 8.
`functions/spectra/frame_transform.py`, `functions/frames.py`.

The same $v^a$ also moves the direction basis, which is aberration, and that
action does not stop at $\ell=2$. Aberration couples neighbouring multipoles
with coefficients that grow like $\ell$, and the difference of the two
neighbour weights differs between the frames:

$$c_+-c_-|_{\mathrm N}=\frac{2(2\ell^2+2\ell-1)}{(2\ell-1)(2\ell+3)}\xrightarrow{\ \ell\to\infty\ }1, \qquad c_+-c_-|_{\mathrm{CDM}}=\frac{3(4\ell^4+8\ell^3-11\ell^2-15\ell+6)}{(2\ell-3)(2\ell-1)(2\ell+3)(2\ell+5)}\xrightarrow{\ \ell\to\infty\ }\tfrac34\quad(\text{Gebbie 2026})$$

Both stencils are unit-normalised, $2\times\tfrac12=1$ and $4\times\tfrac14=1$,
so the two frames thread different coefficients onto the same
$\ell\thinspace \partial_\ell f_\ell$, and frame covariance holds at $O(\ell)$,
where the moment law has nothing left to say. The surviving $O(\ell)$ content
is gravitational lensing together with observer aberration, the result the associated paper
is named for; the coefficients are the brackets the associated paper prints after the
$\beta$ normalisation. This does not say that lensing is a frame effect: one
$v^a$ acts on the moments and on the direction basis, and only the second
action survives at large $\ell$.

#### 4. The acoustic oscillator

Before last scattering photons
and baryons are tightly coupled, and the rank-0 and rank-1 multipoles obey the
acoustic pair (152)/(153),

$$\tau_1'=-\frac{R'}{1+R}\tau_1-\frac{k}{1+R}\delta T-k\Phi_A, \qquad \delta T'=-\Phi_H'+\tfrac k3\tau_1\quad(152, 153)$$

with $R$ the baryon loading. Its $\cos(kr_s)$ is the acoustic series. Eq. (153) of Gebbie
et al. (2000) carries $-\mathcal H\Phi_A$ besides and drops it as its
small-scale approximation to reach (154). The $1+3$ equations do not carry
the term: the lapse term of the expansion gradient cancels the commutator's,
so the step to (154) is exact, and the released solver's pair
(`expansion_coupling=False` in every released route) is the $1+3$ equation
(the supplement's third correction to the antecedent; `tests/frame/c15`). Each mode
starts at one conformal time $\eta_i$, deep in the radiation era and outside
every horizon ($k_{\max}\eta_i=10^{-2}$), on the adiabatic growing mode:
$\delta T=-\tfrac12\Phi_A$ and $\tau_1=-\tfrac12k\eta_i\Phi_A$, or the
matter-era $\delta T=-\tfrac23\Phi_A$, $\tau_1=-\tfrac13k\eta_i\Phi_A$ where
$\Omega_r=0$. It is integrated to six times $\eta_\ast$, after which its
moments are held; step 5 replaces the hold. On a background with radiation the potential that drives it
is solved with the CDM, the baryons and the photons from the same start
(`radiation_era.solve_mode`, steps 2 and 3), with the start placed on both
constraints (T-194), rather than supplied as $D/a$ with (J.5). The baryons
move with the pair until $\eta_\ast$, with the weight in the constraint that
makes (152)'s loading and the constraint one momentum budget, and as dust
after it. The instruments that measure (102) keep the earlier rule,
which started each mode where $kr_s=\varepsilon$ (T-51) with $\tau_1=0$: that
dipole is not the growing mode's (T-193), and on `PLANCK_MODEL` the rule gave
a band of modes, $2.7<k<5.4$, the matter-era condition on a potential that had
already decayed (T-192). The recombination history is
solved from Peebles' equation, and the grid is derived from the visibility's
own width (**S33**). `functions/spectra/acoustic.py`, `decoupling.py`,
`peebles.py`.

#### 5. The tight-coupling transition

Step 4's pair is the hierarchy at zeroth order in the scattering time
$1/\kappa'$, and it stops describing the photons before they last scatter: at
the visibility maximum on `PLANCK_MODEL`, $x=k/\kappa'$ is already 0.26 at
the first acoustic maximum and 1.04 at $\ell=840$. v1.5.0 carries the photons
through the end of tight coupling with Thomson scattering in step 1's
hierarchy. The associated paper's collision term, its Eq. (38), is

$$C[\tau]\simeq\sigma_T n_e\left(\bar f_1e^av^B_a+\bar f_2e^ae^b\tau_{ab}-\tau\right)$$

with $v^B_a$ the baryons' velocity relative to $u^a$. Thomson's phase
function returns the monopole and a tenth of the quadrupole and nothing else,
so $\bar f_1=1$ and $\bar f_2=\tfrac1{10}$, derived in index algebra
(`tests/frame/c16`): the quadrupole scatters out at $\tfrac9{10}\kappa'$, and
the baryons drag the dipole. In mode coefficients, in the phase of (F.1),
whose monopole is $\tau_0=-\delta T$,

$$\tau_1'=k\left[\tau_0-\tfrac4{15}\tau_2\right]-k\Phi_A+\kappa'(v_b-\tau_1),\qquad \tau_2'=k\left[\tau_1-\tfrac9{35}\tau_3\right]-\tfrac9{10}\kappa'\tau_2,\qquad v_b'=-\mathcal Hv_b-k\Phi_A+\frac{\kappa'}R(\tau_1-v_b)$$

To first order in $1/\kappa'$ the baryons slip,
$v_b-\tau_1=-R(k\tau_0+\mathcal H\tau_1)/[(1+R)\kappa']$, and the quadrupole
grows, $\tau_2=\tfrac{10}9(k/\kappa')\tau_1$. In $1+3$ form the quadrupole is
step 1's rank-two row with its time derivative and the divergence one rank up
dropped at this order,

$$\tau_{ab}\simeq-\frac{10}9\thinspace\Gamma_T^{-1}\left[\sigma_{ab}+\mathrm D_{\langle a}v^B_{b\rangle}\right],\qquad \Gamma_T=n_e\sigma_T=\kappa'/a$$

and the bracket is frame-invariant: a boost shifts the shear by
$\mathrm D_{\langle a}v_{b\rangle}$ and the baryon velocity by $-v_b$. The
shear reaches the photons here, through the quadrupole that tight coupling
suppresses, and this is where v1.6.0's couplings act. The slip and the
quadrupole together damp the oscillator at T-21's rate with the coefficient
of Eq. (169) of Gebbie et al. (2000), with Kaiser's $f_2=1-\bar f_2$ derived rather than
quoted, which gives $8/9$ where its (168) prints $4/5$. So the hierarchy
diffuses the photons itself and the factor $e^{-(k/k_D)^2}$ comes off the
line of sight; $k_D$ stays as the envelope the hierarchy is scored against
(`tests/frame/c17`). The released feedback is unpolarised, since the associated paper
computes no polarisation, and the polarised $16/15$ is measured beside it.
The solver carries the rows multiplied by $(-1)^{\ell+1}$, which continues
step 4's $\delta T$ and $\tau_1$ to every rank; that is a stated map, checked
in `tests/frame/c17`, and not a second set of multipoles. The line of sight
reads the hierarchy wherever the visibility is live, so the hold goes; the
Doppler slot reads the baryons' own velocity; and the quadrupole adds a
fourth slot, $\mathcal V\thinspace\tfrac1{10}\tau_2(K/3+K''/k^2)$, which is
frame-invariant. Supplement v1.5.1 registers the construction and its test
before it is built, after helium enters the recombination and `LCDM_MODEL`
gains its radiation. Supplement v1.5.2 writes it in the covariant $\tau_\ell$
throughout, and records why a symbol borrowed from a first-order
gauge-invariant formalism is a failure mode here: its identification with a
$1+3$ variable holds at first order only, and v1.6.0 computes at second.

#### 6. Free streaming

After decoupling $\kappa'\to0$, and by step 2 the
gravitational source vanishes for $\ell\ge3$. What is left of step 1 is a
recursion coupling each multipole to its two neighbours, Gebbie et al. (2000)
Appendix F (F.3), in conformal time:

$$-(\beta_\ell\tau_\ell)' =k\left[\frac{\ell+1}{2\ell+3}\thinspace (\beta_{\ell+1}\tau_{\ell+1}) -\frac{\ell}{2\ell-1}\thinspace (\beta_{\ell-1}\tau_{\ell-1})\right]\quad(F.3)$$

The source supplies $\ell=0,1,2$, and every multipole above them is streamed up
by this recursion. Its closed-form solution is $j_\ell(k(\eta_0-\eta))$, which
is why the kernel in step 7 is a spherical Bessel function rather than a
fitted window: the projection is the hierarchy's own solution and not an
approximation imposed on it. Appendix F writes the recursion three ways: (F.1)
in proper time with the comoving wavenumber, (F.3) above, and (F.4) in the
normalisation that makes it the Ma & Bertschinger form. The bundle integrates
all three as printed and privileges none, which is the acceptance spine of
v1.0.0 and what F1 reports: four external hierarchies, two normalisations, two
phase conventions, residuals below $10^{-13}$. (F.4) as printed keeps
$(2\ell+1)$ on the left although its own preceding text specifies the division
(B-2); the bundle divides. `functions/harmonics/free_streaming.py`,
`weights.py`, `external.py`.

#### 7. The matching and the integral solution

At decoupling the free-streaming
solution of step 6 is matched to the source rank by rank, (89), giving three
coefficients:

$$C_0=p_0\thinspace (a\mathcal B_2),\qquad C_1=p_1\thinspace \tfrac1k\negthinspace \left(a\mathcal B_1+\kappa'\hat v_B\right),\qquad C_2=p_2\thinspace \tfrac1{k^2}(a\mathcal B_2)\quad(89)$$

(89) is the definition and (90) its result, so the bundle solves (89) in exact
rationals and uses (90) as a check. Its $\ell=0$ row carries two printing
defects: it gives the entry $j_0''(0)$ as $+\tfrac13$, where the ascending
series gives $-\tfrac13$ (B-11), and the rank-two normalisation
$\alpha_2=\tfrac{15}2$, where $\alpha_0=1$ belongs (B-16). Corrected, the row
gives $C_0=-\tfrac13a\mathcal B_2$ in place of (90)'s $-\tfrac52a\mathcal B_2$.
The coefficients are covariant and gauge-invariant with respect to a generic
$u^a$, so a frame choice sets them. The Newtonian frame is
$\tilde\sigma_{ab}\simeq0$, so that as built $\tilde C_0\simeq\tilde C_2\simeq0$
and $\tilde C_1$ stands alone; the CDM frame is $q_a=0$ and keeps all three.
With the associated paper's source $C_0$ also carries $-a\mathcal B_0=\tfrac k3\tau_1$,
which does not vanish in the Newtonian frame. Gebbie et al.'s (2000) line-of-sight
solution (102) carries the coefficients to the present:

$$\frac{\beta_\ell\thinspace \tau_\ell(\eta_0)}{2\ell+1}\simeq[C_2'-C_1]_{\eta_\ast}\mathcal D\thinspace j_\ell(k\Delta\eta_\ast)+kC_2(\eta_\ast)\mathcal D\left[\tfrac{\ell}{2\ell+1}j_{\ell-1}-\tfrac{\ell+1}{2\ell+1}j_{\ell+1}\right]_{k\Delta\eta_\ast}+\int_{\eta_\ast}^{\eta_0}\mathrm d\eta\thinspace \mathcal V e^{-(k/k_D)^2}\lbrace C_0-C_1'+C_2''\rbrace \thinspace j_\ell(k\Delta\eta)\quad(102)$$

Its second term is the rank-two boundary, the only place in (102) where the
projection couples $\ell$ to $\ell\pm1$, at the boundary rather than along the
path as in step 6. (102) is kept as built for comparison; v1.3.0 releases the
assembly of step 8 in its place. `functions/spectra/coefficients.py`,
`integral_solution.py`.

#### 8. The frame-invariant assembly

A change of frame moves only the dipole (step 3), so for every $\ell\ge2$ the line-of-sight integrand
$W\lbrace C_0K+C_1K'+C_2K''\rbrace$ may change only by a total derivative.
Split $C_1$ into its gravitational half and its Thomson half
$C_1^{\rm scatt}=-\kappa'\hat v_B$, and use $W'=\kappa'W$. This gives three
conditions, with no collapse of the visibility:

$$\Delta C_0=0,\qquad \Delta C_1^{\rm scatt}=\kappa'\Delta C_2,\qquad \Delta C_1^{\rm grav}=\Delta C_2'$$

Rank zero is invariant on its own, the Thomson half of rank one pairs with
$C_2$, and the gravitational half pairs with $C_2'$.

The coefficients of step 7 as built satisfy the second condition and fail the
other two. The associated paper's own source supplies both repairs: its rank-one
gravitational term stands against the Thomson Doppler term with the opposite
sign, so the rank-one row carries $a\mathcal B^{\rm P1}_1=-k(\delta T+\Phi_A)$
where (89) has $a\mathcal B_1$, and its rank-zero source is carried in $C_0$ as
$-a\mathcal B_0=\tfrac k3\tau_1$. Neither repair works alone. With both, the
integrand rearranges exactly into slots that are each frame-invariant:

$$W\lbrace C_0K+C_1K'+C_2K''\rbrace=W(C_0-G')K-\mathcal V\thinspace G\thinspace K-\mathcal V(\hat v_B+C_2)K'+\frac{\mathrm d}{\mathrm d\eta}\left[W(GK+C_2K')\right]$$

The total derivative projects onto $\ell\le1$ only. No coefficient holding
the rate $\kappa'$ is differentiated, and the rank-two term is integrated by
parts once, onto its rank-one partner's slot, so $C_2$ stays with $\hat v_B$.
(102) integrates by parts twice and differentiates $C_1$ while $C_1$ still
holds $\kappa'$; that separates the invariant pair $\hat v_B+C_2$ and puts
$\mathcal V\kappa''\hat v_B$ into the bulk, which is why (102)'s spectrum
differs between the two frames (T-94, T-101). In a shear-free frame $C_2=0$,
and the slots reduce to the Sachs–Wolfe, Doppler and integrated Sachs–Wolfe
terms.

The Sachs–Wolfe slot reads the stored oscillator moment under $\mathcal V$.
Under $W$ stands (106), the pair's own right-hand side evaluated on that
moment, which on the mode's own grid is the moment's exact derivative. Since
(106) and $C_0$ are built from the same $\tau_1$, the $\tfrac k3\tau_1$ of
$-a\mathcal B_0$ in $C_0$ cancels the one in (106) identically, and in the Newtonian frame the integrated slot carries
$-(\Phi_A'-\Phi_H')$ alone, the integrated Sachs–Wolfe term, whatever the
moments do after the tight-coupling window.

The assembly is built with `RANK_ONE_SOURCE = "paper 1"` in `coefficients.py`
and `three_slots` in `functions/spectra/line_of_sight.py`. Since v1.4.0 that
is the module default, and the antecedent's (102) path names `"as built"`
where its coefficients are built. [D44](#d44) scores the assembly
on three backgrounds, on the solved potential since 18 November: its three
conditions hold to $3.6\times10^{-13}$, the integrated source equals each
mode's own $-(\Phi_A'-\Phi_H')$ to $4\times10^{-16}$, and the slots give one
$C_\ell$ in the Newtonian and CDM frames to $2.3\times10^{-14}$. On Planck the
assembly now carries the series: maxima of $D_\ell$ by the shared prominence
rule at $\ell=210$, 495, 720 and 1005, with the first trough at 375, where on the
released potential it carried a single maximum. Since v1.5.0 ΛCDM, with its
radiation, carries it too, and Einstein–de Sitter, with none, keeps its two
maxima, at 150 and 495, with no trough the rule counts. [D45](#d45) sums the slots back to the
direct integral they rearrange: the difference falls by four when the step
halves, on ΛCDM and Planck in both frames (3.99 to 4.01, and 4.55 to 4.60 in
one Newtonian-frame form above $k=400$), so it is the direct integral's
quadrature and the slot weights stand. Since T-191 the visibility and the
optical depth come from one $\kappa$ on the line-of-sight grid:
$\int\mathcal V=0.99985$ on Planck against $W(\eta_0)-W(\eta_{\rm start})=1$,
a quadrature residual that falls by four with the step, and the slots move by
at most $1.1\times10^{-3}$ when $\mathcal V$ is replaced by $W'$.

v1.3.0 releases this assembly, with the first maximum on `PLANCK_MODEL` at
$\ell=188.5$, $0.7067\thinspace\ell_A$. At v1.3.0 the potential both slots read
carried an incomplete radiation era (A-3): on `PLANCK_MODEL` the Sachs–Wolfe
source at last scattering was $0.187$ against $\Phi_A/3=0.310$, where ΛCDM,
with no radiation era, gives $\Phi_A/3$, and the start rule of step 4 added a
bump at $\ell\simeq7$ to $12$ (T-192). v1.4.0's one radiation-era start removes
the bump, and its solved potential gives the Sachs–Wolfe source the registered
$0.379\thinspace\Phi_A(\eta_\ast)$ at large scales and brings the curve below
$\ell\simeq30$ to within 1.8% of CAMB's shape (steps 2 and 3). With the
baryons' own term in the constraint (step 3) the series is in place on
`PLANCK_MODEL`: the first maximum at 205.5, inside the registered $206\pm6$,
and maxima at $\ell=210$, 480 and 720 with the first interior minimum at 360,
where CAMB's fall on the same grid. The heights are recorded and not gated.
In v1.5.0, with the photons carried through the tight-coupling transition
(step 5), the first maximum is at 206.0, the curve below $\ell\simeq30$ lies
within 0.07% of CAMB's shape, and the heights stand within 4.8% of CAMB's at
the maxima.

#### 9. The spectrum by two routes

The observable is assembled from three
factors: the primordial power $P(k)$, the transfer $T_\ell(k)$ the line of
sight returns, and the projection $j_\ell$ already inside it. §7.2 of Gebbie et al. (2000)
writes the assembly twice:

$$C_\ell=\frac2\pi\frac{\beta_\ell^2}{(2\ell+1)^2}\int\frac{\mathrm dk}{k}\thinspace k^3\thinspace  |\tau_\ell(k,\eta_0)|^2\quad(186)$$

$$\langle\tau_{A_\ell}\tau^{A_\ell}\rangle =\frac{\beta_\ell}{2\pi^2}\int k^2\mathrm dk\thinspace |\tau_\ell|^2, \qquad C_\ell=\frac{\Delta_\ell}{2\ell+1}\langle\tau_{A_\ell}\tau^{A_\ell}\rangle, \quad \Delta_\ell=\frac{4\pi\beta_\ell}{2\ell+1}\quad(187, 188)$$

(186) is the mode route and (187)–(188) the covariant route. They were proved
identical before either was implemented, and the bundle computes both. The two
sides differ by the harmonic weight algebra alone, and since T-17 the combined
coefficients are carried as exact rationals, so they agree to the last bit and
the difference is reported rather than gated. The $\ell$-dependent
normalisation cancels exactly. With
$T_\ell\equiv\beta_\ell\tau_\ell(\eta_0)/(2\ell+1)=\alpha_\ell^{-1}\tau_\ell$,
which is what (176) returns, (186) collapses to

$$C_\ell=\frac2\pi\int \mathrm dk\thinspace k^2\thinspace |T_\ell(k)|^2\quad(186 with 176)$$

because $\alpha_\ell=(2\ell+1)/\beta_\ell$ makes the prefactor exactly one,
asserted in exact rationals rather than floating point. A slip in $\beta_\ell$
or $\alpha_\ell$ therefore cannot hide in the spectrum, since it would have to
survive an identity, and the variable in which the normalisation vanishes is
the one step 6's solution is bare in. The covariant route is the one that
generalises: (186) is a statement about mode coefficients and holds only for
almost-Robertson–Walker geometries, while (187) is a multipole mean square and
holds generally, which is why every released figure plots the multipole
quantity. `functions/spectra/angular.py`, `two_route.py`, `pipeline.py`.

The bundle's other route comparison is a different test: acceptance criterion
5b evaluates the antecedent's integral solution in two assembly orders, (102)
carried with a generic $u^a$ and specialised afterwards against (177)–(179)
already in the Newtonian frame, mode by mode at fixed $k$ with every input
shared, and they agree to $2.5\times10^{-6}$ against a gate of $10^{-3}$.

### Implementation status

Working and checked:

- the hierarchy against four external treatments (F1);
- the antecedent's integral solution assembled in two orders, (102) against
  (177)–(179), agreeing at $2.5\times10^{-6}$ against a tolerance of $10^{-3}$
  ([D8](#d8), the assembly-order test ([criterion 5b](#g-5b)));
- (186) by the mode route and by the covariant route, agreeing to the last bit
  since T-17 (F3);
- the Sachs–Wolfe scalar in the coefficients,
  $(\delta T+\Phi_A)-C_2'=\Phi_A/3$, to 0.68% on Einstein–de Sitter ([D21](#d21));
- the covariant to mode to covariant round trip, identically zero in exact
  arithmetic (D2);
- the recombination history from Peebles' three-level atom, the default
  since v1.1.0 (S22);
- the frame conditions with the associated paper's source, to $3.6\times10^{-13}$, and one
  $C_\ell$ in both frames, to $2.3\times10^{-14}$ ([D44](#d44), F9);
- the slots summed back to the integral they rearrange, with the residual
  in the direct integral's quadrature ([D45](#d45));
- the late integrated Sachs–Wolfe effect (F10);
- one $\kappa$ on every line-of-sight grid, so the visibility is the
  opacity's derivative there and $\int\mathcal V$ meets $W(\eta_0)-W(\eta_{\rm start})$
  to quadrature (T-191, v1.4.0);
- the solved potential on Planck: Kodama and Sasaki's super-horizon fall to
  $3\times10^{-10}$, $D/a$ to $2.6\times10^{-11}$ on the backgrounds without
  radiation, and the energy constraint, which the solve never integrates, to
  $3.5\times10^{-10}$ at every $k$ ([D46](#d46), v1.4.0);
- the radiation era's registered test: on Planck the two frames agree to
  $8\times10^{-15}$ at every multipole, the first maximum lands at 205.5 with
  an interior minimum at 360, and the backgrounds without radiation do not
  move (F9, [D46](#d46), v1.4.0);
- the tight-coupling transition's registered test: helium places the
  visibility maximum at $z=1088.08$; the hierarchy damps at the first-order
  system's rate to 2.1%, and at T-21's to 1.7% where tight coupling holds,
  for each feedback coefficient while resolving the other two; the stress
  constraint before decoupling holds to $3\times10^{-10}$; the new path
  returns the old to $10^{-10}$; the spectrum is converged to
  $3.2\times10^{-5}$ of its maximum; and the energy constraint closes to
  $1.1\times10^{-10}$ ([D46](#d46), [D47](#d47), the suite, v1.5.0);
- the photons' exit from the constraints, decided over a period, so that it
  does not depend on where in an oscillation it falls; every $k$ at which it
  moves to a later crossing is listed and their count gated ([D48](#d48), v1.5.1);
- the second order in the shear's registered test: the hierarchy's drift
  meets its target to $3.8\times10^{-11}$ of the drift with the deflection
  counted once, and each half of the bending to $1.9\times10^{-11}$; the two
  threadings give one sky at one receiver to $4.0\times10^{-5}$ of the drift,
  and one lensed spectrum to $5.4\times10^{-15}$; the change in $C_\ell$ scales
  as the square of the potential within the registered 5%, conserves the
  variance, and meets CAMB's full-sky method on the same inputs to
  $3.8\times10^{-10}$ of $C_\ell$ ([D49](#d49)–[D52](#d52), F12, v1.6.0);
- the same construction on Einstein–de Sitter and ΛCDM: every gate holds on
  all three backgrounds, Einstein–de Sitter's quartic scaling at 88% of its
  allowance since its deflection is the largest ($\sigma=3.39'$); every mode
  outside the photons' kept band returns v1.6.0's transfer bit for bit; and the
  finite map departs from the associated paper's closed form enough to matter, by
  accumulated $\Delta\chi^2=0.1$, above $\ell\simeq850$ on Planck and ΛCDM and
  $\ell\simeq665$ on Einstein–de Sitter, where the production already lenses to
  all orders ([D49](#d49)–D56, F13, v1.7.0);
- the neutrinos' registered test: started on both constraints, the lowest
  mode agrees from three starting times to $4.6\times10^{-11}$, the stress
  outside the horizon holds to $3.6\times10^{-4}$ of $\tfrac25f_\nu$, the
  curvature is conserved through equality to $1.4\times10^{-6}$, the energy
  constraint stays below v1.7.0's level, raising their closure moves $C_\ell$
  by $1.2\times10^{-8}$, their exit moves the transfer by $6.7\times10^{-5}$,
  and with them off every record returns v1.7.0's; every earlier gate keeps its
  verdict ([D57](#d57)–[D60](#d60), F9, v1.8.0).

Not yet right:

- on Planck, against CAMB and CLASS run with the same neutrinos, the heights
  relative to $\ell=30$ lie 0.5%, 2.4% and 5.6% above CAMB's at the first three
  maxima and 4.0 to 5.8% above it over $750\le\ell\le990$, though the maxima
  stand where CAMB's do. Matching the neutrinos did not close the difference,
  so above $\ell\simeq720$ its cause is open. The released feedback on the
  quadrupole is unpolarised, and the polarised return's effective coefficient,
  exact only while scattering dominates, is one candidate;
- the two species' exit together: with the photons and the neutrinos leaving
  at once, the transfer moves by up to $1.7\times10^{-4}$ at $k=5.072$ and
  5.407, near $\ell\approx15$, above the $10^{-4}$ the photons' exit is held
  to; the neutrinos' exit alone passes ([D59](#d59)). It lies orders below the
  noise, and the band's edge for two species is set in v1.9.0 (N-229).

Before v1.3.0 the released line of sight was (102). It integrates by parts
onto coefficients that hold the scattering rate, which carried
$\kappa'\hat v_B$ into its Sachs–Wolfe term and $\mathcal V\kappa''\hat v_B$
into its bulk, where that one term was 94 to 98% of the integrand (T-94,
T-101). Its spectrum differed between the frames at order one, and it had no
late integrated Sachs–Wolfe term. The measured record of that period,
including the repairs attempted and withdrawn, is
`provenance/BUNDLE-DEFECTS-v1.md`, and the supplement derives the assembly
that replaced it.

### The release sequence

Each release puts one term back into the calculation, and each is the
precondition for the next, so the version numbers follow the physics. A patch
puts none back: it corrects the computation, names every number the
correction moves, and changes no gate's verdict.

| | the physical question | the term it puts back, and where | evidence |
|---|---|---|---|
| **v1.0.0** | *Is the reconstruction faithful?* Free streaming alone: the $\ell$-coupling of step 1 with the source switched off | the recursion itself: `functions/harmonics/free_streaming.py`, `angular.py`, `two_route.py`. Four external hierarchies in two normalisations and two phase conventions; (186) by both routes; the Sachs–Wolfe limit | F1, F3, F4 · released |
| **v1.1.0** | *What does the spectrum need that it does not have?* A visibility of finite width, since an instantaneous last scattering has no damping tail | Peebles' effective three-level atom replaces equilibrium Saha and becomes the default (S22): `peebles.py`, `decoupling.py`. The visibility peak moves from $z\simeq1300$ to $1107$ and widens by about 40%, and that width sets the Silk envelope | F6 · released |
| **v1.2.0** | *Is the antecedent's own algebra self-consistent when evaluated?* The full linear source, and (102) carried with a generic $u^a$ and specialised back | the complete rank-0, 1 and 2 assembly: `coefficients.py`, `integral_solution.py`, `frame_transform.py`. Criterion 5b closes at $9.5\times10^{-6}$ against $10^{-3}$ | F9, F5, F7, [D8](#d8) · released |
| **v1.3.0** | *Is the line of sight frame-invariant?* The line-of-sight integral in frame-invariant slots, built from Paper 1's source, with the acoustic oscillator on the derived recombination grid (S33) | `line_of_sight.py`, `RANK_ONE_SOURCE = "paper 1"` in `coefficients.py`, `two_frame.py`, `acoustic.py` | F9, F10, [D44](#d44), [D45](#d45) · released |
| **v1.4.0** | *What drives the oscillator?* Radiation-era driving (A-3) | the potential solved through the radiation era with the CDM, the baryons and the photons, the photons' anisotropic stress closing it after decoupling, in the oscillator and in both slots; one initial condition and start for every mode, deep in the radiation era (T-192, T-193) | [D10](#d10), F11 · released |
| **v1.5.0** | *What happens when tight coupling ends?* The tight-coupling transition (A-5) | helium in the recombination on every background, as CAMB and CLASS carry it, and $\Omega_r$ restored to `LCDM_MODEL`; then the photon pair carried through the transition, with the baryons' slip and a growing quadrupole in place of the moments held after $6\eta_\ast$; Thomson scattering's unpolarised feedback on the quadrupole, with the polarised feedback measured beside it; the diffusion factor removed, with $k_D$ at the baryon loading (T-21) kept as the envelope the hierarchy is scored against | F9 · released |
| **v1.5.1** | *Does the photons' exit depend on where in an oscillation it falls?* A patch: no term is put back | none. The photons' exit from the potential's constraints is made independent of the oscillation's phase (T-217): it does not depend on where an integrator step lands, and every $k$ at which it moves to a later crossing is listed, their count gated; the spectra are regenerated, every number they move is named and re-evidenced, and no gate's verdict may change, or the correction is not a patch | F9 · released |
| **v1.6.0** | *What happens at second order in the shear?* The $\mathcal O(\varepsilon^2\ell)$ couplings that the antecedent's linearisation discards, kept | the kinematic couplings of Paper 1's exact hierarchy: the shear, the acceleration and the vorticity acting on the first-order multipoles, with coefficients that grow with $\ell$. The part that grows is the deflection, both halves of it, taken as a remapping; the bounded remainder is carried in the hierarchy; and the frame relabelling is carried at second order. The effect is measured as a difference against v1.5.1 at a fixed treatment of polarisation, at both $\bar f_2=\tfrac1{10}$ and $\tfrac14$ | F9 · released |
| **v1.7.0** | *Is the second-order sky the same on every background?* v1.6.0's construction on the three models | v1.6.0's second order in the shear, the deflection taken as a remapping and the bounded remainder carried in the hierarchy, through the full chain on Einstein–de Sitter, ΛCDM and Planck; the quartic contribution measured against Paper 1's closed form; the seamless route's convergence in rank; each source lensed on its own path; each threading's attribution of the deflection; the observer's own frame. The photons' exit at low $k$ (T-222) comes first. Paper 1's source is its second frozen edition, v1.2.5 | F12 · released |
| **v1.8.0** | *What do free-streaming neutrinos do?* The neutrinos, massless at $N_{\rm eff}=3.044$, where the baseline carries $N_{\rm eff}=0$ | a second, collisionless species with its own brightness hierarchy, the photons' transport with Thomson scattering switched off; its anisotropic stress enters the shear and the electric part of the Weyl tensor, and its density moves matter–radiation equality. A mass, if calibration needs one, is a later term of its own | F9 · **current** |

v1.6.0 is the release the repository is named for. The antecedent's
linearisation (§5.5) drops every product of two first-order quantities, and
with them the kinematic couplings of the exact hierarchy: the shear, the
acceleration and the vorticity acting on the first-order multipoles, with
coefficients that grow with $\ell$. v1.6.0 keeps them. They are not the term
the antecedent's oscillator drops at $\mathcal O(t_c\varepsilon)$,
$\tfrac25\mathrm D^c\tau_{ac}$ through the tight-coupling quadrupole: that
term is first order, and v1.5.0's tight-coupling transition carries it, with
the quadrupole's frame-invariant bracket
$\sigma_{ab}+\mathrm D_{\langle a}v^B_{b\rangle}$. The second-order terms
are scored against the A-5 baseline as the patch v1.5.1 leaves it, so that
v1.6.0 with its new terms switched off reproduces a tagged release. The
shear itself is computed: `cdm_frame_shear` returns $\sigma$, $\dot\sigma$ and
$\ddot\sigma$, and `tests/` holds Appendix G's $\dot\sigma$ against the Euler
equation at $10^{-9}$. It does not yet enter the dynamics.

## The almost-Friedmann–Lemaître spectrum

![F3 — the angular power spectrum of Eq. (186) of Gebbie et al. (2000), computed by the mode route and by the covariant route](figures/f3-angular-spectrum-v1.0.0.png)

Figure [F3](#artefacts) is Eq. (186) computed from Eq. (176) by the mode route
and by the covariant route, which agree exactly because they are one calculation written twice.
This is the almost-Friedmann–Lemaître skeleton: no transfer function and no
acoustic modulation, claimed only over $2\le\ell\le20$, a range derived rather
than chosen (`scripts/derive_ell_range.py`). Read beside F9, it shows the
progression from v1.0.0 to v1.3.0.

## The free-streaming recursion against external hierarchies

![F1 — the covariant free-streaming recursion against four external hierarchies](figures/f1-appendix-f-v1.0.0.png)

Figure [F1](#artefacts) is the covariant free-streaming recursion of Gebbie et al. (2000)
Appendix F against Hu & Sugiyama Eq. (6), Wilson Eq. (8), Ma & Bertschinger Eqs. (49)/(50) and Seljak
& Zaldarriaga Eq. (3d), each read from its own paper and integrated as
printed. Residuals are $10^{-13}$ to $10^{-14}$ against a threshold of
$10^{-11}$, at overall scale exactly 1, in two normalisations and two phase
conventions; Wilson is written in the imaginary convention and so tests the
phase as well as the $\ell$-weights. This comparison has held unchanged since
v1.0.0.

One panel per treatment: four comparisons are four panels, not four colours on
one axis. Hu & Sugiyama write the recursion in the $\beta$ normalisation, Ma &
Bertschinger and Seljak & Zaldarriaga in the $\alpha$ normalisation, which is
why Appendix F prints both (F.3) and (F.4). Five sources give four panels:
Wilson & Silk (1981) is the earliest and was read from its own page, but at
$K=0$ it is Wilson (1983) Eq. (8) exactly, so it is credited and not drawn.
Gebbie et al. (2000) names Wilson & Silk while keying Wilson.

## Corrections to the antecedent

This bundle reconstructs Gebbie et al. (2000),
[Annals of Physics 282, 321 (2000)](https://doi.org/10.1006/aphy.2000.6034),
rather than porting it, and is built to find that paper's remaining errors
rather than to agree with it. These findings change what the code computes:

- B-1: Gebbie & Ellis (2000) prints $(-1)^\ell$ where its own definition gives $i^\ell$.
  The covariant multipole is invariant under the choice and the mode
  coefficients are not, so the two statements are distinct.
- B-2: (F.4) is algebraically correct but not in the Ma & Bertschinger form
  the following sentence identifies it with; the $(2\ell+1)^{-1}$ division its
  text specifies is not applied to the display.
- B-3: the Bessel identity (199) needs $[(m/2)!]^2$ in its denominator. It is
  exact where $\Gamma(m/2+1)=1$, so (201) is unaffected, while (204) is low by
  11.4% and the $D_\ell$ of (205) correspondingly high by 12.8%.
- B-5: (201) omits one factor of the comoving distance in the reduction.
  the Sachs–Wolfe limit ([criterion 5a](#g-5a)) is therefore stated against the corrected closed
  form.
- B-8: (181) carries $+R_\ast\Phi_A$ where (180) gives $-R_\ast\Phi_A$. Both
  forms are implemented, and the printed one is kept as a control.
- B-10: (J.5) prints the transfer function with $+1/\nu$ where the fit
  requires $-1/\nu$. Both forms are implemented, for the same reason.
- B-11 and B-16: (89)'s $\ell=0$ row prints $j_0''(0)$ as $+\tfrac13$ and
  carries $\alpha_2$ where $\alpha_0$ belongs (step 7).
- B-17: (102) is not the exact integration by parts of its own integral. It
  carries the integrated term at $\mathcal V\mathcal D$ where the exact
  identity wants $W$, which removes the late integrated Sachs–Wolfe effect.
  The released line of sight no longer uses (102) (step 8).

The complete record, B-1 to B-18, is
`provenance/ANNALS-II-ANTECEDENT-AND-CORRECTIONS-v1.md`, and the antecedent's
deliberate approximations, A-1 to A-5, are
`provenance/SOURCE-APPROXIMATIONS-v1.md`.

## Current situation: v1.8.0-dev

This bundle is an independent Python reconstruction, from first $1+3$
covariant principles, of the almost-Friedmann–Lemaître results of T. Gebbie,
P. K. S. Dunsby and G. F. R. Ellis, *1+3 covariant cosmic microwave background
anisotropies II: the almost-Friedmann–Lemaître model*, Annals of Physics 282,
321–394 (2000), [doi:10.1006/aphy.2000.6034](https://doi.org/10.1006/aphy.2000.6034).
It is written bottom-up: it is not a port of, or a wrapper on, an existing
Boltzmann code, and it inherits no other code's conventions.

Wherever the antecedent prints a result that can be derived, the bundle
derives it. The FLRW background is integrated from the $1+3$ energy
constraint, so Eqs. (185) and (G.3) are checks on this bundle rather than
sources for it, and B-7 and B-11 are disagreements between a derived quantity
and a printed one that a port would have inherited silently. The exceptions
are stated where they occur: recombination rests on an imported atomic-physics
fit, and `functions/spectra/peebles.py` tabulates what is derived there and
what is not.

v1.3.0 released the frame-invariant line of sight (step 8). v1.4.0 wires the
radiation era into the oscillator and into both slots, with one initial
condition and start for every mode; the release sequence above lists what
each earlier release put back. On Planck the two frames agree to
$8\times10^{-15}$, the first maximum lands at 205.5 inside the registered
$206\pm6$, with an interior minimum at 360, and the backgrounds without
radiation do not move. F11, the formation surface with the radiation era
solved, is v1.4.0's lead figure. v1.5.0 adds helium to the recombination on
every background, `LCDM_MODEL`'s radiation and the tight-coupling transition
(A-5), each scored against the one before, and every registered gate holds.
On Planck the first maximum lies at 206.0, against CAMB's 206.1, and the
heights, recorded and not gated, stand within 4.8% of CAMB's at the maxima
and 3.67% rms over $30\le\ell\le990$; with the polarised feedback, recorded
and not released, 1.33% rms. Notation borrowed from first-order
gauge-invariant formalisms is gated, because its identifications fail at the
second order v1.6.0 computes. v1.5.1 decides the photons' exit from the
constraints over a period (T-217), and no gate's verdict changed. v1.6.0,
released on 24 December 2026, carries the associated paper's $\mathcal O(\varepsilon^2\ell)$ couplings in the hierarchy
and takes the deflection as a remapping, and every gate the supplement
registered before the build passes: the change in $C_\ell$ is standard
lensing, the deflection is counted once, and the two threadings give one
lensed sky at one receiver to $5.4\times10^{-15}$. v1.7.0 carries the same
construction to Einstein–de Sitter and ΛCDM, and every gate passes on all three
backgrounds. v1.8.0, open as v1.8.0-dev, puts the neutrinos back.

### Artefacts

Thirteen figures and forty-seven diagnostics, each aimed at one physical
question.
A figure's suffix is the release in which it was first drawn, so F1, F3 and F4
read `v1.0.0`, and F9, first drawn at v1.2.0, was redrawn from the v1.3.0
assembly under the same name. [D32](#d32) to [D35](#d35), instruments of the search for a
repair of (102), run in `scripts/run_all.py` and are recorded in
`provenance/BUNDLE-DEFECTS-v1.md`. [D42](#d42) and [D44](#d44) to [D46](#d46) score the v1.3.0
assembly and v1.4.0's radiation era, and they close the table.
`tests/test_readme_artefacts.py` checks every row against `figures/` and
`scripts/run_all.py`.

| Figure | Evidence for | Version |
|---|---|---|
| **F12**<a id="f12"></a> the temperature spectrum and the change lensing makes, $1+3$ covariant | v1.6.0's key figure: $D_\ell$ unlensed and lensed against CAMB and CLASS; frame equivalence at first order ([D44](#d44), $2.3\times10^{-14}$) and for the lensed spectrum, gate [(s)](#g-30) ($5.4\times10^{-15}$); the change lensing makes against CAMB's, gate [(t3)](#g-31c) $3.8\times10^{-10}$ on identical inputs; the lensing potential's two halves in the Newtonian threading, agreeing to $10^{-4}$ | `v1.6.0` |
| **F13**<a id="f13"></a> the finite map against its closed form, on three backgrounds | v1.7.0's figure: the lensed spectrum to all orders in the deflection, less Paper 1's Eq. (78) at second order, as a fraction of $C_\ell$ on Planck, ΛCDM and Einstein–de Sitter, beside one multipole's cosmic variance and $\ell\sigma=1$ ($\sigma=2.80'$, $2.81'$, $3.39'$). Accumulated, the departure reaches $\Delta\chi^2=0.1$ at $\ell=858$, 849 and 665 | `v1.7.0` |
| **F9**<a id="f9"></a> angular spectrum with the acoustic peaks | the release's deliverable: $D_\ell$ for CDM, ΛCDM and the Planck set, shape-normalised at $\ell=30$, from the frame-invariant assembly, against CAMB and CLASS as context (S4c). Every mode starts deep in the radiation era, and on Planck its potential is solved with the CDM, the baryons and the photons (steps 2 and 3). Since v1.5.0 the photons pass through the tight-coupling transition (A-5) and ΛCDM carries its radiation. First maxima at 153.4, 204.0 and 206.0, against CAMB's 206.1, and on Planck the maxima and the first minimum fall where CAMB's do; the two frames agree to $2.3\times10^{-14}$. Since v1.8.0 Planck and ΛCDM carry the neutrinos, and CAMB and CLASS are drawn with the same: on Planck the first three maxima at 221, 536 and 814 against CAMB's 221, 537 and 816 | `v1.4.0` |
| **F11**<a id="f11"></a> formation surface, the radiation era solved | v1.4.0's lead figure: F10 on the potential solved through the radiation era, to $\ell=910$. The late integrated Sachs–Wolfe term deposits a positive share at every multipole but $\ell\simeq520$ to $620$, where it takes back at most 0.1%: 20% of $C_2$ and 19% at $\ell=90$, and the cancellation F10 shows at $\ell=2$ to $25$ is gone; the $\eta_0$ column reproduces the full integral to $2.2\times10^{-14}$ | `v1.4.0` |
| **F10**<a id="f10"></a> formation surface | $C_\ell(\eta)/C_\ell(\eta_0)$ on Planck, CDM frame, from the three slots. The late integrated Sachs–Wolfe term deposits 1 to 14% of today's $C_\ell$ above $\ell\simeq30$ and cancels 4 to 49% of it from $\ell=2$ to $25$, 33% at the quadrupole; the $\eta_0$ column reproduces the full integral to $2.0\times10^{-14}$. Drawn from (102), it showed no late power (T-128) | `v1.3.0` |
| **F1**<a id="f1"></a> Appendix F match | criterion 1: the free-streaming chain against four external hierarchies in four conventions, two normalisations and two phase conventions, residuals below $10^{-13}$ | `v1.0.0` |
| **F2**<a id="f2"></a> truncation convergence, both frames | *Annals II*'s Appendix E made quantitative, on (102). What a truncation discards falls off in $k$ at $\ell\simeq k\Delta\eta$; what it destroys, the shear and with it ranks 0 and 2, has no $\ell_{\max}$ in it: 0.06% at $\ell=2$ and 34% by $\ell=600$ under the printed weight (T-197). Footnote 29 (p. 365) holds: the cost is identically zero in the Newtonian frame, which has no shear to lose. The covariant sectors supply no excess at low $\ell$: their share is 0.03% at $\ell=4$ and grows with $\ell$ (T-31) | `v1.2.0` |
| **F3**<a id="f3"></a> angular spectrum, both routes | criteria 3 and 4: (186) by the mode route and the covariant route, agreeing exactly since T-17 put the combined coefficients in $\mathbb Q$ | `v1.0.0` |
| **F4**<a id="f4"></a> real-space correlation | the round trip $C_\ell\to C(\theta)\to C_\ell$, residual $1.24\times10^{-13}$ on ΛCDM, at 0.62 of the bound derived at each multipole, $N\varepsilon\kappa_\ell$ | `v1.0.0` |
| **F5**<a id="f5"></a> source decomposition, two frames | (102) as built, decomposed by rank (S28). (102)'s frame disagreement is total: median 89%, worst 99.9% over $2\le\ell\le400$ (T-59); [D44](#d44) measures the assembly that replaced it | `v1.2.0` |
| **F6**<a id="f6"></a> the cost of each approximation | A-1, the stipulated $k_D$ and (153)'s printed $-aH\Phi_A$ as ratios over fifteen decades: one is a different calculation, one is free, and the third, once named the small-scale approximation, is the cost of a term the $1+3$ equations do not carry (B-18) | `v1.1.0` |
| **F7**<a id="f7"></a> frame specialisation | the generic $u^a$ carried through (102) and the frame chosen at the end. The dipole was expected to stand an order of magnitude apart and lands on each curve instead, worst ratio 1.00, because (102) builds every $\ell$ from the same three coefficients (T-31) | `v1.2.0` |
| **F8**<a id="f8"></a> coupling schematic | a structural statement, not a measurement: which couplings exist at which order | `v1.1.0` |

| Diagnostic | Evidence for | Version |
|---|---|---|
| **D0**<a id="d0"></a> $\ell$ range, and B-3 | criterion 5's claimed range, derived rather than chosen: $2\le\ell\le20$ at 5% | `v1.0.0` |
| **D1**<a id="d1"></a> relative-sign control | criterion 4, and criterion 3 in executable form: the $c^2=-1$ branch diverges, which is what makes the correct one evidence | `v1.0.0` |
| **D2**<a id="d2"></a> round-trip residual | criterion 2's kinematic half, identically zero in exact arithmetic | `v1.0.0` |
| **D5**<a id="d5"></a> Sachs–Wolfe limit | criterion 5a at 5%, and the statement that it cannot discriminate B-5: the two forms differ by a factor with no $\ell$ dependence | `v1.0.0` |
| **D6**<a id="d6"></a> (102) in two frames | the frame-invariance measurement F5 rests on, with the residual split by sector | `v1.2.0` |
| **D7**<a id="d7"></a> CDM frame against energy frame | T-29: *Annals II* §2.4 lists them as distinct choices and the bundle had conflated them; the tilt is up to 46% of the frame velocity | `v1.2.0` |
| **D8**<a id="d8"></a> criterion 5b's gate | (102) against (177)–(179) on this bundle's own pipeline (S4c): $2.453\times10^{-6}$ at worst against $10^{-3}$ on the release tree ($9.544\times10^{-6}$ at v1.2.0), over three backgrounds, nine modes and six multipoles | `v1.2.0` |
| **D9**<a id="d9"></a> the acoustic scale | the antecedent's own $\ell_j=\|r_\theta/r_s\|\thinspace j\pi$, both sides computable here and never compared there: it disagrees by 2.0 to 2.8 times (T-51) | `v1.3.0` |
| **D4**<a id="d4"></a> the monopole, and which rank carries $C_\ell$ | the antecedent's statement that there is no monopole temperature anisotropy in the CGI approach, made executable. Under the weight every caller of (102) then took, the rank-0 monopole sector is 0.002% of $C_\ell$ and the rank-1 dipole 100.5% of it (T-57). Runs both weights every time | `v1.3.0` |
| **D10**<a id="d10"></a> what A-3 cost v1.3.0 | v1.3.0's driving held $\Phi$ constant below the recombination grid's first point while modes started earlier (T-51), so the oscillator crossed the radiation era on a potential that did not decay. It reports which modes have a radiation era to see and how much $\Phi$ the held form omits, 0.13% at $k=10$ and 105% at $k=600$, and stops there, because that acoustic grid carried 3 to 26 points below equality (T-64). v1.4.0 solves the potential through the radiation era instead ([D46](#d46)) | `v1.3.0` |
| **D11**<a id="d11"></a> the $\ell=0$ driving terms | the two driving terms of the $\ell=0$ equation, $-\Phi_H'$ and $\tfrac k3\tau_1$, and $a\mathcal B_0=-\tfrac k3\tau_1$ counted once (T-79). $\Phi_H'$ is machine zero on Einstein–de Sitter and 58% of $a\mathcal B_0$ on Planck at $k=10$ | `v1.3.0` |
| **D12**<a id="d12"></a> $v_B+\sigma$ at the source | CAMB's single $g(v_b+\sigma)$ object differenced between the two frames before any projection: no transfer, no $j_\ell$, no weight. $8.9\times10^{-16}$ to $1.4\times10^{-13}$ at every $k$ on both backgrounds, so the rank-1 source is frame-consistent and (102)'s gap is downstream of it (T-82) | `v1.3.0` |
| **D13**<a id="d13"></a> the by-parts 2×2 | the same transport source direct and through its fully integrated-by-parts form, with identical endpoints, in both frames. Both identities hold, since the residual falls under refinement, and the two frames differ by 0.32 to 1.8 of scale, which excludes boundary-against-bulk bookkeeping (T-85) | `v1.3.0` |
| **D14**<a id="d14"></a> the slot repair lattice | the B-slot controls over their full lattice, three of four scoring as failures alone. Its result is withdrawn: T-88's improvement was a spurious factor of $\kappa'$ between 320 and 682 (T-93). Kept so that a withdrawn number can be regenerated and checked | `v1.3.0` |
| **D16**<a id="d16"></a> the $\kappa'^2$ in the integrand | the six pieces of (102)'s Newtonian integrand, each against the others. One term, $\mathcal V\kappa''\hat v_B$, is 94 to 98% of it at $k\le60$ and $1.9\times10^5$ times the physical Doppler source; the acoustic driving is 0.01% and the ISW 0.15%. It does not depend on the weight, so A-2 cannot reach it (T-94) | `v1.3.0` |
| **D17**<a id="d17"></a> the W-form against (102) | the integrating-factor form of the line-of-sight solution evaluated beside (102), in both frames. It reads $\mathcal O(1)$ in both columns and is held inconclusive: its rank-0 row and its CDM column needed inputs the v1.3.0 assembly later supplied | `v1.3.0` |
| **D18**<a id="d18"></a> the $\kappa'$ ledger | the rule that $\kappa'$ may live in $W$, in $\mathcal V$ or in a derivative of either, and never in a coefficient, applied to (102)'s arrays. Every coefficient is affine in $\kappa'$, verified to $10^{-16}$, so the split is exact; $C_1$ and $C_1'$ carry a bare $\kappa'$ that is essentially the whole of them (share 0.99 to 1.02; 0.51 at $k=300$ Newtonian), and $C_0$, $C_2$, $C_2''$ are clean (T-101) | `v1.3.0` |
| **D19**<a id="d19"></a> the $\ell=0$ row control, on the live coefficients | the acceptance measurement for the monopole-row correction. All four of its conditions pass and the restoration alone is wrong (T-107); with Paper 1's rank-one sign the row must carry $a\mathcal B_0$ (supplement, the $\ell=0$ matching row). A difference-based gate cannot see a defect common to both things differenced (M14) | `v1.3.0` |
| **D20**<a id="d20"></a> the two $h$ defects in the scattering rate | T-108's measurement and T-109's evidence, scored against $z_\ast=1088.5$ from the matched external codes, an external gate as M14 requires. The correction moved Planck's first-peak excess under (102) from $+65.8$ to $+29.4$ | `v1.3.0` |
| **D21**<a id="d21"></a> the Sachs–Wolfe scalar, on the live coefficients | $\delta T$, $\Phi_A$ and $C_2'$ and nothing else: no $C_0$, no $C_1'$, no dipole. It passes at 0.68% on Einstein–de Sitter, which moved the search downstream of the source (T-113) | `v1.3.0` |
| **D22**<a id="d22"></a> the transport identity on live histories | the first instrument pointed at transport rather than at coefficients. The identity closes to $10^{-5}$ to $10^{-7}$ with a consistent derivative and fails at 0.3 to 66% with the one (106)/(107) supplies: both are right separately and not usable together (T-114) | `v1.3.0` |
| **D23**<a id="d23"></a> the transfer against Sachs–Wolfe as $k\to0$ | the complete transfer of (102) against the Sachs–Wolfe transfer in the superhorizon limit. The limit exists and is $\ell$-independent, which excludes every projection defect at once, and as built it is $9.4\times10^{3}$ (Newtonian) and $-1.10$ (CDM) where it must be 1; the CDM boundary tends to $-0.9999$, the Sachs–Wolfe transfer with its sign reversed (T-117). The reference is built twice and the two agree to $3\times10^{-8}$ | `v1.3.0` |
| **D24**<a id="d24"></a> the $\Phi'$ sweep | whether the acoustic driving channel of (102) is dead, drowned or unfed. It scales $(\Phi_A'-\Phi_H')$ and nothing else, and reports $\ell_{\rm peak}$ (M16). Drowned: $\kappa''\tilde v_B$ is 99.8% of $\lvert C_1'\rvert$, and restoring the driving alone moves the peak down (T-121) | `v1.3.0` |
| **D25**<a id="d25"></a> the $k$-decomposition of the low-ℓ spectrum | where in $k$ each $C_\ell$ at low $\ell$ comes from. The window $k\le0.1$, where T-117's limit holds, supplies at most 0.64% of any $C_\ell$, so T-117 is not the plateau. Only the shape of the median contributing $k$ survives, since $j_\ell(kr_\theta)$ peaks at $kr_\theta\simeq\ell+0.8\ell^{1/3}$ with a long tail: monotone decay in $\ell$, closed by $\ell=173$ (T-122) | `v1.3.0` |
| **D26**<a id="d26"></a> the bulk-source lattice, screened on G-b | the seven bulk-source controls over their lattice, screened on the cheap gate so that the expensive one is spent only on survivors | `v1.3.0` |
| **D27**<a id="d27"></a> gate G-a: the peak position against $\ell_A$ | $\ell_{\rm peak}/\ell_A$ against the target $0.7723$ ($206/266.720$), a spectrum-level quantity as M16 requires. Its finder once took a global maximum over $\ell\ge2$ and landed on the plateau artefact at $\ell\simeq8$ (T-181b), so the 0.0073 it reported was not a peak position; the finders are now one definition in `scripts/_peak.py`, with the plateau excluded (T-184) | `v1.3.0` |
| **D28**<a id="d28"></a> the restoration crosses, at released $\kappa''$ | the configurations that survived [D26](#d26), run at released $\kappa''$. Cross B gives a first peak at $0.8691\thinspace\ell_A$ in the CDM frame and $0.2770$ in the Newtonian frame, a factor of 3.1 apart, and is not adopted, since $\ell\ge2$ is frame-invariant at first order | `v1.3.0` |
| **D29**<a id="d29"></a> B-17's identity, at released $\kappa''$ | the identity itself, and the first instrument to implement it; `slot_weight_split` is a different claim, which splits $C_1'$ and leaves $\kappa''\tilde v_B$ where it was (T-125). Registered before it ran, and checkpointed row by row (T-127) | `v1.3.0` |
| **D30**<a id="d30"></a> when the spectrum is laid down | the formation-surface instrument on (102): $C_\ell$ accumulated in conformal time inside the quadrature, one pass, with the $\eta_0$ slice required to equal the integral it decomposes. The late share is 0.0000 on all three backgrounds, where ΛCDM and Planck require $O(0.1)$ and Einstein–de Sitter requires exactly zero, and the Einstein–de Sitter null control is the falsifier (T-128) | `v1.3.0` |
| **D42**<a id="d42"></a> the sources at the visibility peak, in $k$ | each slot's source at $\eta_\ast$ fitted in windows one acoustic period wide, each fit calibrated on known waves of the source's own shape (restated, T-199). The Sachs–Wolfe and Doppler sources oscillate through zero at the table's sound horizon, 0.992 and 0.991, in quadrature to 1.3% of $\pi/2$, and against the environment of 3 November the radiation era multiplies the Sachs–Wolfe wave by 8 at $k\sim200$ and 44 at $k\sim500$. It discharges D3 (S45), the sources against $k$: [D42](#d42) draws them linear in each mode for the line of sight the bundle releases, and criterion 5b evaluates the antecedent's printed split, (177)–(179), against (102) mode by mode | `v1.4.0` |
| **D44**<a id="d44"></a> the line of sight in frame-invariant slots | the four registrations of the assembly with Paper 1's source: the three frame conditions to $3.6\times10^{-13}$, the integrated source against each mode's own $-(\Phi_A'-\Phi_H')$ to $4\times10^{-16}$, and one $C_\ell$ in both frames to $2.3\times10^{-14}$. On the solved potential the series holds on Planck, maxima at $\ell=210$, 495, 720 and 1005 and a trough at 375 on its $\Delta\ell=15$ grid, and on ΛCDM since v1.5.0; Einstein–de Sitter keeps two maxima, at 150 and 495, and since v1.5.0 no trough the rule counts, so (d) is not met there as scored, while (a) to (c) hold | `v1.4.0` |
| **D45**<a id="d45"></a> the slots summed back | the three slots against the direct integral they rearrange: the difference falls by four when the step halves, on ΛCDM and Planck in both frames, so it is the direct integral's quadrature and the slot weights stand. On Planck at $\ell=100$ to 400 twice the cross-spectrum of the integrated and Sachs–Wolfe slots adds up to 23%, in phase, and the maxima are the same without the integrated slot | `v1.4.0` |
| **D46**<a id="d46"></a> the solved potential, scored as registered | the radiation era's construction: Kodama and Sasaki's super-horizon fall to $3\times10^{-10}$, the energy constraint, which the solve never integrates, to $3.5\times10^{-10}$ at every $k$, $D/a$ to $2.6\times10^{-11}$ on the backgrounds without radiation, and the photons' anisotropic stress, $(\Phi_A+\Phi_H)/\Phi_A=-0.0435$ at $1.63\thinspace\eta_\ast$ against the registered $-0.042$. With F9 it carries the registered test: the first maximum at 206.0 inside $206\pm6$, the first interior minimum at 360. With helium, $\Phi_A(\eta_\ast)/\Phi_i$ is 0.92553 and the Sachs–Wolfe source 0.37931, beside the registered 0.92539 and 0.37906 | `v1.4.0` |
| **D47**<a id="d47"></a> the tight-coupling transition, scored as registered | v1.5.0's construction (A-5) step by step: the spectrum at each step, the photons carried through the end of tight coupling on their own hierarchy, and gate [(l)](#g-19), the spectrum converged to $3.2\times10^{-5}$ of its maximum with $\ell_{\max}$ doubled, the switch thresholds halved and the read end moved. Recorded and not gated, the Planck heights beside CAMB's and CLASS's: within 4.8% of CAMB's at $\ell=210$, 480 and 720 and 3.67% rms over $30\le\ell\le990$, and 1.33% rms with the polarised feedback, which the release does not carry | `v1.5.0` |
| **D48**<a id="d48"></a> the photons' exit, decided over a period | v1.5.1's registered score (T-217): every place on F9's grid where the exit moves to another crossing, counted and gated, [(i-b)](#g-21b); the exit unmoved, to $1.7\times10^{-5}$ against $2\times10^{-5}$, when the integration is tightened, its steps held or its period's mean sampled twice as finely, [(i-a)](#g-21a); and the transfer either side of the exit against the photons kept in the constraints, [(ii)](#g-22). The modes below $k=30$, added at v1.6.0's regeneration, fail [(ii)](#g-22) at $k=3.063$ and 3.398, $2.2\times10^{-4}$ at most against $10^{-4}$, where the exit's period runs past today: a stated limit, T-222, for a later release | `v1.5.1` |
| **D49**<a id="d49"></a> the drift control, v1.6.0's Step 1 | on 18 pairs of modes named before the run, in both orderings, the hierarchy's drift from Paper 1's Table I aberration rows, integrated along the ray, against the deflection's gradient through the source's position: to $3.8\times10^{-11}$ of the drift, [(q)](#g-28); each half, from $\Phi_A$ and from $-\Phi_H$, against its own target to $1.9\times10^{-11}$, [(r)](#g-29). The deflection counted twice misses by the drift's own size, so the target counts it once | `v1.6.0` |
| **D50**<a id="d50"></a> the source distance | each part of the sky lensed by its own kernel, the recombination shell and up to 16 late shells, against the production's single remapping at the recombination distance: below $7.3\times10^{-6}$ of $C_\ell$ over $2\le\ell\le1000$, recorded and not gated. It is an upper bound that falls as the split is refined, $2.3\times10^{-5}$ at 4 shells and $1.2\times10^{-5}$ at 8, and the visibility's own width in distance is not in it | `v1.6.0` |
| **D51**<a id="d51"></a> the frame control, v1.6.0's Step 3 | the CDM threading's drift, built from the CDM shear (Paper 1's Eq. (72)), the sections' conformal factor (Eq. (53)) and the tilt, relabelled at the one receiver, against the Newtonian drift less its emission term: one sky to $4.0\times10^{-5}$ of the drift against 1%, [(s)](#g-30). Without the relabelling it misses by at least 0.39 of the drift on all 36 pairs, so the comparison sees the relabelling, and with the time grid halved the residual falls | `v1.6.0` |
| **D52**<a id="d52"></a> the lensed spectrum, v1.6.0's Step 2 | PLANCK's spectrum remapped through S24 by the bundle's own lensing potential, over $2\le\ell\le1000$: the change at half the potential is a quarter of the change to $3.8\times10^{-2}$ against 5%, [(t1)](#g-31a); the variance is conserved to $6.3\times10^{-4}$, [(t2)](#g-31b); CAMB's full-sky method on the same inputs agrees to $3.8\times10^{-10}$ of $C_\ell$, a check of the implementation, [(t3)](#g-31c); the polarisation setting is held fixed to $10^{-16}$, [(u)](#g-32); raising the input range moves it by $8.2\times10^{-5}$, [(v)](#g-33); the interface holds, (w1, w2); and the remapping's orders beyond the second, $1.1\times10^{-2}$ of $C_\ell$ at twice the amplitude, are recorded, [(w3)](#g-34c). F12 is drawn from it | `v1.6.0` |
| **D53**<a id="d53"></a> the remainder | every product of two first-order quantities in Paper 1's second-order operator other than the drift, on the control's pairs, recorded and not gated. Summed over both orderings it is the gravitational time delay, up to 1.2 of the drift on the pairs at right angles, and the rest, up to $7.4\times10^{-2}$, which is indicative because it depends on the brightness variable at the level of the terms v1.6.0 excludes | `v1.6.0` |
| **D54**<a id="d54"></a> the observer's own frame | the exact relabelling between two four-velocities at the receiver, $\Pi_C=\mathcal D^4\Pi_N$ with the exact aberration, applied to the key figure's $10^\circ$ patch at $\beta=1.2\times10^{-3}$: the local angular scale changes by $\beta\cos\theta$ to $9.2\times10^{-7}$ and the Doppler factor is $\gamma(1+\beta\cos\theta)$ to $1.6\times10^{-6}$; at $\beta=0$ it is the identity to $3.8\times10^{-10}$. Recorded and not gated | `v1.7.0` |
| **D55**<a id="d55"></a> the seamless control's ladder | Step 1's control at $k_T=60$, 120 and 240 on each background: converged to rank 384 on Planck, 391 on ΛCDM and 240 on Einstein–de Sitter; at the top rung [(q)](#g-28) holds but the truncation cannot be doubled, since the PSTF normalisation overflows double precision beyond rank 1030 (T-226). Recorded and not gated | `v1.7.0` |
| **D57**<a id="d57"></a> the neutrinos' start and constraints | on Planck and ΛCDM: the lowest mode from $\eta_i$, $\eta_i/2$ and $\eta_i/4$ agrees at $\eta_\ast$ to $4.6\times10^{-11}$, [G-39](#g-39); the stress outside the horizon to $1.1\times10^{-4}$ of $\tfrac25f_\nu$ at every start and $3.6\times10^{-4}$ at $a=3a_i$, [G-40](#g-40); $\mathcal R=-\tfrac53$ at the start to $4.0\times10^{-16}$; the curvature through equality to $1.4\times10^{-6}$, [G-41](#g-41); and the energy constraint at $5.13\times10^{-10}$ and $5.31\times10^{-10}$ against v1.7.0's $7.12\times10^{-10}$ and $7.65\times10^{-10}$ with the photons alone, [G-42](#g-42) | `v1.8.0` |
| **D58**<a id="d58"></a> containment against v1.7.0 | with the neutrinos off, Planck's 4481 and ΛCDM's 4563 modes are v1.7.0's bit for bit against v1.7.0's code on one machine, in both threadings and the lensing potential, and the 18 records on a predecessor's route and on Einstein–de Sitter return v1.7.0's rows, [G-38](#g-38). It takes the place of D56, containment against v1.6.0, whose record is kept as v1.7.0 wrote it and whose generator is retired | `v1.8.0` |
| **D59**<a id="d59"></a> the neutrinos' exit | on D48's 104 modes the neutrinos' exit moves the transfer by at most $6.7\times10^{-5}$ of its largest value against the neutrinos kept to $\eta_0$, [G-44](#g-44); both species leaving at once, recorded, exceed $10^{-4}$ only at $k=5.072$ and 5.407 (N-229) | `v1.8.0` |
| **D60**<a id="d60"></a> the neutrinos' closure and their two steps | raising their $\ell_{\max}$ from 32 to 48 moves Planck's $C_\ell$ at $\ell\le1000$ by $1.2\times10^{-8}$, [G-43](#g-43); the two recorded steps on Planck, photons alone to the neutrinos as a fluid and fluid to free streaming, with the maxima read by one estimator: the free streaming lowers maxima two to five to 0.79–0.81 of the fluid's and moves the series to lower $\ell$ by 5 to 13 | `v1.8.0` |


### Gates

Every registered gate, numbered G-*n* in one running sequence, with the label it was
printed with and what it tests; the text links each label here. The supplement's gate
register states where each was registered.

| gate | label as printed | what it tests |
|---|---|---|
| <a id="g-1"></a>G-1 | criterion 1 | the free-streaming recursion against external hierarchies |
| <a id="g-2"></a>G-2 | criterion 2 | symbolic covariance under a change of frame, and the covariant-to-mode round trip |
| <a id="g-3"></a>G-3 | criterion 3 | the harmonic phase convention |
| <a id="g-4"></a>G-4 | criterion 4 | a known-wrong control that fails in a known shape |
| <a id="g-5"></a>G-5 | criterion 5 | the claimed range in $\ell$ |
| <a id="g-5a"></a>G-5a | criterion 5a | the Sachs–Wolfe limit over $2\le\ell\le20$ |
| <a id="g-5b"></a>G-5b | criterion 5b | the assembly-order test: (102) against (177)–(179) |
| <a id="g-6"></a>G-6 | G-a | the peak position against the acoustic scale |
| <a id="g-7"></a>G-7 | G-b | the bulk-source screen |
| <a id="g-8"></a>G-8 | *(a)* | the three frame conditions with the source as printed |
| <a id="g-9"></a>G-9 | *(b)* | the gravitational content carried at the visibility |
| <a id="g-10"></a>G-10 | *(c)* | one spectrum in two frames from the exact identity |
| <a id="g-11"></a>G-11 | *(d)* | the peak series in both frames |
| <a id="g-12"></a>G-12 | *(e)* | one spectrum in two frames on Planck |
| <a id="g-13"></a>G-13 | *(f)* | the first maximum at $206\pm6$ |
| <a id="g-14"></a>G-14 | *(g)* | no radiation era, no change |
| <a id="g-14a"></a>G-14a | *(g1)* | the radiation-era start, halved |
| <a id="g-14b"></a>G-14b | *(g2)* | the released potential where it is kept |
| <a id="g-15"></a>G-15 | *(h)* | helium in the recombination |
| <a id="g-16"></a>G-16 | *(i)* | the damping against the diffusion scale |
| <a id="g-17"></a>G-17 | *(j)* | the stress constraint before decoupling |
| <a id="g-18"></a>G-18 | *(k)* | containment against the radiation era |
| <a id="g-19"></a>G-19 | *(l)* | convergence of the transition |
| <a id="g-20"></a>G-20 | *(m)* | the energy constraint through the transition |
| <a id="g-21"></a>G-21 | score (i) | the photon exit independent of the integration |
| <a id="g-21a"></a>G-21a | score (i-a) | the exit unchanged by the integrator |
| <a id="g-21b"></a>G-21b | score (i-b) | the places where the exit moves, counted |
| <a id="g-22"></a>G-22 | score (ii) | the transfer against the photons kept to today |
| <a id="g-23"></a>G-23 | score (iii) | the grazing mode beside its neighbour |
| <a id="g-24"></a>G-24 | score (iv) | every earlier verdict kept |
| <a id="g-25"></a>G-25 | *(n)* | the second-order coefficients in closed form |
| <a id="g-26"></a>G-26 | *(o)* | containment against v1.5.1 |
| <a id="g-27"></a>G-27 | *(p)* | bilinearity and the null on the background |
| <a id="g-28"></a>G-28 | *(q)* | the deflection counted once |
| <a id="g-29"></a>G-29 | *(r)* | both halves of the bending |
| <a id="g-30"></a>G-30 | *(s)* | one sky in two threadings |
| <a id="g-31"></a>G-31 | *(t)* | the lensing correction as a null |
| <a id="g-31a"></a>G-31a | *(t1)* | the quartic scaling |
| <a id="g-31b"></a>G-31b | *(t2)* | the one-point variance conserved |
| <a id="g-31c"></a>G-31c | *(t3)* | agreement with the correlation-function method |
| <a id="g-32"></a>G-32 | *(u)* | linearity at fixed quadrupole coupling |
| <a id="g-33"></a>G-33 | *(v)* | the input range of the remapping |
| <a id="g-34"></a>G-34 | *(w)* | the amplitude scaling |
| <a id="g-34a"></a>G-34a | *(w1)* | lensing after the amplitude, factorised |
| <a id="g-34b"></a>G-34b | *(w2)* | the quadratic scaling at second order |
| <a id="g-34c"></a>G-34c | *(w3)* | the higher orders of the whole-sky remapping |
| <a id="g-35"></a>G-35 | *(x)* | containment against v1.6.0 |
| <a id="g-36"></a>G-36 | *(y)* | the null on every background |
| <a id="g-37a"></a>G-37a | *(z1)* | the two halves equal on Einstein–de~Sitter |
| <a id="g-37b"></a>G-37b | *(z2)* | the lensing potential against its geometric integral |
| <a id="g-38"></a>G-38 | G-38 | containment against v1.7.0 |
| <a id="g-39"></a>G-39 | G-39 | the start, halved twice |
| <a id="g-40"></a>G-40 | G-40 | the neutrinos' stress outside the horizon |
| <a id="g-40a"></a>G-40a | G-40a | — at every mode's start |
| <a id="g-40b"></a>G-40b | G-40b | — on the lowest mode at $a=3a_i$ |
| <a id="g-40c"></a>G-40c | G-40c | — the curvature at the start |
| <a id="g-41"></a>G-41 | G-41 | the curvature conserved through equality |
| <a id="g-42"></a>G-42 | G-42 | the energy constraint with the neutrinos |
| <a id="g-43"></a>G-43 | G-43 | the neutrinos' closure |
| <a id="g-44"></a>G-44 | G-44 | the neutrinos' exit |
| <a id="g-45"></a>G-45 | G-45 | every v1.7.0 verdict kept with the neutrinos |

### Compute cost

`scripts/benchmark_single_run.py` measures one angular correlation function
from all the physics at a fixed parameter set, excluding the tests, the
figures and the manifests, which measure what it costs to check the bundle
rather than to run it.

*Snapshot: CPython 3.13 on Linux x86_64 (two cores), numpy 2.5, 2026-11-18,
on v1.4.0's path: each mode's potential solved through the
radiation era, the frame's coefficients built from it, and the three
frame-invariant slots projected, in the CDM frame; 39 multipoles to
$\ell=990$, 4480 modes to $k=1500$, `PLANCK_MODEL`. A benchmark is a property
of a machine, so it is dated; run the script to replace it.*

| stage | seconds | share | why |
|---|---:|---:|---|
| background | 0.04 | 0.0% | adaptive quadrature per panel; independent of k and ℓ |
| recombination history | 0.44 | 0.0% | a stiff Radau solve for Peebles, then the visibility and opacity |
| environment and transfer function | 0.46 | 0.0% | the η grid, the released potentials, the Bond–Efstathiou shape |
| Bessel table | 6.91 | 0.3% | j_ℓ(x) tabulated once and reused by every mode |
| per-mode loop | 2143.82 | 99.6% | the radiation-era solve, the coefficients and the projection, once per k |
| &nbsp;&nbsp;*of which* the radiation-era solve | *1668.58* | *77.5%* | the potential with the CDM, the baryons and the photons, from η_i |
| &nbsp;&nbsp;*of which* coefficients | *18.03* | *0.8%* | assembling C₀, C₁, C₂ in the frame from the solved mode |
| &nbsp;&nbsp;*of which* projection | *457.19* | *21.2%* | the three slots, ∫dη against j_ℓ for every ℓ |
| primordial power | 0.00 | 0.0% | P(k) ~ k^(n_s−4), one array |
| k quadrature to C_ℓ | 0.01 | 0.0% | one integral per multipole against the stored transfer |
| C_ℓ → C(θ) | 0.01 | 0.0% | Legendre sum at 721 angles |
| total | 2151.69 | 100% | 479 ms per mode, over 4480 modes |

The cost is in the per-mode loop, and three quarters of it is now the
radiation-era solve, which v1.3.0 did not have. The previous snapshot, on
2026-10-15 and on (102)'s path, measured 316 ms per mode over 1433 modes: one
spectrum now takes 36 minutes where it took 8, from more modes (the $k$ grid
derived since T-56) and a dearer mode. The projection is a fifth, and assembling the
coefficients from the solved mode is under 1%. It is linear in the number of
modes, since each mode is independent. Recombination is 0.02%, and
$C(\theta)$ itself takes 0.01 seconds.

Decision S24 was argued on the 2026-10-15 measurement. $A_s$ and $n_s$ enter
only the last two rows, which cost 0.01 s against the 2144 s above them, so a sampler
that re-runs the whole chain for each proposal recomputes what it could store.
The v1.5.0 interface therefore exposes $T_\ell(k)$ and its grid as a product,
not only $C_\ell(\theta)$. Decision **S30** defers run-time optimisation to a
dedicated assessment for v2.0.0: the loop is embarrassingly parallel, and
tuning it before the interface it is measured against exists would optimise
ahead of the requirement.

## Provenance and decisions

The records behind every physical claim here are in `provenance/`, so that a
claim can be traced to the equation it came from and the measurement that
checked it.

| | |
|---|---|
| decisions | `provenance/DECISIONS-v1.0.0.md`: S (scope), L (lineage), V (visual grammar), D (documents), R (reproducibility) |
| the antecedent's errors | `provenance/ANNALS-II-ANTECEDENT-AND-CORRECTIONS-v1.md`: B-1 to B-18, each with the printed equation beside the corrected one |
| this bundle's errors | `provenance/BUNDLE-DEFECTS-v1.md` |
| the approximations | `provenance/SOURCE-APPROXIMATIONS-v1.md`: A-1 to A-5, each with what it costs and where |
| conventions and equation numbers | `provenance/conventions.md`; `provenance/EQUATION-NUMBERS-ANNALS-II-v1.md` maps every label to its published number |

The decisions that constrain the physics:

- **S1**: the deliverable is the CDM and ΛCDM angular power spectra in the
  almost-Friedmann–Lemaître formulation, (186) from (176), by both the mode
  route and the covariant route (187)/(188), because one route cannot check
  itself.
- **S15**: an approximation of the source is not a finding against it. The
  antecedent's deliberate narrow choices are reproduced and recorded as A-1 to
  A-5, and only defects are corrected. A departure from an approximation is
  allowed where the source is not the target, and is named at the call site
  and in the caption.
- **S26**: relations Gebbie et al. (2000) needs and never wrote, the generic
  $\dot{\mathcal B}_A$ and the expansion–potential relation that checks them,
  are derived here rather than deferred.
- **S27**: every artefact carries a maturity rung, and a release gates on the
  rung.
- **S43**: a default that encodes an approximation is named at every call site and
  enforced by the release gate, because an unstated weight is an unstated
  approximation.
- **T-23**: a derivative comes from a published relation, never from a spline
  through a stored amplitude, because mode-expanding a derivative is not
  differentiating a mode amplitude.

**S19** fixes the release order: the associated paper submitted, then this repository
public, then each release public as it lands.

## Future situation

v1.6.0, released on 24 December 2026, is the second order in the shear, the
release this repository is named for, and v1.7.0 carried it to every
background; v1.8.0, open as v1.8.0-dev, puts the neutrinos back. v1.6.0's terms are the associated paper's
$\mathcal O(\varepsilon^2\ell)$ couplings, and every identification it uses
at second order is derived again at that order in $1+3$ variables and never
carried from a first-order matching (the supplement's *Notation leakage*).
The baseline is v1.5.0's construction as the patch v1.5.1 leaves it: the
photons carried through the transition on their own hierarchy, with Thomson
scattering's unpolarised feedback and no diffusion factor, helium in the
recombination and `LCDM_MODEL`'s radiation. Its registered test passes, and on
Planck its heights stand within 4.8% of CAMB's at the maxima, recorded and not
gated.

v1.6.0's test was registered in the supplement before any of it was built,
under three rules, and every gate passes as the supplement scores it. Its effect is measured as a difference against v1.5.1 at a
fixed treatment of polarisation, at both $\bar f_2=\tfrac1{10}$ and
$\tfrac14$, so that polarisation, when it comes, cannot invalidate it. The
null is registered with the term: the nonlinear coupling is the $1+3$
hierarchy's route to lensing, and its contribution to $C_\ell$ is quartic in
$\Phi$ and equals standard lensing; a residual beyond that is a finding to
adjudicate, not a result. And the deflection is counted once. The part of the
second-order angular operator that grows with $\ell$ is the deflection
itself, and the rest is bounded, so the computation
takes the deflection as a remapping, carries the bounded remainder in the
hierarchy, and keeps the seamless route, everything in the hierarchy, as a
control on a reduced range of $\ell$, where it converges. That keeps the associated paper's
claim, one derivation with its frame covariance exhibited, without making the
production run depend on the hierarchy's convergence at high $\ell$. That the
hierarchy and the remapping do not count the deflection twice is a registered
test.

After v1.6.0 the sequence divides by scope: **Part A** is the temperature
spectrum, and **Part B** the coupled temperature and polarisation. These are
planned stages, not results.

| | the question | what it adds, physically |
|---|---|---|
| **v1.7.0** | *Is the second-order sky the same on every background?* | v1.6.0 through the full chain on the three models; the quartic contribution measured against Paper 1's closed form; the seamless route's convergence in rank; each source lensed on its own path; each threading's attribution of the deflection; the observer's own frame |
| **v1.8.0** | *What do free-streaming neutrinos do?* | the neutrinos, massless at $N_{\rm eff}=3.044$ where the baseline carries $N_{\rm eff}=0$: a second, collisionless species with its own brightness hierarchy, whose anisotropic stress enters the shear and the electric part of the Weyl tensor, and whose density moves matter–radiation equality. A mass, if calibration needs one, is a later term of its own |
| **v1.9.0** | *What does reionisation do?* | a second epoch of the visibility, through the Thomson term the hierarchy already carries; for the temperature spectrum, mostly a suppression degenerate with the amplitude |
| **v1.10.0** | *What does the polarisation's feedback do to the temperature?* | Thomson scattering's polarised return to the temperature at its effective coefficient, $\bar f_2=\tfrac14$ (16/15 where the unpolarised return gives 8/9), released as a labelled configuration beside the unpolarised reference, $\tfrac1{10}$. Temperature output only, with no polarised hierarchy, so it stays in Part A. The coefficient is exact only in the leading relaxation limit, and v3.0.0 measures its error; until then the gap between the two configurations is a stated limit of any calibration |
| **v1.11.0** | *Is Part A ready to be calibrated?* Only if still needed | performance work on the per-mode loop, the physics unchanged bit for bit. Calibration itself is planned in a separate repository, from a released Part A tag, with an emulator rather than sampling of the solver. It is temperature only, so an outside prior on the reionisation optical depth is a labelled sensitivity, and nothing returns from it to this repository without a registration here |
| **v2.x** | *Is trace-free gravity a fourth model? How nearly isotropic must the radiation be?* | the trace-free model as a register entry, which in its minimal form computes as ΛCDM, with $\Lambda$ entering as a constant of integration, and is checked against it for equivalence, with a residual closure only once one is accepted; then the almost-EGS bounds, the theorem the line of work rests on, which the bundle has not yet bounded: `provenance/ALMOST-EGS-BOUNDS-v1.md` is a table skeleton with no derived bound in it |
| **v3.x** | *What does the polarised hierarchy add?* | Part B, from the screen-projected hierarchy. With polarisation generation switched off its temperature spectrum reproduces Part A's unpolarised configuration exactly; switched on, it measures the error of v1.10.0's effective coefficient. No Part A artefact is relabelled |

An envelope term is not changed while the source assembly beneath it is being
measured, because moving the envelope moves the number the measurement reads,
and a second-order term added to a linear assembly that is not yet right adds
a second unknown. A-5 therefore follows v1.4.0, and the shear terms follow
A-5, rather than run beside them.

## Scientific boundary

This is an analytical reproducibility bundle for the associated paper and its
supplement. It is not an empirical calibration, not a parameter-estimation
pipeline, and not a Boltzmann code for general use.

No new effect is claimed here, and none is reported. The exact $1+3$
covariant radiation multipole hierarchy contains couplings between the shear
and the temperature multipoles whose coefficient grows linearly in $\ell$.
Their $O(\varepsilon^2\ell)$ content is gravitational lensing together with
observer aberration, with no residue, and nothing here is a detection claim.

Two statements travel together. The nonlinear contribution
$\delta\tau_{\rm NL}$ matters: it is not negligible and not an artefact. It
also adds nothing, redistributing power rather than creating it, because
$\delta\tau_{\rm NL}\propto\Phi\Phi$ makes its contribution to $C_\ell$
quartic in $\Phi$ while the linear $C_\ell$ is quadratic.

The bundle reproduces and does not argue. Any physics claim belongs to the
paper, and no claim appears here that is not in the paper.

## Repository structure

```text
config/                  Accepted scientific and release configurations
functions/background/    The FLRW background, integrated from the 1+3 constraint
functions/frames.py      The frame shift, symbolically, with orders tracked
functions/harmonics/     PSTF weights, the recursion, and the external hierarchies
functions/spectra/       Sources, recombination, the acoustic pair, the line of sight, the spectrum
functions/plotting/      House visual style, shared by every figure
scripts/                 Active reproduction and verification commands
tests/                   Compact claim-bearing regression suite
tests/frame/             Frame instruments, importing nothing else here
data/                    No empirical data are required
outputs/                 Machine-readable curve and summary evidence
figures/                 Versioned PDF/PNG figure pairs
tables/                  Generated audit tables: equations, parameters, notation
tikz/                    Generated diagrams for the supplement
captions/                Standalone captions, and the figure plan for the set
diagnostics/             Generated scientific acceptance checks
docs/                    The theory audit the frame instruments write, and the self-assessment
reference/               External reference spectra the figures draw as context
source/source-v1.1.6/    Paper 1 (arXiv v4), frozen 2 November 2026, with its algebra check
source/source-v1.2.5/    Paper 1 (arXiv v5), frozen 13 December 2026, with its checks and results
provenance/              Theory-to-code traceability and the corrections record
supplementary-materials/ The computational supplement's source: main.tex and its pieces
```

The [original edition](source/source-v1.1.6/) and the [extended edition](source/source-v1.2.5/)
retain separate source archives. The extended edition adds two results, the
source-distance lensing bias and an exact covariant proof that the two
threadings give one sky, and its archive contains the article, bibliography,
figures and tables. Its [scripts directory](source/source-v1.2.5/scripts/)
contains the independent algebra check and the two recorded results.
The manuscript versions are independent of the computational release numbers.
Each computational development line is tied to its own frozen manuscript
edition: v1.1.6 (arXiv v4) is the source for computational tags v1.0.0 through
v1.6.0, inclusive; v1.2.5 (arXiv v5) is the source from v1.7.0-dev on. Earlier releases retain their original source basis, and
the sources of later lines are frozen here as each is registered.
The [source catalogue](source/README.md) is maintained as editions are registered;
the contents of the versioned source directories remain immutable.

Two suffix conventions operate here, and they are different rules. Figures and
tables carry the release in which they were first drawn, not the one that
last regenerated them: F6 and F8 carry `-v1.1.0`, the figures specified at
v1.0.0 keep theirs, and `tables/equations-v1.0.0.tex` keeps its suffix through
every regeneration. The supplement carries the release it belongs to (decision
S36, amended at v1.3.14 to follow the house exemplar,
`github.com/timgebbie/correlation-emergence-reproducibility`, and again at
supplement v1.6.1, when the single file was split). An edition states its
number on the supplement's title page, and the tag of each release freezes the
source tree it carries, so no earlier source is kept beside the live one
(`provenance/RETIRED-v1.md` lists what left the tree, and where to find it).
Earlier releases' notes are kept together in `release-notes/`, and the root
carries the current release's alone. There is one
rendering in the tree at any time, `SUPPLEMENTARY-MATERIAL-vX.Y.Z.pdf` at the
root, named for the edition the master states, because the rendering of record
for an earlier release is its release asset and its archived DOI. Until
supplement v1.6.1 the document was a single file at the root; it is now
`supplementary-materials/main.tex` and the pieces it inputs, each a
contiguous part of that file, cut at a section boundary.
`scripts/check_release_hygiene.py` is the gate, and T-50 is what happens
without it. Public tags and their release assets do not change.

## Installation

```bash
python -m venv .venv && . .venv/bin/activate     # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Python 3.13 is the verified interpreter. PowerShell 5.1 has no `&&`; use `;`.

## Reproducing the active outputs

```bash
python scripts/run_all.py --strict     # regenerate everything, fail on any drift
python scripts/run_all.py --rerun      # regenerate without the drift gate
```

`--strict` is the release route: it regenerates every output, figure and
table, recomputes the manifests, and fails if any artefact differs from the
recorded hash. `--rerun` is the development route.

```bash
python scripts/make_tables.py          # regenerate the audit tables
python scripts/make_figure_pages.py    # regenerate the supplement's figure section
python scripts/build_supplement.py     # build the supplement PDF
python scripts/make_manifests.py       # regenerate the two SHA256 manifests
python scripts/sync_conventions.py     # regenerate provenance/conventions.md
pytest -q                              # the claim-bearing regression suite
```

The frame instruments are a second suite and run on their own:

```bash
python tests/frame/run_all.py          # every frame instrument, in order
python tests/frame/doctor.py           # why the suite will or will not run
```

`tests/frame/run_all.py` and `scripts/run_all.py` share a name and do
different things: the first runs the frame instruments and writes
`docs/THEORY-AUDIT.md`, the second regenerates the bundle's artefacts. Run
both from the repository root, where the path says which one is meant.

## Verification status

**Released as v1.7.0; this tree is v1.8.0-dev.** Every artefact carries a
maturity rung, and a release gates on the rung (S27).
`provenance/RELEASE-STATUS-v1.md` carries the rungs and is generated and
verified: a claim whose module, object, test or harness entry is missing fails
the run.

| what is checked | where |
|---|---|
| the physics, against four external hierarchies and two independent routes | `pytest -q`; `tests/` |
| the frame conditions, from instruments whose independence is checked rather than asserted | `python tests/frame/run_all.py`; `docs/THEORY-AUDIT.md` |
| acceptance criteria, with criterion 5b itemised | `release-notes/RELEASE-NOTES-v1.0.0.md`; `provenance/CRITERION-5B-v1.md` |
| every discretisation in the tree, by walking the AST | `provenance/GRID-REGISTER-v1.md` |
| every generated CSV names the code that wrote it, and a stamp the tree no longer computes is listed for regeneration | `python scripts/check_release_hygiene.py` (T-197) |
| the measured defects, including repairs attempted and withdrawn | `provenance/BUNDLE-DEFECTS-v1.md` |

The frame instruments import no project code, and the suite enforces that.
`tests/frame/_common.py` refuses any `sys.path` entry resolving to a bundle
directory outside `tests/frame`, and any imported module whose file lies under
the bundle outside it. It names a violation by path rather than by module
name, exits 2 without emitting a result line, and every record carries
`independent` and `isolated_interpreter`. `FRAME_ALLOW_PROJECT_IMPORTS` opens
the gate for a deliberate experiment, and the record then says so.
`python tests/frame/doctor.py` reports why the suite will or will not run on a
given interpreter, using the standard library alone. The number of instruments
is in `tests/frame/README.md`, which reads its registry as a glob over the
directory.

A green harness is not a correct spectrum: `run_all.py --strict` reporting
`CLEAN` says that every registered artefact regenerated and nothing more
(T-54).

This file does not assert where the released tag sits. The repository carries
that, so this file carries the check (T-30):

```
git tag --list v1.7.0                                  # does it exist
git log --oneline -1 v1.7.0                            # where does it point
git merge-base --is-ancestor v1.7.0 HEAD; echo $?      # 0 if it is behind the tip
```

`PORTABLE-MANIFEST-SHA256.txt` is the manifest that binds: it excludes the
renderings and canonicalises numerics to nine significant figures, and a
mismatch there blocks a release. The PNGs that report as drifted on some
machines carry a 5 770-byte `caBX` chunk inserted by the desktop bridge, not by
anything here, and the `.pdf` of each round-trips byte-exact (T-15, T-36). AI
assistance is disclosed in `provenance/AI-PROVENANCE-v1.md`.

## Version-control policy

Semantic versioning. `CITATION.cff` states the released version and this
README's header states the tree version, so a tree is never presented as a
release. Both are stamped by `scripts/_versions.py`, the one module that says
what version this tree is.

A released tag is never moved. The full history is in `CHANGELOG.md`; the
decisions behind it are in `provenance/DECISIONS-v1.0.0.md`.

## DOI, citation and license

| Item | Value |
|---|---|
| **Associated paper** | Gebbie, Tim (2026). *Frame covariance of CMBR lensing in the exact 1+3 covariant radiation hierarchy*, Paper 1, University of Cape Town. arXiv:astro-ph/9912072v4, [doi:10.48550/arXiv.astro-ph/9912072](https://doi.org/10.48550/arXiv.astro-ph/9912072). Submitted 2026-10-16. CC BY 4.0. Cite it with its version suffix, as the note at the top says |
| **Supplementary PDF** | [SUPPLEMENTARY-MATERIAL-v1.8.4.pdf](SUPPLEMENTARY-MATERIAL-v1.8.4.pdf) |
| **GitHub repository** | [timgebbie/frame-covariant-cmb-reproducibility](https://github.com/timgebbie/frame-covariant-cmb-reproducibility) |
| **ZivaHub/Figshare DOI** | [10.25375/uct.34069509](https://doi.org/10.25375/uct.34069509), live. The concept DOI always resolves to the latest version, so it is the one to cite |
| **Lean certification** | [timgebbie/frame-covariant-cmb-lean](https://github.com/timgebbie/frame-covariant-cmb-lean), a separate public repository: the machine-checked certification of Paper 1 |
| **Associated antecedent** | Gebbie, T.; Dunsby, P. K. S.; Ellis, G. F. R. (2000). *1+3 covariant cosmic microwave background anisotropies II: the almost-Friedmann–Lemaître model*. Annals of Physics **282**, 321–394. [doi:10.1006/aphy.2000.6034](https://doi.org/10.1006/aphy.2000.6034) |
| **Code license** | MIT, see [`LICENSE`](LICENSE) |
| **Supplement, text, figures and tables** | CC BY 4.0, see [`CONTENT-LICENSE.md`](CONTENT-LICENSE.md) |

Citation metadata is in [`CITATION.cff`](CITATION.cff). Its `version` field
tracks the tag that exists, not the one in preparation: GitHub's *Cite this
repository* reads it, and a version there that has not been released would
assert a release nobody can fetch.

### AI use

This bundle was developed with a large language model
(Anthropic's Claude), used under the supervision and
review of T. Gebbie, the responsible author. Attribution
tags such as `P1-T` and `P1-B` in its files name working
roles and not authors. The record is
[`provenance/AI-PROVENANCE-v1.md`](provenance/AI-PROVENANCE-v1.md).
