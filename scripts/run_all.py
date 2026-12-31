#!/usr/bin/env python3
"""Reproduce the active outputs of this bundle.

    python scripts/run_all.py --strict     # release route: fail on any drift
    python scripts/run_all.py --rerun      # development route: regenerate freely

`--strict` regenerates every output, figure and table, then verifies the SHA-256
manifests and the generated conventions copy, and fails if anything differs from
what was recorded. It is the route a release candidate must pass.

`--rerun` does the same work without the drift gate, and rewrites the manifests
afterwards.

**Pre-release.** The reconstruction stages are registered below and are reported
as pending until they exist. The harness is deliberately complete before the
physics, so that the first figure generated is already under manifest and already
has a caption that names its script.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

#: Released figures, in build order: the recursion first, then convergence, then
#: everything that depends on a trusted solution. (label, path from the root).
#: Pending entries are reported, not skipped silently — a missing stage must be
#: visible. The specification for the set is captions/FIGURE-PLAN-v1.0.0.md.
STAGES: list[tuple[str, str]] = [
    ("F1  Appendix F match", "scripts/figure_f1_appendix_f.py"),
    ("F2  truncation convergence, both frames", "scripts/figure_f2_truncation.py"),
    ("F3  angular power spectrum, both routes", "scripts/figure_f3_angular_spectrum.py"),
    ("F4  real-space angular correlation", "scripts/figure_f4_correlation.py"),
    ("F5  source decomposition, two frames", "scripts/figure_f5_sources.py"),
    ("F6  impact of the approximations", "scripts/figure_f6_approximations.py"),
    ("F7  frame specialisation", "scripts/figure_f7_frames.py"),
    ("F8  coupling schematic", "scripts/figure_f8_schematic.py"),
    # **F9 is split, and the split is the point.** The computation is 45 minutes
    # --- 1433 modes in two frames --- and lands in outputs/f9-acoustic-spectrum.csv,
    # which is committed. The harness redraws the figure from that CSV in
    # seconds, so it verifies that the recorded data still produces the shipped
    # picture without re-deriving it. The same architecture the PI set for the
    # CAMB and CLASS comparison: recorded in the bundle, reproducible on
    # demand, not run by default.
    ("F9  angular spectrum with the acoustic peaks",
     "scripts/figure_f9_acoustic_spectrum.py --replot"),
    # **F10 is split for F9's reason and carries F9's guard.** The
    # accumulation is four minutes of quadrature across three backgrounds and
    # two frames; it lands in outputs/f10-formation-surface.csv, which is
    # committed, and the harness redraws from it. The CSV is stamped with a
    # digest of the code that made it and `--replot` refuses to redraw numbers
    # this tree did not compute, so T-54's failure mode --- a cache that
    # cannot say WHO made this, printing CLEAN over a stale figure --- cannot
    # repeat here.
    ("F10 formation surface: when the spectrum is laid down",
     "scripts/figure_f10_formation_surface.py --replot"),
    # **F11 is F10 with the radiation era solved, v1.4.0's lead figure.** Split
    # as F10 is and under the same guard: the accumulation on the solved
    # potential is the better part of an hour, lands in
    # outputs/f11-formation-surface.csv, which is committed, and the harness
    # redraws from it.
    ("F11 formation surface with the radiation era",
     "scripts/figure_f10_formation_surface.py --radiation-era --replot"),
    # **F12 is v1.6.0's principal figure**: the spectrum, lensed and unlensed,
    # with its frame inset; what is recovered; the change lensing makes; the
    # sky; the deflection's two halves. It draws D52's stamped record, refused
    # if D52's stamp is not this tree's, and fails on any label that touches a
    # line (its furniture check).
    ("F12 v1.6.0's principal figure",
     "scripts/figure_f12_principal_figure.py"),
    # F13 is v1.7.0's figure: on each background the whole-sky remapping's change
    # less Eq. (78)'s closed form, with l sigma = 1 marked and cosmic variance
    # shaded. It draws D52's three records, each refused if its stamp is not
    # this tree's.
    ("F13 v1.7.0's finite map against its closed form",
     "scripts/figure_f13_closed_form.py"),
    # F14 is the TT feature ledger's figure, redrawn each release from D61's record (the
    # current spectrum with its features, each release over its predecessor); refused when
    # D61's stamp is not this tree's or its inputs have moved since it read them.
    ("F14 the temperature spectrum's features, release by release",
     "scripts/figure_f14_the_tt_features.py"),
]

#: Deferred to v1.1.0. A control is not evidence, so the diagnostics here are
#: not released figures; **scoped out of v1.0.0 by decision S45** (carried as `S-b` until T-87), accepted by
#: the PI 2026-10-09. A deferred artefact is still reported as pending, so it
#: cannot be forgotten; it just does not block the release it was deferred out
#: of.
#:
#: **F5 is the one entry here that S45 did not put here** — it is marked
#: *acceptance* in the figure plan, as F3 and F4 are, and acceptance figures
#: were what S45 kept. It moves by **decision S20**, and the reason is worth
#: carrying at the call site rather than only in the record: F5 and F7 are one
#: piece of machinery. Both need the frame specialisation made numerical, and
#: `"newtonian"` and `"cdm"` are today labels on `PerturbationHistory` that
#: nothing reads. What F5 would show numerically — that the decomposition is
#: frame-dependent while the total is not — **criterion 2 already establishes
#: symbolically**, as an exact identity in $\varepsilon$ rather than to a
#: tolerance: see `functions.frames.roundtrip_residual`. Deferring F5 therefore
#: removes a picture of the claim and not the claim, and `README.md` and the
#: release notes say so in those words.
#: Where each deferred artefact actually lands, and on whose decision. **A
#: single frozenset was wrong once S21 and S23 split the destinations**: the
#: harness went on printing "deferred to v1.1.0" for F2, F5 and F7 after they
#: had been moved to v1.2.0, which is the same class of staleness as a status
#: block nobody updates. The version is data now, so the message cannot drift
#: from the decision.
DEFERRED: dict[str, tuple[str, str]] = {
    # S45 (carried as `S-b` until T-87): diagnostic and cross-check
    # artefacts, not acceptance ones.
    # F6 and F8 were here and landed in v1.1.0; they are removed rather
    # than left with a stale version, which is T-16's lesson about labels.
    # **RETARGETED to v1.5.0, 2026-10-15 --- finding T-47.** Both were deferred
    # *to v1.1.0*, and v1.1.0 was tagged on 2026-10-12 without them, so for
    # three days the harness printed a deferral to a release that had already
    # happened. The dict below made the message *accurate*; nothing made it
    # *current*. `_released_versions` now closes that, which is the difference
    # between fixing an instance and closing a class.
    #
    # **D4 was here and is DISCHARGED**, written 2026-10-17. It had been
    # deferred three times --- to v1.1.0, then to v1.5.0 under T-47 --- on the
    # reasoning that the antecedent's "there is no monopole temperature
    # anisotropy in the CGI approach" is a one-line claim with little room for
    # error. **The deferral is what cost us eleven days.** D4 measures which
    # rank carries C_l, and under the weight every released caller was silently
    # taking, the rank-0 monopole sector was 0.002% of the spectrum and the
    # rank-1 dipole was 100.5% of it. Finding **T-57** is what D4 would have
    # reported the first time it ran.
    #
    # The lesson is not "defer less". It is that a diagnostic deferred because
    # its STATED question looks safe can be the only instrument pointed at a
    # different question entirely, and nothing in the deferral records what
    # else it would have measured.
    # **D3 was here and is DISCHARGED**, 2026-11-26 (S45). It had been deferred
    # since v1.0.0 --- to v1.1.0, then to v1.5.0 under T-47 --- as "the source
    # terms (177)-(179) plotted directly against k". D4's lesson above is that
    # a deferral must say what else it would have measured, so the four things
    # D3 would have measured are written down with where each is measured now:
    #   * its stated question, the sources against k, linear in each mode:
    #     D42, for the line of sight the bundle releases;
    #   * the antecedent's printed Newtonian split, (177)-(179): criterion 5b's
    #     column, (102) against (177)-(179) mode by mode at every release; F5
    #     (in ranks) and D44 measure the split's frame dependence;
    #   * (178)'s kappa'' v_B: D16, where it is 94 to 98% of (102)'s Newtonian
    #     integrand at k <= 60;
    #   * the damping envelope (177)-(179) carry, D(eta_0, k) and
    #     exp[-(k/k_D)^2]: from v1.5.1, T-21's k_D at R(eta), the envelope the
    #     hierarchy is scored against.
    # **F11 was here and is DISCHARGED**, drawn 2026-11-18: the PI's figure
    # plan for v1.4.0 (2026-11-04), F10 with the radiation era solved, is in
    # STAGES above. It is removed rather than left with a stale target, as F6
    # and F8 were; the deferral held v1.4.0 until it was done.
    # **T-51 was here and is DISCHARGED**, fixed 2026-10-16 within hours
    # of being registered. It is removed rather than left with a stale
    # target --- which is the same rule F6 and F8 were removed under, and
    # the one T-47 exists to enforce. The mechanism worked: a defect
    # promised to a release was carried as data, and `check_deferrals`
    # would have refused v1.3.0 had it not been done.
    # S21 then S23 deferred F2, F5 and F7, twice for reasons that turned out
    # wrong. **All three landed 2026-10-14** and are removed rather than left
    # with a stale deferral, as F6 and F8 were. What actually blocked F5 was the
    # rank-two sign, settled as **B-13**, and the decomposition it is drawn in
    # --- ranks, not the Newtonian three-way split of 7.1.1 --- which was the
    # PI's call the same day. F2 and F7 followed it.
}

DEFERRED_TO_V1_1 = frozenset(DEFERRED)

DIAGNOSTICS: list[tuple[str, str]] = [
    ("D0  criterion 5 ell range, and B-3", "scripts/derive_ell_range.py"),
    ("D1  relative-sign control", "scripts/diagnostic_d1_sign_control.py"),
    ("D2  round-trip residual (a number)", "scripts/diagnostic_d2_roundtrip.py"),
    ("D4  no monopole in the CGI approach", "scripts/diagnostic_d4_monopole.py"),
    ("D5  criterion 5a: the Sachs-Wolfe limit", "scripts/diagnostic_d5_sachs_wolfe.py"),
    # D6 writes provenance/FRAME-INVARIANCE-MEASUREMENT-v1.md, whose prose is
    # computed from its own table. It runs here so the record cannot fall out
    # of step with the code -- the same reason EMISSIONS exists.
    ("D6  (102) in two frames: the F5 measurement", "scripts/measure_frame_invariance.py"),
    # D7 measures how far the CDM frame is from the **total-energy** frame it
    # was identified with. Finding T-29; the amendment is S8a. Both halves of
    # this label said "CDM" until 2026-10-14 -- blanket-rename damage, the same
    # class as the one that inverted D7's own subject line. Finding T-33.
    ("D7  the CDM frame against the total-energy frame",
     "scripts/diagnostic_d7_frame_identification.py"),
    # D8 is **criterion 5b's gate**, decision S4c. It is in the harness and the
    # CAMB/CLASS comparison is not, and that is the whole point of moving the
    # tolerance onto the bundle's own pipeline: a gate that needs two external
    # codes and fifteen minutes cannot run on every release route, and one that
    # compares (102) with (177)-(179) over three backgrounds runs in half a
    # minute. scripts/compare_criterion_5b.py stays out, deliberately, and
    # reports the external context on demand.
    ("D8  criterion 5b's gate: (102) against (177)-(179)",
     "scripts/diagnostic_d8_criterion_5b_gate.py"),
    # D9 is the check **the antecedent prints and this bundle never ran**:
    # l_j = |r_theta/r_s| j pi, with both sides computable here and no external
    # code needed. It disagrees by a factor of 2.0--2.8 --- finding T-51 ---
    # and it reports rather than fails, because the fix is v1.3.0's and the
    # deferral above is what refuses to let it be forgotten. **A diagnostic
    # that fails every development run is a diagnostic people stop reading.**
    ("D9  the acoustic scale against the paper's own formula",
     "scripts/diagnostic_d9_acoustic_scale.py"),
    # **D10 scopes A-3 and deliberately does not measure it.** The released
    # driving freezes Phi below the recombination grid's first point, while
    # every mode has started far earlier since T-51, so the oscillator crosses
    # the radiation era on a potential that does not decay. D10 reports which
    # modes have a radiation era to see and how much Phi the frozen form omits
    # --- 0.13% at k=10 and 105% at k=600 on PLANCK_MODEL --- and stops there,
    # because the acoustic grid carries 3 to 26 points below equality and a
    # splice on three points is a step in Phi-prime, not physics. Finding T-64.
    ("D10 what A-3 costs: the potential that does not decay",
     "scripts/diagnostic_d10_radiation_driving.py"),
    # **D11, D12 and D13 are the frame-gap localisation**, and they were
    # outside the harness until **T-87** found that their `diagnostics/` files
    # had no generator -- they printed to stdout and the committed artefacts
    # were hand-captured console redirects, hashed into two manifests as if
    # they regenerated. Each now writes its own file and each runs here, which
    # is the only thing that makes a number in `BUNDLE-DEFECTS-v1.md` checkable
    # by re-running rather than by trusting a transcription. That is the whole
    # argument of **M5a**, applied to this bundle's own evidence.
    ("D11 the two driving terms of the l=0 equation",
     "scripts/diagnostic_d11_monopole_driving.py"),
    ("D12 v_B + sigma differenced between the frames, before projection",
     "scripts/diagnostic_d12_vb_plus_sigma.py"),
    ("D13 the by-parts identity, direct against by-parts, in both frames",
     "scripts/diagnostic_d13_byparts_2x2.py"),
    # D14 measures the B-slot repair over its full 2^4 control lattice, which
    # is M11a as a method rather than a maxim: T-77 is the instance where two
    # defects that fix the gap only together scored as two failed fixes one at
    # a time. Three of D14's four controls score as failures alone.
    ("D14 the B-slot repair, over the control lattice",
     "scripts/diagnostic_d14_slot_repair.py"),
    # **D16 is the column M11b demands, for the term that dominates (102).**
    # It measures and changes nothing: one term is 93-97% of the Newtonian
    # integrand and 1.8e5 times the physical Doppler source it stands for, and
    # the share is WEIGHT-INDEPENDENT, so A-2 cannot reach it. Finding T-94.
    # D15 is the diagnostic F9 under the withdrawn T-88 variant and is not a
    # harness entry: it is a 45-minute run and `figure_f9 --b-slot-repair`
    # produces it on demand.
    ("D16 the kappa-squared in (102)'s integrand",
     "scripts/diagnostic_d16_kappa_squared.py"),
    # D17 evaluates P1-T's boxed integrating-factor form of the line-of-sight
    # solution beside the released (102), in both frames. It is the discriminator
    # for where the frame gap enters: a W-form that is frame-invariant where
    # (102) is not puts the gap in the assembly, and a W-form that carries it too
    # says the assembly is not the site. It reads O(1) in both columns and is
    # held INCONCLUSIVE --- the rank-0 row needs P1-T's rank-0 PSTF reduction
    # constant and the CDM column needs S_2, both referred to P1-T. It is registered so that an instrument in the
    # tree cannot drift away from the harness that is supposed to run it.
    ("D17 P1-T's W-form against the released (102)",
     "scripts/diagnostic_d17_w_form.py"),
    # D18 is P1-T's section 6 item 1: their kappa' ledger applied to the
    # arrays this bundle actually builds, rather than to c7's fixtures. The
    # split of each coefficient into its kappa'-free and kappa'-carrying parts
    # is EXACT -- every coefficient is affine in kappa' -- and the diagnostic
    # verifies that affineness at lambda=2 before reporting, so a construction
    # that stopped being affine would void the split rather than be reported
    # wrongly. Finding T-101.
    ("D18 the kappa' ledger against the released assembly",
     "scripts/diagnostic_d18_released_kappa_ledger.py"),
    # D19 measures the ell=0 row on the live coefficients, read with the
    # table of 3 November: the frame shift of C_0 is 5/2 as printed, 1/3 with
    # alpha_0 alone, and 0 with a B_0 beside it -- under the antecedent's
    # matching (T-105, refuted by T-107 and kept regenerable, D14's reason) and
    # under Paper 1's source, the released row. Restated 2026-11-19: it had
    # asserted 0 for "corrected", which meant both corrections on 21 October.
    ("D19 the ell=0 row control, measured on the live coefficients",
     "scripts/diagnostic_d19_monopole_row.py"),
    # D20 is T-108's measurement and T-109's evidence: what the two h defects
    # in the scattering rate are worth, scored against z_* = 1088.5 from the
    # matched external codes -- an EXTERNAL gate, which is M14's requirement
    # after T-107 passed four difference-based conditions and was still wrong.
    ("D20 what the two h defects in the scattering rate are worth",
     "scripts/diagnostic_d20_recombination_h.py"),
    # D21 is the Sachs-Wolfe scalar on the LIVE coefficients -- c1_identity.py
    # has verified it against fixtures since v1.0.0 and it had never been
    # pointed at the production path. It tests dT, Phi_A and C_2' and NOTHING
    # else: no C_0, no C_1', no dipole (T-113). Stage 4(a) of the staged plan,
    # and 4(a) alone is insufficient -- 4(b) is the complete transfer against
    # the SW transfer, which has never been run.
    ("D21 the Sachs-Wolfe scalar, on the live coefficients",
     "scripts/diagnostic_d21_sachs_wolfe_scalar.py"),
    # D22 is Stage 3's gate and the first instrument pointed at TRANSPORT
    # rather than at coefficients. The identity closes to 1e-5..1e-7 with a
    # consistent derivative and fails at 0.4-65% with the one the bundle
    # supplies from (106)/(107) -- both right separately, and they cannot be
    # used together. Finding T-114. c3_byparts.py cannot see this: on fixtures
    # the derivative is consistent by construction.
    ("D22 the transport identity on live histories",
     "scripts/diagnostic_d22_identity_live.py"),
    # D23 is Stage 4(b) -- the complete transfer against the Sachs-Wolfe
    # transfer as k -> 0, which the D21 comment above records as never run.
    # The limit EXISTS and is ell-independent, which excludes every projection
    # defect at once, and it is 9.4e3 (Newtonian) / -1.10 (CDM) rather than 1.
    # The CDM boundary tends to -0.9999: Sachs-Wolfe with the sign reversed.
    # Finding T-117. The reference is built twice and the two agree to 3e-08,
    # so nothing in the ratio is a convention.
    ("D23 Stage 4(b): the transfer against Sachs-Wolfe as k -> 0",
     "scripts/diagnostic_d23_superhorizon_transfer.py"),
    # D24 is the Phi' sweep: whether the driving channel is DEAD, DROWNED or
    # merely UNFED, which are three different repairs. It scales
    # (Phi_A' - Phi_H') and nothing else -- scaling C_1' whole would conflate
    # driving with Doppler, which is M15's class inside a coefficient -- and
    # it reports ell_peak, a spectrum-level quantity, so M16 is satisfied by
    # construction. L1-L4 gate the output: with no arguments it runs the
    # two-point test, lambda in {0, 1}, at both kappa'' settings.
    ("D24 the Phi' sweep: dead, drowned, or unfed",
     "scripts/diagnostic_d24_phi_prime_sweep.py"),
    # D25 is Coordination's \S7: where in k each low-ell C_ell actually comes
    # from. It closes the gap between a k -> 0 result and an ell-space claim,
    # which P1-T and P1-B had both written as a caveat rather than measured.
    # Verdict: the k <= 0.1 window where T-117's limit holds supplies at most
    # 0.64% of any C_ell measured, so T-117 is NOT the plateau; and median k
    # runs 1.5-4.2x above ell/r_theta, which is small scales leaking down.
    # Finding T-122.
    ("D25 the k-decomposition of the low-ell spectrum",
     "scripts/diagnostic_d25_k_decomposition.py"),
    # D26 is the control lattice screened on G-b (median contributing k), the
    # cheap gate, so that the expensive one is spent only on what survives.
    # **It is registered despite being a screen rather than a result**, for
    # D14's reason: a lattice that cannot be regenerated cannot be checked,
    # and this one carries the seven bulk-source controls that
    # BULK_SOURCE_CONTROLS made reachable from the spectrum at all.
    ("D26 the bulk-source lattice, screened on G-b",
     "scripts/diagnostic_d26_bulk_source_lattice.py"),
    # D27 is gate G-a: ell_peak / ell_A against 0.757, the spectrum-level
    # quantity M16 requires. **It scored a pre-registered prediction and the
    # prediction FAILED** --- [0.55, 0.80] predicted, 0.0073 measured --- and
    # it is in the harness so that the failure stays reproducible rather than
    # becoming a remembered one.
    ("D27 gate G-a: the peak position against ell_A",
     "scripts/diagnostic_d27_gate_a.py"),
    # D28 is the restoration crosses: the configurations that survived D26,
    # run at RELEASED kappa'' rather than with the knob. Cross B is the first
    # peak this bundle has produced without a knob (0.8691 in CDM) and it is
    # ALSO the row that refuses adoption, because the Newtonian frame reads
    # 0.2770 and ell >= 2 is frame-invariant at first order.
    ("D28 the restoration crosses, at released kappa''",
     "scripts/diagnostic_d28_restoration_cross.py"),
    # D29 is B-17's identity itself, at released kappa'', and it is the first
    # instrument to implement it: `slot_weight_split` was taken for the
    # control for discrepancy (i) by both streams and is a different claim
    # (T-125). Checkpointed row-at-a-time --- T-127, four long runs lost to
    # container restarts.
    ("D29 B-17's identity, at released kappa''",
     "scripts/diagnostic_d29_the_identity.py"),
    # D30 is the instrument behind F10 and the one that found T-128. Every
    # other gate here is a scalar summary of a FINISHED spectrum; this
    # accumulates C_ell in conformal time, which is the only shape in which a
    # defect in WHEN power is laid down can appear. Gated on the eta_0 slice
    # reproducing the released quadrature, so a disagreement between the
    # accumulation and the integral it decomposes voids it rather than being
    # reported as physics.
    ("D30 when the spectrum is laid down",
     "scripts/diagnostic_d30_formation_surface.py"),
    # D32 is the discriminator T-128 needed and D30 could not be: D30 measured
    # that the late share is 7e-04 and that the annihilation has no
    # ell-dependence, which excludes a class of mechanism but names none. This
    # separates the two surviving candidates --- the late ISW arriving at
    # `V = W kappa'` and dying with the visibility, against the ISW being
    # absent from the source altogether --- by running them against each other
    # on the same quadrature.
    ("D32 the ISW discriminator",
     "scripts/diagnostic_d32_isw_discriminator.py"),
    # D35 asks the one question D34's null control raised: which term in the
    # W-bracket accumulates on Einstein-de Sitter, where Phi is constant and
    # nothing should. It suppresses one term at a time inside the released
    # branch --- by blanking the array the bracket reads, never by a second
    # code path --- and scores on the late share rather than on the bracket's
    # ratio, which is M15 and the lesson of T-147 and T-148.
    ("D35 which bracket term accumulates",
     "scripts/diagnostic_d35_which_term_accumulates.py"),
    # D42 reads the three frame-invariant slots' sources at the visibility
    # peak in k, on F9's environment: pedestal, amplitude, phase and the
    # source's own sound horizon in acoustic windows, each series calibrated
    # on known waves of its own shape. Restated 2026-11-19 (T-199); about five
    # minutes, so it runs with the rest.
    ("D42 the sources at the visibility peak, in k",
     "scripts/diagnostic_d42_does_the_source_oscillate_in_k.py"),
    # **D44 and D45 are split for F9's reason and carry F9's guard.** Their
    # per-mode runs take hours and checkpoint outside the tree; `--report`
    # writes every number the report prints to CSVs stamped with the sources,
    # and the harness rewrites the report and the figure from those alone.
    # `--replot` refuses a stamp this tree did not compute (T-54).
    ("D44 the line of sight in frame-invariant slots, scored as registered",
     "scripts/diagnostic_d44_the_line_of_sight_in_invariant_slots.py --replot"),
    ("D45 the slots summed back to the integral they rearrange",
     "scripts/diagnostic_d45_the_slots_sum_back.py --replot"),
    # D46 scores step 2 of sec:a3-construction, the solved potential, as
    # registered: the start (T-194), the k -> 0 numbers, the energy and stress
    # constraints per mode, the transfer against (J.5), and F9's spectrum with
    # eta_i halved. Its spectrum part checkpoints outside the tree, as D44's.
    ("D46 the solved potential, step 2, scored as registered",
     "scripts/diagnostic_d46_the_solved_potential.py --replot"),
    # D47 scores A-5 on the spectrum (sec:a5-construction): gate (l), the
    # heights against CAMB and CLASS before and after it, A-5 taken apart in
    # four and the polarised sensitivity beside the registered brackets.
    # Nine Planck spectra, each checkpointed per mode outside the tree.
    ("D47 the tight-coupling transition, (l) and the record",
     "scripts/diagnostic_d47_the_transition.py --replot"),
    # D48 is v1.5.1's registered score on the photons' exit (sec:release-v151):
    # the places on F9's grid and their count, gated against
    # config/photon-exit.toml; the transfer either side against the photons kept
    # to eta_0; the exit under three changes to the integration; and the exit
    # under the hierarchy closed at 48 and 64, recorded. Its parts checkpoint
    # outside the tree; `--replot` refuses a stamp this tree did not compute.
    ("D48 the photons' exit, decided over a period",
     "scripts/diagnostic_d48_the_photons_exit.py --replot"),
    # D49 is v1.6.0's Step 1, the seamless control (sec:v160-construction): the
    # hierarchy's drift integrated along the ray against each source lensed by
    # its own psi with the aberration at emission, on the eighteen pairs named
    # before the run; gates (p), (q), (r) and (v) and the negative control. Its
    # pairs checkpoint outside the tree; `--replot` refuses a stamp this tree did
    # not compute.
    ("D49 v1.6.0's Step 1, the seamless control",
     "scripts/diagnostic_d49_the_drift_control.py --replot"),
    # D50 is v1.6.0's source-distance record (sec:v160-construction, Step 2,
    # recorded and not gated): each part of the sky lensed by its own kernel,
    # against the production's single remapping. Its chunks checkpoint outside
    # the tree; `--replot` refuses a stamp this tree did not compute.
    ("D50 v1.6.0's source-distance record",
     "scripts/diagnostic_d50_the_source_distance.py --replot"),
    # D51 is v1.6.0's Step 3, gate (s): the CDM threading's drift from its three
    # parts, relabelled at the receiver, against the Newtonian drift less the
    # emitter's term, on Step 1's pairs in both orderings; the control and the
    # recorded controls beside it. Its pairs checkpoint outside the tree;
    # `--replot` refuses a stamp this tree did not compute.
    ("D51 v1.6.0's Step 3, the frame relabelled at second order",
     "scripts/diagnostic_d51_the_frame_control.py --replot"),
    # D52 is v1.6.0's Step 2 on the production route: PLANCK's lensed spectrum
    # through S24 at both polarisation settings, gates (t), (u), (v) and (w).
    # (t3) runs CAMB as context code where it is installed. Its chunks
    # checkpoint outside the tree; `--replot` refuses a stamp this tree did not
    # compute.
    ("D52 v1.6.0's lensed spectrum on the production route",
     "scripts/diagnostic_d52_the_lensed_spectrum.py --replot"),
    # D53 is v1.6.0's remainder (sec:v160-construction, Step 1, recorded and not
    # gated): every other product of two first-order quantities the second-order
    # operator applies to the first-order field, L1-L3 and T1-T6 with the
    # observer's conversion, in Y with its monopole, on Step 1's pairs in both
    # orderings, as shares of the drift. Its pairs checkpoint outside the tree;
    # `--replot` refuses a stamp this tree did not compute.
    ("D53 v1.6.0's remainder, beside the drift",
     "scripts/diagnostic_d53_the_remainder.py --replot"),
    # v1.7.0 (sec:v170-construction): v1.6.0's steps on Einstein-de Sitter and
    # LCDM, each background's records beside Planck's (`scripts/_backgrounds.py`):
    # D49 and D51 on the eighteen pairs in one role order, D50 with the primary
    # source-distance bias, D52 with (z1) and (z2) on Einstein-de Sitter. D53 is
    # not recomputed there, as registered.
    *[(f"D{n} on {name}", f"scripts/{script} --replot --model {model}")
      for model, name in (("LCDM", "LCDM"), ("EdS", "Einstein-de Sitter"))
      for n, script in ((49, "diagnostic_d49_the_drift_control.py"),
                        (50, "diagnostic_d50_the_source_distance.py"),
                        (51, "diagnostic_d51_the_frame_control.py"),
                        (52, "diagnostic_d52_the_lensed_spectrum.py"))],
    # D54 is v1.7.0's observer's own frame on the key figure's patch, from D52's
    # record: recorded, its control gated.
    ("D54 v1.7.0's observer's own frame on the patch",
     "scripts/diagnostic_d54_the_observers_frame.py"),
    # D55 is v1.7.0's seamless control on a ladder in rank (k_T = 60, 120, 240) on
    # each background, recorded: the rank to which the control is shown converged.
    # Its parts checkpoint outside the tree; `--replot` refuses a stamp this tree
    # did not compute.
    ("D55 v1.7.0's seamless ladder", "scripts/diagnostic_d55_the_seamless_ladder.py --replot"),
    # v1.8.0 (sec:v180-test): the neutrinos on the released route. D57 is their start and
    # the constraints they enter, G-39 to G-42 on Planck and LCDM, G-42 read from D52's
    # certificates, so it follows D52. D58 is G-38, the released route with the neutrinos
    # off against v1.7.0's code on Planck and LCDM, and the predecessor's records and
    # Einstein-de Sitter's against v1.7.0's registered tables. D59 is G-44, both species'
    # exits on D48's sample. D60 is G-43, the neutrinos' closure, with the two recorded
    # steps on Planck. Their chunks run in the release's packages; `--replot` refuses a
    # stamp this tree did not compute.
    ("D57 v1.8.0's neutrinos' start", "scripts/diagnostic_d57_the_neutrinos_start.py --replot"),
    ("D58 v1.8.0's containment, the neutrinos off",
     "scripts/check_photons_only_containment.py --replot"),
    ("D59 v1.8.0's exits of both species", "scripts/diagnostic_d59_the_neutrinos_exit.py --replot"),
    ("D60 v1.8.0's neutrinos on Planck: the closure and two steps",
     "scripts/diagnostic_d60_the_neutrinos_on_planck.py --replot"),
    # D61 is the TT feature ledger (P1-T's definitions and registered signs): each release's
    # features read from its tag's records with git, the tree's beside them once they move,
    # v1.8.0's two steps from D60 and the matched comparators as a check. Recorded, never
    # gated; `--replot` refuses a stamp this tree did not compute and moved inputs.
    ("D61 the temperature spectrum's features, release by release",
     "scripts/diagnostic_d61_the_tt_features.py --replot"),
]


#: Handover emissions. These are not figures and not diagnostics: they are
#: quantities another stream's floats need, which this bundle computes anyway
#: and would otherwise discard. They run with everything else so that the CSVs
#: in outputs/ cannot fall out of step with the code that made them --- the
#: emissions module existed for a day before this step did, and nothing was
#: produced in that time.
EMISSIONS: list[tuple[str, str]] = [
    ("handover fields: lensing kernel, line-of-sight ray", "scripts/emit_handover_fields.py"),
]


#: The gates. They run first and their failure is release-blocking: nothing
#: ships from this bundle that has only ever run where it was written, and
#: nothing ships that the bundle itself cannot read or regenerate. Portability
#: was adopted from Coordination's audit, 2026-10-06; release hygiene after
#: finding **T-50**, where three files the bundle could not read or rebuild
#: passed every gate in it and entered the released archive.
GATES = [
    # **The theory audit is generated by the suite, not by a redirection
    # somebody remembers.** It sat five days and one instrument behind its own
    # instruments, publishing a refuted conclusion and a withdrawn prohibition
    # as normative record, under a header reading "Generated, not
    # transcribed". Coordination found it; the generator writes its own file
    # now and this runs it. An invariant this project writes down is enforced
    # here or it drifts.
    ("theory audit, regenerated from its instruments",
     "tests/frame/gen_theory_audit.py"),
    ("portability", "scripts/check_portability.py"),
    ("release hygiene", "scripts/check_release_hygiene.py"),
    # Every number the README quotes from a record, read from it, with the comparison the
    # record makes named in the README's own clause (config/readme-numbers.toml). The quotes
    # awaiting P1-T's README are listed there, so a new stale quote fails and a mended one
    # still listed fails too.
    ("README numbers", "scripts/check_readme_numbers.py"),
]



def _released_versions() -> set[str]:
    """Versions with a dated `CHANGELOG.md` entry --- that is, already shipped.

    `## [1.1.0] - 2026-10-12` is released; `## [Unreleased] - v1.0.0 in
    preparation` is not.
    """
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    return {f"v{m}" for m in re.findall(r"^## \[(\d+\.\d+\.\d+)\] — \d", text, re.M)}


def check_deferrals() -> list[str]:
    """**A deferral to a release that has already happened is a stale label.**

    Finding **T-16** is stale labels; the `DEFERRED` dict above exists because
    of it, and stores the version as data so the message cannot contradict the
    decision. That made the message accurate and left it able to go out of
    date: D3 and D4 were deferred *to v1.1.0*, v1.1.0 shipped without them, and
    the harness went on announcing a deferral to a release in the past ---
    finding **T-47**, caught by Coordination rather than by a gate.

    This is the gate. It is cheap, it is arithmetic, and it is the difference
    between fixing the instance and closing the class.
    """
    released = _released_versions()
    return [f"{label!r} is deferred to {version}, which is already released. "
            "Retarget it or do it."
            for label, (version, _) in DEFERRED.items() if version in released]


def run(cmd: list[str], label: str) -> int:
    print(f"\n--- {label} " + "-" * max(0, 60 - len(label)))
    return subprocess.call(cmd, cwd=ROOT)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--strict", action="store_true", help="release route, fail on drift")
    mode.add_argument("--rerun", action="store_true", help="development route")
    args = ap.parse_args()

    failures: list[str] = []
    not_run: list[str] = []

    stale = check_deferrals()
    if stale:
        print("\n--- deferrals " + "-" * 47)
        for line in stale:
            print(f"    STALE  {line}")
        failures.append("stale deferrals")

    pending: dict[str, list[str]] = {"figures": [], "diagnostics": [], "emissions": []}
    # **The portability gate stops `--strict` and only reports in `--rerun`**
    # --- finding T-10. It used to abort both. `--rerun` is the route whose job
    # is to regenerate, so aborting it meant that any new, not-yet-committed
    # file blocked the very operation that would have brought the tree back
    # into agreement: regenerate to fix the manifests, but you cannot
    # regenerate until the manifests are fixed. That is T-4's mistake again in
    # a different place --- a gate ordered so that it blocks its own remedy.
    for label, script in GATES:
        if run([sys.executable, script], label) == 0:
            continue
        if args.strict:
            print("\n" + "=" * 60)
            print(f"NOT RELEASABLE  --  {label} gate failed")
            return 1
        failures.append(label)
        print("\n      --rerun CONTINUES past this. The gate is advisory on the")
        print("      development route and binding on the release route, because")
        print("      regenerating is how most of these get fixed.")

    for group, stages in (("figures", STAGES), ("diagnostics", DIAGNOSTICS),
                          ("emissions", EMISSIONS)):
        for label, script in stages:
            # `split()[0]`: a stage may carry arguments (F9 is wired as
            # `... --replot`), and the file that must exist is the script,
            # not the command line. Without this F9 reported PENDING while
            # sitting in the tree --- a gate lying in the safe direction.
            if not (ROOT / script.split()[0]).exists():
                pending[group].append(label)
                continue
            if run([sys.executable, *script.split()], label):
                failures.append(label)

    for group, stages in (("figures", STAGES), ("diagnostics", DIAGNOSTICS),
                          ("emissions", EMISSIONS)):
        print(f"\n--- {group} " + "-" * max(0, 56 - len(group)))
        blocking = [l for l in pending[group] if l not in DEFERRED_TO_V1_1]
        deferred = [l for l in pending[group] if l in DEFERRED_TO_V1_1]
        if blocking:
            print(f"{len(blocking)} of {len(stages)} pending for THIS release:")
            for label in blocking:
                print(f"    PENDING  {label}")
        else:
            print(f"all {group} this release needs are generated")
        for label in deferred:
            version, decision = DEFERRED[label]
            print(f"    deferred to {version} ({decision})  {label}")

    print("\n--- tables " + "-" * 50)
    if run([sys.executable, "scripts/make_tables.py"], "audit tables"):
        failures.append("tables")
    # **The model table, which the supplement inputs, is generated here --- T-204.**
    # It stood outside this harness from 31 October, so the v1.4.0 release
    # regeneration left it stale and the supplement printed R(eta_*), r_s and
    # l_A from older code. It runs before the supplement build, which reads it.
    if run([sys.executable, "scripts/make_model_table.py", "--write"], "model table"):
        failures.append("model table")
    # **The figure-pages step is retired, not skipped.** From v1.3.14 the
    # supplement is one consolidated file carrying its figure pages inline and
    # inputting no fragment set, so this generator wrote
    # `supplementary-materials/figures-v1.3.0.tex` for a document that does not
    # read it. Nothing noticed until the file entered the released archive on
    # 2026-10-26 and the release gate reported the supplement's own PDF as
    # stale against a source it does not have. `check_release_hygiene.py` now
    # refuses any `figures-v*.tex`, so the generator cannot quietly come back.

    # R3. The supplement is the document this bundle is *for*, and it was the
    # one released artefact nothing here generated. Built and gated now, which
    # also retires the hand-typed rename on the way out. Skips cleanly without
    # a LaTeX toolchain.
    # **A skipped build is counted, not passed --- review of 3 November.** Without
    # `pdflatex` the build and its overhang gate do not run; that used to exit
    # 0 here, so a hand-built PDF with a 101 pt overhang stood on `main` with
    # every report green. The release route builds the supplement, so a skip
    # fails it; the development route reports it.
    from build_supplement import SKIPPED as SUPPLEMENT_SKIPPED
    built = run([sys.executable, "scripts/build_supplement.py"], "supplement")
    if built == SUPPLEMENT_SKIPPED:
        not_run.append("the supplement build and its 35 pt overhang gate "
                       "(pdflatex is not on PATH)")
    elif built:
        failures.append("supplement")

    print("\n--- provenance " + "-" * 46)
    # The release status is **generated and verified**, not typed: every rung it
    # claims names a module, an object, a test or a harness entry, and the script
    # fails if one is missing. It caught five of its own claims on its first run.
    # Decision S27.
    if run([sys.executable, "scripts/make_release_status.py"], "release status"):
        failures.append("release status")
    # The grid register. It costs a tenth of a second and it is the gate that
    # closes T-3's class rather than its third instance --- see T-47's note
    # above on the difference, which this bundle has now paid for twice.
    if run([sys.executable, "scripts/make_grid_register.py"], "grid register"):
        failures.append("grid register")
    if run([sys.executable, "scripts/sync_conventions.py", "--check"], "conventions copy"):
        failures.append("conventions copy")

    print("\n--- manifests " + "-" * 47)
    if args.strict:
        if run([sys.executable, "scripts/make_manifests.py", "--check"], "manifest check"):
            failures.append("manifests")
    else:
        run([sys.executable, "scripts/make_manifests.py"], "manifest rewrite")

    # **The regression suite runs LAST, after everything it could be testing has
    # been regenerated** --- finding T-4. It used to run first, which meant that
    # on `--rerun` it tested the *previous* run's artefacts: after any change to
    # the file set it reported `NOT CLEAN -- tests` against a stale manifest that
    # the very same run then rewrote correctly. A gate that fails while the tree
    # is fine is worse than no gate, because the next failure gets dismissed too.
    if run([sys.executable, "-m", "pytest", "-q"], "regression suite"):
        failures.append("tests")

    print("\n" + "=" * 60)
    for gate in not_run:
        print(f"NOT RUN — {gate}")
    if not_run and args.strict:
        failures.append(f"{len(not_run)} gate(s) not run")
    if failures:
        print("NOT CLEAN — " + ", ".join(failures))
        return 1
    outstanding = [l for l in pending["figures"] + pending["diagnostics"]
                   if l not in DEFERRED_TO_V1_1]
    if outstanding and args.strict:
        print(f"NOT RELEASABLE — {len(outstanding)} pending; see provenance/RELEASE-STATUS-v1.md")
        return 1
    print("CLEAN")
    return 0


if __name__ == "__main__":
    sys.exit(main())
