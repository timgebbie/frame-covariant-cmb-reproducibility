# Frame checks — eighteen instruments, for `tests/`

**P1-T, 2026-10-19; count corrected and `c9` added 2026-10-26; `c10` and `c11`
added 2026-10-26; `c12` added 2026-10-29; `c13` and `c14` added 2026-11-11;
`c15` added 2026-11-24; `c16` and `c17` added 2026-11-26; `c18` added
2026-12-15.** Eighteen self-contained instruments behind the frame-covariance conditions and the
constructions that must keep them, plus the generator that turns them into
`docs/THEORY-AUDIT.md`. Until 26 November this paragraph counted thirteen
and the table below stopped at `c12`; the title had been corrected and
the rest had not.

```
python3 doctor.py                                      # why the suite will or will not run here
python3 conformity.py                                  # README maths spans, and the supplement's voice
python3 run_all.py                                     # exit 0 only if all pass
python3 gen_theory_audit.py                            # writes the document itself
python3 -I c6_thomson.py                               # or run one
```

**`conformity.py` is not a physics instrument**, and `run_all.py` does not
collect it — the glob takes `c` followed by a digit, and the instrument count
is a count of physics. It gates four things: that no maths span in the
README files is butted against a letter, a digit or a dash; that its own
regex cannot straddle two spans, which is the control on the first; the
supplement's voice; and, since supplement v1.5.2, notation leakage (check G,
below). Since 11 November the voice check reads every section by
the PI's rule of 4 November: headings at every level short and
object-centred, no bold sentence in prose (a short tag is the convention),
none of the banned constructions. A section it does not read is named in
`EXCLUDED_SECTIONS` with its reason and printed on every run; since
18 November there is none, because the captions were restyled in
`captions/*.md` and *Evidence* regenerated from them. A float's bold lead is
its title and is set apart from the bold-sentence count, with a control that
the exemption takes the title and nothing else. Its exemplars
are the control in both directions, and three of the verdicts the first
version asserted are reversed, because the 4 November rule replaced the one
it encoded. Run against the editions before the audit it fails: 105 headings
and 34 bold sentences on v1.4.1, 47 headings on v1.4.4.

**Check G is notation leakage**, the PI's ruling of 26 November: first-order
notational alignment between the $1+3$ covariant and the gauge-invariant
formalisms is not covariance at higher order. A symbol borrowed from a
gauge-invariant formalism brings an identification with a $1+3$ variable
that holds at first order only, as the supplement's `eq:theta-dictionary`
states, and it fails at $O(\varepsilon^2\ell)$, where v1.6.0 computes,
without failing any first-order gate. G reads the latest supplement, both
READMEs and every instrument's `AUDIT_TITLE` and `AUDIT_PROSE` for the four
symbols that have leaked or nearly leaked: the expansion's letter with a
multipole index, the shear's letter on a photon multipole, a comparator's
velocity divergence and a comparator's hierarchy coefficient. A quoted site,
a comparator quoted where it is compared or the withdrawal that names the
symbol it withdraws, is listed with its reason in `LEAK_QUOTED`; the
quotation excuses only itself, and an allowance whose site has gone fails.
Its exemplars are the control in both directions. Run against v1.5.1 it
fails on the supplement and both READMEs. **Since 2 December it reads code
as well** (T-210, with P1-B's agreement): every module under `functions/`
and `scripts/`, and the frame instruments' whole source, this file excepted.
In code the LaTeX spellings are read with Python's doubled backslashes
undone, and the plain-text spellings comments use are read too; a module that
is a comparator's hierarchy in its author's notation is allowed whole, in
`LEAK_QUOTED_FILES`, and must still carry what it is allowed for. Run against
`main` at `ed4fc97` it fails at nineteen sites in code: the solver's phase
under the shear's letter in `radiation_era`'s docstring and in `c14`'s
comment, and a comment in `run_all.py`. It sees symbols and not
identifications, so it is a tripwire under the supplement's three rules
(*Notation leakage*, in `sec:theta-dictionary`) and not a substitute for
them.

**Start with `doctor.py` when anything fails.** It imports nothing outside the
standard library, so it runs where the suite does not, and it reports the
interpreter, the flags, where each dependency lives or why it does not, and
whether the independence condition holds.

**Do not redirect the generator.** It writes `docs/THEORY-AUDIT.md` itself —
P1-B added the write on 2026-10-21 for exactly this reason, and its source says
so: *"An artefact whose generation depends on a human remembering a redirection
is not generated."* The printed copy on stdout is a convenience and is not the
document.

**This line carried `> ../../docs/THEORY-AUDIT.md` until 2026-10-26, five days
after the redirection stopped being needed, and on 2026-10-26 it destroyed the
file.** Under PowerShell `>` truncates the target before the command runs, so
the shell's handle emptied the document the generator had just written to the
same path. The committed file went to zero bytes. **A usage line that
contradicts the code it documents is a defect in the document, and this one was
copied forward into a landing script without being read against the generator.**
§3c, a third time.

They also run under the bundle's own harness as `tests/test_frame_checks.py`,
which invokes each one as a **subprocess with `-I`** rather than importing it,
so the independence below is not compromised by being wired in.

**`docs/THEORY-AUDIT.md` is generated output, not prose.** It carries
*Generated, not transcribed — Do not edit by hand*, every number is read from an
instrument's machine-readable record (`##RESULT##` line), and the generator
exits non-zero on any failure, so **a failing suite cannot produce a document.**
To change the document, change the instrument.

**A re-run that reproduces every result does not rewrite it** (the PI's
decision of 2 December). The provenance table records the environment of the
generation that wrote the committed numbers. A fresh install may resolve a
newer patch release than the one recorded: numpy 2.5.5 against 2.5.3 on
2 December. Rewriting the document for that row alone moved its mtime past
the manifests, and `run_all.py --strict` aborted on a clean clone. So the
comparison sets aside the stamp and the four environment rows, keeps the
recorded environment, and prints this run's beside it. A changed result
rewrites the document, environment included. So does a changed generator,
because its own sha256 row is compared. The guard carries a control in both
directions and stops the generator if the control fails.

## What this suite does not establish — read first

Nothing here is a claim about the spectrum. Every assertion is a condition on
the functional or on the matching, verified in isolation.

**Measurements of the solver belong to `provenance/BUNDLE-DEFECTS-v1.md` and are
not restated here or in the generated document.** A number copied out of that
register into this one is a third copy, and a third copy is how a fabricated
quotation enters a brief.

**No project code is imported.** Each instrument builds its own visibility,
kernel and boost potential, so the suite cannot agree with the solver by
construction. Requires `numpy`, `scipy`, `sympy`.

| instrument | establishes |
|---|---|
| `c1_identity.py` | `Δ(δT+Φ_A) = (ΔC₂)′` at coefficient exactly 1; the invariant `(δT+Φ_A) − C₂′` is the Sachs–Wolfe combination and is equal in both threadings, independent of `k` and `η` |
| `c2_weight.py` | the rank-2 sector enters at `k⁻²`; its boundary pair is in `S` and `S′`, never `S″` |
| `c3_byparts.py` | the exact bulk source `W(C₀−C₁′+C₂″) − 𝒱C₁ + 2𝒱C₂′ + 𝒱̇C₂`; Annals II's printed `int_soln_damping` does not reproduce its own integral |
| `c4_rank_slot.py` | frame invariance forces `β = −α`, `γ = 0` |
| `c5_monopole.py` | `a·Δℬ₀ = ⅓k²ΔC₂` exactly, so `γ = 0` closes **only with ℬ₀ restored**. `γ = 0` is `ΔC₀ = 0`, the first frame condition, and since the ruling of 3 November the restored row is the one Paper 1's source requires, with the rank-one gravitational sign corrected; C5b and C5c assert again (2026-11-04) |
| `c6_thomson.py` | `κ′v_B` inside `C₁` **and differentiated** breaks invariance; carried as its own undifferentiated term it needs `c = α` and the reduced `v̂_B = v_B/k`. **Not a weight change** — `Wκ′ = 𝒱` is an identity, so the Thomson term is already at visibility weight; the defect is the differentiation (P1-T, 2026-10-20; measured at **T-93**/**T-94**) |
| `c9_byparts_admissibility.py` | **the condition under which the by-parts of `c6` is legitimate at all.** `(WC₁)'` splits into `W'C₁ ~ κ'²` and `WC₁' ~ κ''`, whose **sum** is the total derivative `d(𝒱v̂_B)/dη` and is therefore bounded — **not because the two cancel pointwise, which they do not**: C9a measures the largest piece at **8.0×** the sum. (102) carries `𝒱C₁'` in place of `WC₁'` — larger by **exactly κ'** — and drops `W'C₁`, destroying the bound from both sides in one operation. The **split** by-parts, gravitational half by-parted and scattering half left at `K'`, reproduces the ancestor to 1e-13 and contains no `κ''` term at all (P1-T, 2026-10-26) |
| `c10_oscillator_phase.py` | **the acceptance criterion for the acoustic step is blind to the driving it was meant to gate.** Eliminating `τ̃₁` between *Annals II* (152) and (153) returns `δT̃″ + [R'/(1+R)]δT̃' + k²c_s²δT̃ = −(k²/3)Φ_A − 𝓕` with `c_s² = 1/[3(1+R)]` exactly and the standard baryon-drag coefficient; nothing is imported to get it. On a **constant** `Φ` the boundary value `(δT̃+Φ_A)(η_*)` is a pure cosine of amplitude `Φ/3` and its phase is **zero**; on a decaying `Φ` the phase is non-zero at every `k`. So a *"tracks `cos(kr_s)` in exact phase"* criterion **accepts the undriven solution and rejects the driven one** — the step that should have caught **A-3** certifies its absence. The Einstein–de Sitter null, `Ω_r = 0` and `Φ` constant and phase exactly zero, is the control that separates a driving mechanism from a fit (P1-T, 2026-10-26) |
| `c11_kernel_partner.py` | **a by-parts taken against the kernel has three terms, not two, and the one that is easy to drop is the one that keeps the source out of the post-decoupling span.** `d(WCK)/dη = 𝒱CK + WC'K + WCK'`, whose integral is a pure boundary term; the boundary at `η₀` is **exactly zero** for `ℓ ≥ 1` because `j_ℓ(0) = 0`, and the boundary at `η_i` is bounded by `e^{−κ}(η_i)`. So `∫WC'K = −∫𝒱CK − ∫WCK'` exactly, to 5.4e-8 across `2 ≤ ℓ ≤ 600`. The Sachs–Wolfe term `𝒱CK` puts 5.5e-7 of its mass outside the visibility; the differentiated term `WC'K` puts **0.75 to 0.99** of its mass outside it — a separation of 1.4e6. Keeping `WC'K` without its `WCK'` partner therefore replaces a recombination-confined source with one that accumulates to today, and the discarded partner is 2.7 to 1.9e3 times the Sachs–Wolfe term it leaves behind. **With `Φ` constant this does not go away**, because `C₁^grav` still carries the free streaming of `δT̃`, which is why the Einstein–de Sitter null is the control that sees it. `c9`'s two-term condition is the special case in which the kernel is held fixed (P1-T, 2026-10-26) |
| `c12_sampling_bound.py` | **the rate at which a grid must sample the visibility, and the three candidate scales are one scale.** $\mathcal V=\kappa'e^{-\kappa}$ gives $\mathcal V'=(\kappa''+\kappa'^2)e^{-\kappa}$ and $e^{-\kappa}$ never vanishes, so the peak sits exactly where $\kappa''=-\kappa'^2$ — which makes the Thomson scale height $-\kappa'/\kappa''$ and the optical-depth e-fold $1/\kappa'$ **identically the same number** there, not approximately and not as a property of recombination but as the content of the stationarity condition (C12b, to 7.4e-15). The kernel is exactly band-limited by the Rayleigh expansion, so a product convolves and the two requirements **add** rather than one flooring the other: $2\pi/h\ge k_{\max}+\nu_{\mathcal V}$, with the cost of not adding them measured at 161x. The bound is not on sampling $\mathcal V$ but on **building** $\kappa$: accumulating it by trapezoid leaves $\delta\kappa=-(h^2/12)\kappa''$, so $\delta(\int\mathcal V)/\int\mathcal V=-(h\kappa'(\eta_\ast))^2/12$ and a coarse grid **lowers** the visibility. The rule $h\kappa'(\eta_\ast)\le\sqrt{12\varepsilon}$ returns $N\ge7737$ on PLANCK at one part in a thousand against `N_ETA_FLOOR = 8000`, **deriving T-58's measured constant to three per cent and closing S33** (P1-T, 2026-10-29) |
| `c7_kappa_ledger.py` | **the κ′ ledger, a review flag and not a prohibition** (T-113, S48). The integrating factor sends the gravitational source to $W$ and the in-scattered Thomson source to $\mathcal V=W\kappa'$; $W(\kappa'S)=\mathcal VS$ is exact, so a coefficient may hold κ′, and the flag is kept because every assembly that failed trips it |
| `c8_rank0_partner.py` | **where the monopole source enters.** $\tfrac k3\tau_1=-a\mathcal B_0$ is the rank-0 source and $C_0$ the rank-2 source leaking into $\ell=0$; their shifts cancel and their values need not. Under Paper 1's sign the one configuration meeting all three frame conditions carries $a\mathcal B_0$ with the sign corrected (C8h–C8k) |
| `c13_endpoint_and_late_support.py` | **the endpoint map and the late support.** A boost and its inverse return a directional temperature to round-off, so raw multipoles of two frames are not the frame comparison; the optical depth runs towards the observer, so $W'=\mathcal V$, and a late potential reaches $\int Wg$ in full and $\int\mathcal Vg$ not at all |
| `c14_photon_anisotropic_stress.py` | **the photons' anisotropic stress**: $k^2(\Phi_A+\Phi_H)=\tfrac85\mathcal H^2\Omega_\gamma\tau_2$ in the phase of (F.1), the pair's multipoles $(-1)^{\ell+1}$ times (F.1)'s with the overall sign fixed by the harmonics, and $-0.042$ near $1.6\eta_\ast$ outside the horizon on the Planck background |
| `c15_temperature_row.py` | **the temperature row of the acoustic pair**: the $1+3$ equations give $\delta T'=-\Phi_H'+\tfrac k3\tau_1$ without (153)'s $-H\Phi_A$, whose commutator term the lapse term cancels; the released `expansion_coupling=False` is the equation, not an approximation |
| `c16_thomson_rank2_weight.py` | **the Thomson in-scattering weight at every rank, in index algebra.** With the sphere moments in their pairing form, a term of the in-scattering survives only when every index of the PSTF brightness pairs with one of the phase function's two $e$-indices, so ranks other than 0 and 2 vanish at every $\ell$ and the survivors are $\tau_0+\tfrac1{10}\tau_{ab}e^ae^b$: $\bar f_2=\tfrac1{10}$ and Kaiser's $f_2=1-\bar f_2=\tfrac9{10}$, derived rather than imported. The negative control carries $\bar f_2=\tfrac9{10}$, the number printed throughout the tree, to a damping coefficient nine times too large |
| `c17_tight_coupling_transition.py` | **the tight-coupling transition, A-5, before it is built.** With c16's weight, the first-order slip and quadrupole damp the acoustic root at T-21's rate, $\tfrac89$ on the released path and $\tfrac{16}{15}$ polarised, which the full hierarchy's slow eigenvalue meets to $O(x^2)$; the quadrupole enters the stress constraint with the ruled sign and the line of sight as a fourth, frame-invariant slot |
| `c18_second_order_operator.py` | **the second-order operator's coefficients at every rank, in index algebra.** The Liouville operator's redshift and aberration act on a brightness of one rank with every PSTF component free, and the Fischer decomposition on the sphere reads each rank: the six kinematic coefficients of Paper 1's Eq. (16) at ranks 1 to 8 and in closed form, the aberration parts as Eqs. (53) and (72), and MGE99's printed $-(\ell+2)$ refused at every rank |

## Five things to read before trusting the output

**`c3_byparts.py` check C3b is *expected to fail the printed form*.** It asserts
that Annals II does **not** reproduce its own integral, so a PASS there means the
discrepancy is still present. Read cold, the output reads backwards. It prints
`DEFECT PRESENT`; `DEFECT GONE` fails the suite deliberately.

**`c4_rank_slot.py`'s residual floor is not numerical.** At `β=−α, γ=0` it sits
at `~9e-3` and is quadrature-stable under refinement. That floor **is the
Thomson term**, absent from the functional c4 tests; `c6_thomson.py` carries it
at `c = α` and the residual drops to `~3e-13`.

**`c5_monopole.py` cannot see an additive piece in `C₀`.** `ΔC₀ = 0` constrains
how `ℬ₀` *moves*, not what it *is*: it fixes the multiplicative normalisation
exactly — scale `a·ℬ₀` by `λ` and the cancellation closes only at `λ = 1` — but
any additive boost-invariant `X` with `ΔX = 0` passes for free. Since
`C₀ = ⅓k²C₂ + ⅓kτ₁`, a missing additive term of `O(k)` or lower is invisible
where the `k²` piece dominates and dominant where it does not. **Nothing in this
instrument excludes that case.**

**`c10_oscillator_phase.py`'s decaying potential is not the radiation era.** It
falls at `x = kη/√3`, so for large `k` it has decayed before the mode has
oscillated appreciably and the measured phase falls as `1/k`. In the real case
the decay is tied to equality rather than to `k` and persists through several
oscillations for modes entering well inside radiation domination. **What C10c
establishes is the mechanism and its sign — a time-dependent potential puts a
phase into the boundary value and a constant one does not — and not the
magnitude of that phase in this bundle.** C10a is analysis and needs no
construction; C10b, C10c, C10d and C10e are demonstration on this file's own
potentials.

**`c11_kernel_partner.py`'s monopole is a stand-in, and its thresholds are
measured rather than assumed.** The coefficient is an oscillation at `kc_s`
under a power-law envelope, not a solution of the hierarchy, so **C11e's late
fractions are a statement about where the two terms live in `η` and not about
the amplitude of either in this bundle.** The identity C11a asserts and the
boundaries C11b and C11c assert hold for any coefficient whatever and are
analysis, not demonstration. C11e's floor was first written at `0.80` and the
instrument failed it at `0.750`; the floor is now `0.5`, which is what the word
*majority* means, and the untunable statement is the separation of `1.4e6`
between the two terms' late fractions, which no choice of floor between them
changes.

> **This suite is a worked instance of M11a** (the method-failure series,
> renamed from `V` at T-79 to free the letter for
> `provenance/DECISIONS-v1.0.0.md`'s released visual grammar; numbers are
> unchanged, so `V11a` ≡ `M11a`)**.** Three of the four conditions
> together leave `~9e-3`; all four give `~3e-13`. **No proper subset works**, so
> a one-at-a-time ablation would have scored each of the four as a failed fix.
> The conditions were not found by ablation — they fall out jointly from one
> invariance requirement, which is what hands you the set in advance.
> `tests/test_frame_checks.py` asserts that instance rather than leaving it in
> prose: C4's floor, C5's floor and C6's gravitational-only column are checked
> to be **one number**.

## Provenance

Annals II is read from `sources/annals/cbrII.tex` and referred to by label:
`IBE-source`, `modeibe`, `source-calB`, `find_coef`, `C-B-coef`,
`int_soln_damping`, `slowdecoupling`, `slowdecoupling-ng-0`. Paper 1 is referred
to by label (`eq:B`, `eq:frame-transf`, `eq:raise`), **never by printed number** —
those differ between the two lines.

## c8 — the rank-0 partner

`c8_rank0_partner.py`, added 2026-10-21. **The gate acceptance condition (iv) depends on, in place of $\gamma$.** It scores the frame shift of the *bracket* $C_0-C_1'$ at rank zero, in exact rationals with a numeric confirmation and a control on each of three rows: $+13/6\thinspace kv$ with (89)'s printed $\alpha_2$, **$0$ exactly** with $\alpha_0$ (finding **B-16**), and $-1/3\thinspace kv$ with $a\mathcal B_0$ restored (the refuted **T-107**).

> **Why $\gamma$ could not settle it — M15.** $\gamma$ pairs $\Delta C_0$ against $k^2\Delta C_2$, and the partner is in $-C_1'$. *A gate built from one coefficient cannot see a cancellation distributed across the bracket.* Every measurement in `c5_monopole.py` stands; the pairing it scores is the wrong object.

Read with the ruling of 3 November (supplement v1.3.23, `eq:paper1-source` and `eq:frame-conditions`), the two paragraphs above hold for the rank-one gravitational source as built, $a\mathcal B_1=+k(\delta T+\Phi_A)$, and for no other. The exact conditions are slot by slot: rank zero must be invariant alone, $\Delta C_0=0$, which is what $\gamma=0$ measures. C8h to C8k, added 2026-11-04, score the four configurations from the same frame table. The zero of the $\alpha_0$ row is two errors compensating in the collapsed bracket: $\Delta C_0=+\tfrac13kv$ from the row without $a\mathcal B_0$, against the $-\tfrac13kv$ the as-built sign puts in $-C_1'$, part of the gravitational condition failing by $-2v'/k$. With Paper 1's sign no row of the partition vanishes, and the one configuration satisfying all three conditions, $a\mathcal B_0$ carried with the sign corrected, reads $+\tfrac13kv$ in it. So the partition is not the condition, M15 holds for the collapsed bracket and not for the identity, T-107 refutes the restoration alone, and `c5`'s original reading stands again.

## c10 — the criterion that certifies an absence

`c10_oscillator_phase.py`, added 2026-10-26. **The acceptance criterion carried
for the acoustic step passes only when the driving is absent.** The criterion
asks that $(\delta\tilde T+\Phi_A)(\eta_\ast)$ track $\cos(kr_s)$ in exact phase. A
driven oscillator does not track $\cos(kr_s)$; it tracks $\cos(kr_s+\varphi)$,
and that phase *is* the radiation-era driving. C10d applies the criterion at its
own tolerance to both solutions and records that it accepts the undriven one and
rejects the driven one.

> **Why this was never caught — the same shape as M15.** A gate that scores a
> quantity against the value it takes when the physics is switched off cannot
> report the physics being off. **A-3** removed the driving and the gate
> recorded a pass, because removing the driving is what the gate rewards. The
> first-peak budget puts the driving at $\Delta\varphi_1=+0.1124$, equal to the
> artefact half of the displacement, so this is not a small omission.

**The Einstein--de~Sitter null is the control.** On $K=0$ dust $\Omega_r=0$ and
$\Phi$ is constant, so the driving cannot act and the phase must be exactly
zero. Any repair that moves the peak must leave the Einstein--de~Sitter phase at
zero; that is what separates a driving mechanism from a fit.

## c11 — the third term, and the slot that keeps the source out of today

`c11_kernel_partner.py`, added 2026-10-26. **`c9`'s admissibility condition is
stated for two terms and the kernel moves too.** Taken against $K$, the product
rule has three:

$$\frac{\mathrm d}{\mathrm d\eta}[WCK]=\mathcal VCK+WC'K+WCK' .$$

Its integral is a pure boundary term, and both boundaries vanish for
$\ell\ge1$. So $\int WC'K=-\int\mathcal VCK-\int WCK'$, exactly.

| term | where its mass lives | what it is |
|---|---|---|
| $\int\mathcal VCK$ | inside the visibility, late fraction $5.5\times10^{-7}$ | the Sachs--Wolfe monopole |
| $\int WC'K$ | outside it, late fraction $0.75$ to $0.99$ | the coefficient differentiated at $e^{-\kappa}\simeq1$ |
| $\int WCK'$ | the partner that makes the first two add to zero | $2.7$ to $1.9\times10^3$ times the Sachs--Wolfe term |

> **The consequence — the generalisation of `c9`'s rule.** Every by-parts
> against $K$ must account for all three terms. Drop the $K'$ term and the
> error is a source that runs to today and a Sachs--Wolfe term carried with the
> wrong sign; replace $W$ by $\mathcal V$ in the $WC'$ term and the error is a
> rate inside an amplitude, which is `c9`. The two-term condition is the
> special case in which the kernel is held fixed.

**C11g is why the Einstein--de~Sitter null sees this.** With $\Phi$ constant the
late accumulation is unchanged to $1.3\times10^{-13}$, because
$C_1^{\rm grav}=-(\delta\tilde T+\Phi_A)$ still carries the free streaming of
$\delta\tilde T$. A null failure on Einstein--de~Sitter therefore localises the
defect to the slot bookkeeping and not to the by-parts.

## `c6` said this on 2026-10-20 and I did not read it

`c6_thomson.py`'s row above already states the finding: *"Not a weight change —
`Wκ′ = 𝒱` is an identity, so the Thomson term is already at visibility weight;
the defect is the differentiation."* **That is the conclusion the whole of
25 October was spent re-deriving.** `c9` adds what `c6` does not — the
cancellation, the factor of exactly `κ′`, and the split assembly as a
constructive repair — but the direction was in this file for five days.

**The rule this breaks is §3c, applied to my own tree**: a finding is not a
finding until someone has looked at the thing it names, and that includes
looking at the instrument one wrote oneself before deriving its content again.

## Three registries run over this directory and none of them is updated by a commit

**Found 2026-10-26, and it is the same rule again.** Adding an instrument to
`tests/frame/` wires it into nothing. Three separate hand-maintained lists
enumerate this directory, and on the morning of 26 October they held three
different suites:

| registry | owner | held | consequence of the gap |
|---|---|---|---|
| `run_all.py` | P1-T | `c1`–`c9` | `c10` did not run under the suite entry point |
| `gen_theory_audit.py` | P1-T | `c1`–`c8` | **`docs/THEORY-AUDIT.md` carried no by-parts admissibility result at all**, five days after `c9` landed |
| `tests/test_frame_checks.py` | P1-B | `c1`–`c7` | **neither `c8` nor `c9` is gated by the bundle's own harness**; both pass `run_all.py` and nothing else |

The first two are globs over this directory now, P1-B's repair of 2026-10-26, so
all fifteen are carried and the sixteenth is carried the day it lands. **The third
became a glob on the afternoon of 2026-10-27** (`33c1c7f`, finding T-155):
`tests/test_frame_checks.py` discovers `c*.py` here and sorts them by number,
so the bundle's harness has gated every instrument in this directory since
then, `c12` included from the day it landed. Before that repair the rank-0
control, the by-parts admissibility condition, the oscillator-phase gate and
the kernel-partner identity were documented and reproducible but not *gated*.
**This paragraph and the supplement's account of the harness went on saying
so for a week after it stopped being true**; both were corrected on
2026-11-03, against `pytest --collect-only`, which lists all twelve.

**An instrument that is committed but not registered is a file, not a gate.**

## c12 — the control that the first design could not have failed

`c12_sampling_bound.py`, added 2026-10-29. **The first `c12` was withdrawn on
2026-10-28 for laying its grid over the very window it meant to undersample**,
so it could never violate its own bound and three of its five checks tested
nothing. The replacement carries C12g and C12h: the bound evaluated at a grid
chosen *from it* to fail, against one chosen to meet it — 1.57e-02 against
6.25e-05, a separation of 252x across the bound. Without both, the instrument
is decoration.

**Two further choices are controls rather than conveniences.** The history
carries a closed-form optical depth, so that $\int\mathcal V\mathrm{d}\eta$
is scored against an exact reference and not against another quadrature. And a
windowed numerical transform was tried for the band-limit check and discarded,
because it measures the window rather than the kernel.

> **What a convergence study cannot see.** D39 refined the line-of-sight grid
> with `RecombinationHistory`'s own grid held fixed throughout. If the
> construction bias above is present it is in every row of that sweep equally,
> *including the extrapolated continuum limit the 0.93 per cent is measured
> against*. An error frozen into a grid that is never refined does not appear
> in a refinement study of a different grid. That is put to P1-B rather than
> asserted here, because whether the bundle carries it is a run.

## c13 — the endpoint map and the late support

`c13_endpoint_and_late_support.py`, added 2026-11-11. The three synthetic
controls of the supplement's section *Line-of-sight assembly and repository
conformity*, which until Supplement v1.4.3 were cited to scripts that were
never in this tree. Every history is built in the file and every reference
value is a closed form: the opacity ledger, where $WC_1^{\rm T}=-\mathcal V
\hat v_B$ is an identity and $\mathcal VC_1^{\rm T}$ counts the rate twice
and is not a rescaling of it; the endpoint map, where a boost and its inverse
return a directional temperature to round-off and the untransformed dipole and
quadrupole differ by what the generator $(1-\mu^2)\partial_\mu T-\mu T$
predicts, $\beta(-1+\tfrac45c_2)$ and $\tfrac23\beta^2+\tfrac97\beta c_3$;
and the late support, where the optical depth is integrated towards the
observer so that $W'=\mathcal V$, and a potential that moves after the rate
has vanished reaches $\int Wg$ in full and $\int\mathcal Vg$ not at all.
The control that makes the last a statement about support moves the same step
inside the scattering window, where $\mathcal V$ does see it.

## c14 — the photons' anisotropic stress

`c14_photon_anisotropic_stress.py`, added 2026-11-11. The constraint with
which the radiation-era construction closes $\Phi_A$, derived from the $1+3$
relations alone: *Annals II*'s potentials, $E_{ab}\mp\tfrac12\pi_{ab}$, give
$\pi_{ab}=-\mathrm D_{\langle a}\mathrm D_{b\rangle}(\Phi_A+\Phi_H)$; MGE99's
brightness moments give $\pi_{ab}=\tfrac8{15}\rho_\gamma\tau_{ab}$; and Paper 1's
mode rule, with *Annals I*'s harmonic normalisation, gives
$k^2(\Phi_A+\Phi_H)=\tfrac85\mathcal H^2\Omega_\gamma\tau_2$ in the phase of
(F.1), whose monopole is $-\delta T$. **The sign belongs to the phase**: a
hierarchy in the other phase reverses $\tau_2$ and the sign with it, and that
pairing is the negative control. The phase-free check is the size outside the
horizon after decoupling, where $(\Phi_A+\Phi_H)/\Phi_A$ is negative: the
matter-era closed form peaks at $-\tfrac4{15}\Omega_\gamma(\eta_\ast)$ at
$\sqrt2\eta_\ast$, and on the Planck background the integration gives $-0.042$
near $1.6\eta_\ast$.

**The overall sign is fixed, not chosen** (added 2026-11-19). *Annals II*
puts the acoustic pair on *Annals I*'s harmonics: beside
$\tau_a=\tau_1Q_a$ and $\mathrm D_a\ln T=(k/a)\delta T\thinspace Q_a$ it uses
$\mathrm D^bQ_{ab}=-\tfrac23(ak)^{-1}(-k^2+3K)Q_a$, which holds for
$Q_a=-(a/k)\mathrm D_aQ$ and fails for its negative. The dipole is therefore
one object in the pair and in (F.1), and with the sources of ranks zero and
one the pair's multipoles are $(-1)^{\ell+1}$ times those of (F.1). The other
overall sign, $(-1)^\ell$, keeps the relative phase and maps the free rows,
and it fails on the sources; that is the negative control. It matters the
first time a quadrupole leaves a continuation for the stress constraint.

## c15 — the temperature row of the acoustic pair

*Annals II* reaches its oscillator (154) from the pair (152)–(153) by
"ignoring the expansion coupled term (i.e. the small scale approximation)",
the $-H\Phi_A$ of (153). **The $1+3$ equations do not carry that term.** Its
(147), $(\tilde{\mathrm D}_a\ln T)\dot{}+H(\tilde{\mathrm D}_a\ln T+\tilde A_a)
+\tfrac13\tilde{\mathrm D}_a\tilde\Theta=-\tfrac13\mathrm D_a(\mathrm D_c\tilde\tau^c)$,
is the photons' energy equation carried through the commutator of $u^a\nabla_a$
with $\mathrm D_a$; the $H\tilde A_a$ in it is the commutator's, and it is right.
Its (149) writes $\tfrac13\tilde{\mathrm D}_a\tilde\Theta$ as
$\mathrm D_a\dot\Phi_H$. In the shear-free frame the $(0\alpha)$ constraint,
$\tfrac23\mathrm D_a\Theta=q_a$, and the $E_{ab}$ equation with *Annals II*'s
potentials, $\mathrm D_{\langle a}\mathrm D_{b\rangle}(\dot\Phi_H-H\Phi_A)
=\tfrac12\mathrm D_{\langle a}q_{b\rangle}$, give
$\tfrac13\mathrm D_a\Theta=\mathrm D_a(\dot\Phi_H-H\Phi_A)$. Its lapse term
cancels the commutator's, and the row is $\delta T'=-\Phi_H'+\tfrac k3\tau_1$.

C15a checks the harmonic rules the algebra uses on a plane wave; C15b derives
(147); C15c the expansion gradient; C15d the row, with two negative controls
(149's form returns the printed (153), and dropping the commutator returns
$+H\Phi_A$). C15e is the antecedent's own limit: outside the horizon the
adiabatic $\delta T$ that (180)–(181) start from is constant under the row
and drifts as $-2\Phi_A\ln\eta$ under the printed one. C15f is a comparator,
not the derivation: the perturbed metric's normal observers give
$\tfrac13\delta\Theta=-H\psi-\dot\phi$, which is C15c under $\psi=\Phi_A$,
$\phi=-\Phi_H$. The released solver's `expansion_coupling=False` is therefore
the $1+3$ equation and not an approximation.

## c16 — the in-scattering weight at every rank

`c16_thomson_rank2_weight.py`, derived by a scheduled run on 2026-11-26 and
landed the same day. A-5 lifts $\bar f_2=0$ in Paper 1's Eq. (38), so the
release that builds it must supply $\bar f_2$, and the tree carried Kaiser's
$f_2$ only as a quotation. Both are $\ell$-weights, and §3b of the project's
rules settles an $\ell$-weight in index algebra or not at all. The sphere
moments are checked against their pairing form; the PSTF bases are built as
the kernel of the trace map, not from a quoted formula; and the in-scattering
of every PSTF tensor of ranks 1 and 3 to 6 vanishes, as the counting argument
says it must at every rank. The two survivors give $\bar f_2=\tfrac1{10}$
and $f_2=1-\bar f_2$, so *Annals II*'s printed $\tfrac45$ is $\bar f_2=0$:
approximation A-5 written into the envelope. The polarised
$\bar f_2=\tfrac14$ needs the polarisation hierarchy's tight-coupling
closure, which this file does not derive and names as imported.

## c17 — the tight-coupling transition

`c17_tight_coupling_transition.py`, added 2026-11-26, before any part of A-5
is built. Supplement v1.5.1 registers the construction (`sec:a5-construction`)
and this instrument checks it from Paper 1's collision term,
$C[\tau]\simeq\sigma_{\rm T}n_e(\bar f_1e^av^B_a+\bar f_2e^ae^b\tau_{ab}-\tau)$,
and the $1+3$ hierarchy alone.

C17a confirms c16 on a test field: random PSTF tensors integrated by
quadrature, a representation and so confirmatory under §3b. The monopole
comes back whole, the dipole and the octupole not at all, and the quadrupole
at one tenth, and the Doppler term carries $\bar f_1=1$. The quadrupole therefore scatters out at $\tfrac9{10}\kappa'$,
and the $f_2$ of *Annals II*'s (169) is $1-\bar f_2$. The polarised
$\tfrac34$ is a comparator here, read from Ma & Bertschinger's E-mode moments
held at their tight-coupling values; Paper 1 computes no polarisation, and
the released path does not carry it.

C17b puts Thomson's term into the rows of (F.1) and into the solver's, which
carries them multiplied by $(-1)^{\ell+1}$. The map survives with the baryon
velocity one object in both phases, as the dipole is, and $(-1)^\ell$ now
fails at the Thomson dipole as well as at the sources. C17c expands to first
order in $1/\kappa'$ in the phase of (F.1), whose monopole is
$\tau_0=-\delta T$: the slip
$v_b-\tau_1=-R(k\tau_0+\mathcal H\tau_1)/[(1+R)\kappa']$ and the quadrupole
$\tau_2=\tfrac{10}9(k/\kappa')\tau_1$.

C17d is the reason A-5 can drop the diffusion factor. The first-order system
damps its acoustic root at
$\Gamma=k^2[R^2/(1+R)+\tfrac45(1-\bar f_2)^{-1}]/[6(1+R)\kappa']$, which is
T-21's integrand: $\tfrac45$, $\tfrac89$ and $\tfrac{16}{15}$ at
$\bar f_2=0$, $\tfrac1{10}$ and $\tfrac14$. The full hierarchy with constant
coefficients and $\ell_{\max}=40$ has a slow eigenvalue that meets $\Gamma$ to
$O(x^2)$ in $x=k/\kappa'$ for all three, $2\times10^{-5}$ at $x=0.01$. A
hand-over from the pair errs in the slow amplitude by $O(x^2)$ when the slip
and quadrupole are left at zero and by $O(x^4)$ when they are set at first
order, $2.3\times10^{-6}$ and $3.9\times10^{-10}$ at $x=0.01$. The hierarchy
diffuses the photons itself, and a factor on top would count the diffusion
twice.

C17e carries the tight-coupling quadrupole into the stress constraint, the
first place the ruled sign bites before decoupling:
$k^2(\Phi_A+\Phi_H)=\tfrac{16}9\mathcal H^2\Omega_\gamma(k/\kappa')\tau_1$,
the same in either phase with its own constraint, and reversed when a phase
is paired with the other's (the negative control). Outside the horizon in the
radiation era the ratio is $-\tfrac89\Omega_\gamma/(\eta\kappa')$, negative
as after decoupling.

C17f is the line of sight. The matching rows, which are index algebra, give a rank-two forcing the
kernel
$j_\ell/3+j_\ell''$ beside the rank-zero $j_\ell$, and a plane-wave projection
confirms it, so the in-scattered quadrupole is a fourth slot,
$\mathcal V\bar f_2\tau_2(K/3+K''/k^2)$, carried at $\mathcal V$ on the
undifferentiated $\tau_2$. Through the supplement's dictionary,
`eq:theta-dictionary`, $\tau_2=-\tfrac{15}2\mathcal L^{\rm ext}_2$, so the
slot is $-\tfrac14\mathcal V\mathcal L^{\rm ext}_2(j_\ell+3j_\ell'')$, the
standard form at the Sachs–Wolfe slot's sign: a confirmation that imports the
comparators' Legendre normalisation, and a first-order one, as the dictionary
is. GDE99 (37) leaves the quadrupole
unmoved by a boost at first order, so the slot and the slip are
frame-invariant; an exact Lorentz transformation of a test brightness
confirms it, moving the dipole by the boost and the quadrupole only at
second order.

## c18 — the second-order operator's coefficients

`c18_second_order_operator.py`, added 2026-12-15 with supplement v1.6.2,
where `sec:v160-construction` registers it as gate (n), before any of v1.6.0
is built. v1.6.0 puts back the kinematic couplings of Paper 1's Eq. (16), and
their coefficients are $\ell$-weights, so §3b settles them in index algebra.
The tool is the Fischer decomposition: a PSTF tensor of rank $n$ contracted
with $e^{A_n}$ is a harmonic polynomial of degree $n$, and a function on the
sphere has one harmonic piece of each degree, read by the Laplacian alone.
C18a checks that projection at every degree it uses. C18b applies the
redshift and the aberration of Paper 1's Eq. (20) to every one of the $2n+1$
components of a brightness of rank $n$ and every component of the acceleration,
the shear and the vorticity, so by linearity to the general tensor, off any
axis. C18c reads each coefficient against a structure built from its own
contraction, and checks the parity zeros. C18d gives the same coefficients in
closed form in a symbolic rank, from the Laplacian chains C18b verifies, and
C18e compares them with Table I, Eq. (16), Eqs. (53) and (72) and the
brackets of Eq. (22) at large $\ell$. The negative control is MGE99's printed rank-lowering
shear coefficient, $-(\ell+2)$, refused at every rank.
