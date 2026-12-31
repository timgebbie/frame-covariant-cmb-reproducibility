r"""Where every artefact sits on decision S27's maturity ladder, and what that
means for v1.1.0, v1.2.0 and v1.5.0.

**The rungs are declared here and the evidence is verified here.** A status
document that is typed is a status document that drifts: this one names, for
each artefact, the module it lives in, the test that checks it and whether it is
wired into `run_all.py`, and then **checks that each of those exists**. A claim
whose evidence is missing fails the script rather than appearing in the output.

    (P) prototype          it runs and produces a number; no claim attaches
    (C) proof of concept   checked against something it did not come from,
                           with a negative control, in tests/
    (R) release candidate  in run_all.py, portable, manifested, its claims
                           generated from the data they describe
    (S) shipped            in a tagged release, hashed, cited

Promotion is a measurement, not a judgement, and **demotion is normal**: finding
T-24 demoted the CDM-frame closure from C to P and it re-entered at C with a
different test. That is the ladder working.

Run:  python scripts/make_release_status.py
"""

from __future__ import annotations

import importlib
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


@dataclass(frozen=True)
class Artefact:
    """One thing that can be at a rung, with the evidence for the rung it claims."""

    name: str
    rung: str                      # P, C, R or S
    release: str                   # the release it belongs to
    module: str = ""               # dotted module path, verified to import
    objects: tuple[str, ...] = ()  # attributes of that module, verified present
    tests: tuple[str, ...] = ()    # test function names, verified to exist
    script: str = ""               # path under scripts/, verified in run_all.py for R
    note: str = ""
    blocks: tuple[str, ...] = field(default_factory=tuple)


#: **Declared, then verified.** Editing a rung here without the evidence to
#: match it makes the script fail, which is the only way a ladder stays honest.
ARTEFACTS: list[Artefact] = [
    # ---- v1.0.0, shipped -------------------------------------------------
    Artefact("the Appendix F chain against four external hierarchies", "S", "v1.0.0",
             module="functions.spectra.kernels",
             tests=("test_no_coupling_in_the_v1_hierarchy_grows_with_ell",),
             script="scripts/figure_f1_appendix_f.py"),
    Artefact("both routes to (186), agreeing exactly", "S", "v1.0.0",
             module="functions.spectra.angular",
             objects=("cl_mode_route", "cl_covariant_route", "AngularSpectrum"),
             script="scripts/figure_f3_angular_spectrum.py",
             note="exactly zero since T-17 put the combined coefficients in Q"),
    Artefact("the Sachs-Wolfe limit, criterion 5a", "S", "v1.0.0",
             module="functions.spectra.sachs_wolfe",
             script="scripts/diagnostic_d5_sachs_wolfe.py"),

    # ---- v1.1.0, release candidate --------------------------------------
    Artefact("Peebles recombination, default from this release (S22)", "S", "v1.1.0",
             module="functions.spectra.peebles",
             script="scripts/figure_f6_approximations.py",
             note="freeze-out 2.15e-4 against a standard ~2e-4; visibility peak "
                  "z~1107 against a standard 1080-1100"),
    Artefact("the frame change made numerical", "S", "v1.1.0",
             module="functions.spectra.frame_transform",
             objects=("FrameShift", "cdm_frame_shift", "to_frame"),
             tests=("test_T27_the_dipole_carries_the_same_inverse_k_as_the_monopole",)),
    Artefact("criterion 2's curvature half", "S", "v1.1.0",
             module="functions.frames",
             objects=("weyl_invariance_residual", "weyl_electric_amplitude"),
             script="scripts/diagnostic_d2_roundtrip.py"),

    # ---- v1.2.0, in progress --------------------------------------------
    Artefact("the covariant coefficients C_0, C_1, C_2 from (89)", "S", "v1.2.0",
             module="functions.spectra.coefficients",
             objects=("match_coefficients", "newtonian_coefficients", "newtonian_set"),
             tests=("test_all_three_of_90_are_reproduced_by_the_match",
                    "test_b11_is_a_sign_in_89_not_in_90",
                    "test_the_newtonian_specialisation_is_equation_109"),
             note="(89) is implemented as the definition so (90) is a check; "
                  "B-11's delta_l0 sign resolved"),
    Artefact("the integral solution (102), carried with a generic u^a", "S", "v1.2.0",
             module="functions.spectra.integral_solution",
             objects=("integral_solution", "required_multipoles"),
             tests=("test_the_shear_boundary_term_is_empty_in_the_newtonian_frame",
                    "test_the_shear_boundary_term_is_not_empty_once_b2_is",
                    "test_the_specialisation_recovers_what_the_pipeline_computes")),
    Artefact("the generic source derivatives Annals II never wrote", "S", "v1.2.0",
             module="functions.spectra.coefficients",
             objects=("generic_shear_derivatives", "c2_derivatives"),
             tests=("test_the_rank_two_control_passes_symbolically",
                    "test_no_numerical_derivative_survives_in_the_c2_chain"),
             note="rank 2 closed from Appendix G with a control; rank 1 assembled "
                  "from printed equations and still carrying (*)"),
    Artefact("the CDM frame as a second frame", "S", "v1.2.0",
             module="functions.spectra.coefficients",
             objects=("cdm_frame_shear", "cdm_set", "background_fluid"),
             tests=("test_the_frame_shift_of_every_coefficient_is_the_closed_form_one",
                    "test_B13_the_printed_n_t1_does_not_close_and_the_general_rule_does",
                    "test_T24_the_closure_is_an_identity_in_both_conventions")),
    Artefact("the frame-invariance measurement, F5's question", "S", "v1.2.0",
             module="functions.spectra.coefficients",
             script="scripts/measure_frame_invariance.py",
             note="generated record; its prose is computed from its own table"),
    Artefact("the ell ceiling removed, 507 -> 2000", "S", "v1.2.0",
             module="functions.spectra.bessel_table",
             objects=("BesselTable",),
             tests=("test_unavailable_ell_is_refused",
                    "test_the_coefficients_are_exact_rationals_not_floats"),
             note="findings T-17 and T-18"),
    Artefact("D9 - the acoustic scale against the antecedent's own formula",
             "S", "v1.3.0",
             module="functions.spectra.acoustic",
             objects=("sound_speed_squared", "sound_horizon"),
             script="scripts/diagnostic_d9_acoustic_scale.py",
             tests=("test_the_derived_start_reproduces_the_antecedents_peak_spacing",
                    "test_the_peak_spacing_disagrees_with_the_antecedents_own_formula",
                    "test_the_initial_condition_is_imposed_rather_than_adiabatic"),
             note="**Annals II prints this check and the bundle never ran it**: "
                  "l_j = |r_theta/r_s| j pi, with both sides computable here "
                  "and no external code needed. It found T-51: the oscillation "
                  "started at z = 3000 and discarded half the sound horizon, a "
                  "spacing 2.0-2.8 times the formula's. Repaired by the per-mode "
                  "derived start (S40): 191.7 against the formula's 192.7 on "
                  "Einstein-de Sitter, where Appendix G is exact. The z_max start "
                  "is kept as the executable control and still reads 2.95"),
    Artefact("the line of sight in frame-invariant slots, with Paper 1's source",
             "S", "v1.3.0",
             module="functions.spectra.line_of_sight",
             objects=("three_slots", "slots", "kernel_set", "Sources"),
             script="scripts/figure_f9_acoustic_spectrum.py",
             tests=("test_paper_1_source_meets_all_three_frame_conditions_at_every_eta",
                    "test_the_three_slots_give_one_transfer_in_both_frames",
                    "test_in_a_shear_free_frame_the_integrated_source_is_the_isw_alone",
                    "test_the_switch_carries_both_corrections_or_neither"),
             note="the supplement's eq:assembly-invariant: a Sachs-Wolfe slot "
                  "-Int V G K, a Doppler slot -Int V (vhat_B + C_2) K' and an "
                  "integrated slot Int W (C_0 - G') K, G = C_1^grav - C_2', each "
                  "invariant under a change of frame at every eta. Built with "
                  "Paper 1's eq:B signs (RANK_ONE_SOURCE = 'paper 1'), which meet "
                  "the three frame conditions to 3.3e-13 (D44); one C_l in both "
                  "frames to 4.2e-14. D45 sums the slots back to the direct "
                  "integral: the difference falls by 4.00 when the eta step "
                  "halves, so the slot weights are verified by an evaluation "
                  "independent of them"),
    Artefact("F9 - the angular spectrum on the frame-invariant line of sight",
             "S", "v1.3.0",
             module="functions.spectra.two_frame",
             objects=("covariant_coefficient_sets", "line_of_sight_inputs"),
             script="scripts/figure_f9_acoustic_spectrum.py",
             tests=("test_the_covariant_sets_are_paper_1_and_leave_the_setting_alone",
                    "test_the_three_slots_give_one_transfer_in_both_frames"),
             note="the v1.2.0 figure redrawn from the three slots in place of "
                  "(102). First maxima 165.4 (EdS), 143.8 (LCDM) and 188.5 "
                  "(Planck, 0.71 l_A) against CAMB's 206.1 and CLASS's 206.2; the "
                  "two frames agree to 3.5e-14. The odd series is present, the "
                  "even peaks absent: the undriven oscillator of A-3. The replot "
                  "draws from the committed CSV, written to seventeen figures, so "
                  "it reproduces the figure"),
    Artefact("F10 - the formation surface: when the spectrum is laid down",
             "S", "v1.3.0",
             module="functions.spectra.line_of_sight",
             objects=("three_slots", "ThreeSlots"),
             script="scripts/figure_f10_formation_surface.py",
             tests=("test_the_slots_accumulated_to_eta_0_are_the_slots",),
             note="each slot accumulated in eta on Planck, both frames; the eta_0 "
                  "column is the full integral to 1.4e-14. After the visibility "
                  "closes the integrated Sachs-Wolfe term deposits 1-15% of "
                  "today's C_l above l = 30 and cancels 4-48% of it at l = 2-25 "
                  "(regenerated 18 November 2026, T-197), where every F10 drawn "
                  "from (102) showed none"),
    Artefact("F11 - the formation surface with the radiation era solved",
             "S", "v1.4.0",
             module="functions.spectra.radiation_era",
             objects=("solve_mode",),
             script="scripts/figure_f10_formation_surface.py",
             tests=("test_the_slots_accumulated_to_eta_0_are_the_slots",
                    "test_e_the_two_frames_agree_under_the_solved_potential"),
             note="F10 with both slots on the potential solved through the "
                  "radiation era, to l = 910, v1.4.0's lead figure; the eta_0 "
                  "column is the full integral to 4.5e-14. The late integrated "
                  "Sachs-Wolfe term deposits a positive share at every "
                  "multipole, 21% of C_2 and 19% at l = 90, where on the "
                  "released potential it cancels 4-48% from l = 2 to 25"),
    Artefact("the radiation era (A-3): one start, the potential solved, the baryons' own term",
             "S", "v1.4.0",
             module="functions.spectra.radiation_era",
             objects=("solve_mode",),
             script="scripts/diagnostic_d46_the_solved_potential.py",
             tests=("test_the_start_lies_on_both_constraints",
                    "test_g1_the_solve_is_d_over_a_where_omega_r_vanishes",
                    "test_g2_the_wiring_cannot_move_a_background_without_radiation",
                    "test_the_energy_constraint_closes_with_the_baryons_own_term",
                    "test_e_the_two_frames_agree_under_the_solved_potential"),
             note="every mode from one start deep in the radiation era on the "
                  "growing mode, its potential integrated with the CDM, the "
                  "baryons and the photons (sec:a3-construction, three "
                  "registered steps). The registered test passes on F9 and "
                  "D46: (e) the frames agree; (f) the first maximum at 205.5 "
                  "against 206 +- 6, with an interior minimum at 360; (g1) D/a "
                  "where Omega_r = 0; (g2) those backgrounds unchanged. The "
                  "heights are recorded, not gated"),
    Artefact("F9 - the angular spectrum with the radiation era solved", "S", "v1.4.0",
             module="functions.spectra.radiation_era",
             objects=("solve_mode",),
             script="scripts/figure_f9_acoustic_spectrum.py",
             tests=("test_e_the_two_frames_agree_under_the_solved_potential",
                    "test_the_three_slots_give_one_transfer_in_both_frames"),
             note="the v1.3.0 figure on the solved potential: on Planck the "
                  "maxima at l = 210, 480 and 720 and the first interior "
                  "minimum at 360, CAMB's on the same grid, the first maximum "
                  "at 205.5 against CAMB's 206.1 by one estimator"),
    Artefact("the stamped Planck 2018 set, wired as PLANCK_MODEL", "S", "v1.2.0",
             module="functions.background.flrw",
             objects=("PLANCK_MODEL", "OMEGA_GAMMA_H2"),
             script="scripts/diagnostic_d8_criterion_5b_gate.py",
             tests=("test_the_damping_uses_dif_damp_correct_and_f2_reaches_all_three_coefficients",
                    "test_the_two_routes_agree_on_every_background_the_bundle_ships"),
             note="provenance/COSMOLOGICAL-PARAMETERS-v1.md; the paper's own "
                  "stated baseline column, not one chosen here. A model "
                  "constant with a photon-only radiation era, Omega_gamma h^2 "
                  "DERIVED from T_CMB and the physical constants rather than "
                  "quoted: it reaches z_eq = 5756.0 against CAMB's 5756.0 and "
                  "CLASS's 5756.0 by an independent route. CDM_MODEL and "
                  "LCDM_MODEL untouched --- finding T-37. PROMOTED C -> R "
                  "2026-10-15: its blocker was that nothing of this bundle's "
                  "own exercised it, and D8 now does, on every harness run, as "
                  "one of the three backgrounds criterion 5b's gate sweeps"),
    Artefact("F5 - the source decomposition in two frames, by rank", "S", "v1.2.0",
             module="functions.spectra.two_frame",
             objects=("build_environment", "coefficient_sets", "transfer_by_rank",
                      "cl_cross"),
             tests=("test_the_ranks_add_to_the_total_in_the_transfer_but_not_in_cl",),
             script="scripts/figure_f5_sources.py",
             note="drawn in ranks, which (89) produces and which is defined in "
                  "every frame, rather than the Newtonian three-way split of "
                  "7.1.1 --- the PI's call 2026-10-14. The frame disagreement is "
                  "its own panel. **Superseded by T-57 and T-59**: it read 47% at l=2, "
                  "7% at l=102, 13% at l=405 and median 15% and is now "
                  "TOTAL -- median 0.89, worst 0.999, regenerated 18 November "
                  "2026 under the printed weight (T-197). The l>=2 "
                  "multipoles are frame-invariant by theorem, so that "
                  "is a defect and not a result; it is localised to the "
                  "slot-and-weight assignment of C_1 (T-82, T-85, T-86) "
                  "and five repair attempts are recorded as failures "
                  "(T-88..T-93, T-96). The numbers below are the "
                  "pre-T-57 ones over "
                  "over 2 <= l <= 400 --- the post-T-37 numbers, moved from "
                  "42 / 7 / 11 by wiring the transfer function"),
    Artefact("F2 - truncation convergence, both frames", "S", "v1.2.0",
             module="functions.spectra.two_frame",
             objects=("build_environment", "coefficient_sets", "transfer_by_rank"),
             tests=("test_the_newtonian_frame_leaves_the_shear_sectors_empty_"
                    "and_the_cdm_frame_does_not",),
             script="scripts/figure_f2_truncation.py",
             note="Appendix E made quantitative in both frames. What a "
                  "truncation discards falls off a per-k cliff at l ~ k dEta; "
                  "what it destroys has no l_max in it at all: 0.06% at l=2 "
                  "and 34% by l=600 under the printed weight, regenerated 18 "
                  "November 2026 (T-197). It read 99.93% / 100% under the "
                  "opacity weight after T-57, 0.54-0.68% to l~20 and 32% by "
                  "l=600 before it, and 0.8-0.9% / 29% before T-37 wired the "
                  "transfer function. Footnote 29 p.365 checked and upheld: "
                  "identically zero in the Newtonian frame, which has no shear "
                  "to lose. Its k grid runs to 2000 rather than 420 --- "
                  "findings T-32 and T-196"),
    Artefact("F7 - frame specialisation", "S", "v1.2.0",
             module="functions.spectra.two_frame",
             objects=("build_environment", "coefficient_sets"),
             tests=("test_102_cannot_make_its_frame_response_depend_on_the_multipole",),
             script="scripts/figure_f7_frames.py",
             note="reports that its own planned claim is false: the dipole was "
                  "to stand an order of magnitude apart and lands on each curve "
                  "instead, worst ratio 1.00x as regenerated 18 November 2026 "
                  "(T-197; it read 1.25x here and 1.24x in README.md before, "
                  "T-87), from figure_f7_frames.py's own .2f print. (102) "
                  "builds every l from "
                  "the same three C_A --- finding T-31. Its environment is built "
                  "for the k grid rather than the probe modes --- finding T-34"),
    Artefact("F9 - the angular spectrum with the acoustic peaks, both frames",
             "S", "v1.2.0",
             module="functions.spectra.two_frame",
             objects=("build_environment", "coefficient_sets", "transfer_by_rank"),
             script="scripts/figure_f9_acoustic_spectrum.py",
             tests=("test_the_two_routes_agree_on_every_background_the_bundle_ships",),
             note="**the release's deliverable** (S1): D_l renormalised at "
                  "l=30 for CDM, LCDM and PLANCK_MODEL, with the peaks and the "
                  "damping tail, and the same spectra in BOTH frames from one "
                  "solve. First peak l~162 by parabolic interpolation against "
                  "CAMB's 206 -- interpolated because the ell grid steps by 30 "
                  "and reading the peak off it would assert a precision the "
                  "sampling does not have. CAMB and CLASS drawn as context, "
                  "never as a target (S4c). The computation is 45 minutes and "
                  "its output CSV is committed; run_all redraws from that CSV "
                  "in seconds, which is the architecture the PI set for the "
                  "external comparison applied to a figure"),
    Artefact("criterion 5b's gate: (102) against (177)-(179)", "S", "v1.2.0",
             module="functions.spectra.two_route",
             objects=("TwoRoute", "two_route_transfer"),
             script="scripts/diagnostic_d8_criterion_5b_gate.py",
             tests=("test_the_specialisation_recovers_the_pipeline_at_every_k_not_only_at_sixty",
                    "test_the_two_routes_agree_on_every_background_the_bundle_ships",
                    "test_a_gate_that_cannot_fail_is_not_a_gate"),
             note="decision S4c, the PI's ruling 2026-10-15. Annals II writes "
                  "its integral solution twice and recovers the second from the "
                  "first symbolically; nothing evaluates both and compares "
                  "them. This does, over CDM, LCDM and PLANCK_MODEL, nine "
                  "modes 0.3 <= k <= 600 and 2 <= l <= 600. Worst 9.5e-06, "
                  "median 2.7e-08, gate 1e-03 --- a hundredfold margin, sized "
                  "to catch an algebra defect (T-41's plateau was a factor of "
                  "eighty) rather than to certify the number it returns. "
                  "Stated at the transfer level at fixed k with the same "
                  "weight on both sides, because at C_l the branches differ by "
                  "A-1 and A-2 legitimately. Findings T-44, T-45 and T-46 are "
                  "what it cost to make the measurement real",
             blocks=()),
    Artefact("criterion 5b's context: this bundle against CAMB and CLASS",
             "C", "v1.2.0",
             script="scripts/make_reference_spectra.py",
             tests=("test_camb_and_class_agree_with_each_other_and_that_sets_the_floor",),
             note="CAMB 2.0.5 and CLASS v3.4.1 specialised to N_eff=0, no "
                  "reionisation, no lensing, helium explicit; both report "
                  "z_eq=5756.0 and a first peak at l=206, which PLANCK_MODEL "
                  "reaches independently by deriving Omega_gamma h^2 from "
                  "T_CMB. Mutual difference measured per band -- 0.125% / "
                  "0.370% / 0.223%. Stamped in "
                  "reference/REFERENCE-STAMP-v1.2.0.md. Measured against this "
                  "bundle: 97.8% in the plateau, 137% across the peaks, "
                  "itemised by approximation in provenance/CRITERION-5B-v1.md",
             blocks=("stays at C and that is the right rung, not an unfinished "
                     "one. Under S4c this is CONTEXT and not an acceptance "
                     "gate: the gate is the artefact above. R means run_all "
                     "runs it, and scripts/compare_criterion_5b.py takes ~15 "
                     "minutes and needs camb and classy installed, so it is "
                     "deliberately out of the harness and runs on demand "
                     "against the stamped reference/ CSVs",)),


    # ---- v1.5.0: A-5 alone (the PI, 25 November), registered at v1.5.1 ----
    # Built in the three registered steps of sec:a5-construction, each scored
    # against the one before: helium, LCDM's radiation, then the transition.
    # Promoted P -> S by the release commit (8 December 2026): each step was
    # built in the tree before it, scored as registered, and every stamped
    # artefact regenerated under it (5c05dec).
    Artefact("helium in the recombination, Y_p = 0.245 on every background", "S", "v1.5.0",
             module="functions.spectra.decoupling",
             objects=("RecombinationHistory", "Y_P"),
             script="scripts/figure_f9_acoustic_spectrum.py",
             tests=("test_h_last_scattering_moves_where_it_was_registered",
                    "test_helium_enters_as_the_hydrogen_density_and_nothing_else",
                    "test_helium_is_the_released_default"),
             note="step 1, gate (h): n_H = (1 - Y_p) n_b in Saha, the Peebles "
                  "equation and the Thomson scale, as F9's CAMB and CLASS carry "
                  "it (T-208). The visibility maximum on Planck moves from "
                  "z = 1079.4 to 1088.1, and l_A from 266.72 to 268.06. "
                  "Helium's own electrons above z ~ 2000 are not carried"),
    Artefact("Omega_r restored to LCDM_MODEL", "S", "v1.5.0",
             module="functions.background.flrw",
             objects=("LCDM_MODEL", "OMEGA_GAMMA_H2"),
             script="scripts/figure_f9_acoustic_spectrum.py",
             tests=("test_lcdm_carries_its_photons_and_nothing_else",),
             note="step 2: LCDM_MODEL carries its photons, Omega_r = "
                  "omega_gamma / h^2 = 5.05e-5 at h = 0.7, and the potential "
                  "solved as on Planck; its spectrum carries the full series, "
                  "first peak at l = 204 (F9)"),
    # Moved from v1.4.0 on 19 November 2026 with A-5: v1.4.0 is A-3 alone.
    Artefact("A-5, the tight-coupling transition: slip and a growing quadrupole", "S", "v1.5.0",
             module="functions.spectra.transition",
             objects=("solve_transition", "switch_scale_factor",
                      "read_end_scale_factor"),
             script="scripts/diagnostic_d47_the_transition.py",
             tests=("test_the_predecessor_returns_the_step_before_it",
                    "test_one_transfer_in_both_frames_under_a5",
                    "test_a5_reads_the_photons_and_the_baryons_and_applies_no_factor",
                    "test_the_energy_constraint_closes_at_last_scattering",
                    "test_the_stress_constraint_before_decoupling",
                    "test_the_switch_falls_where_it_is_registered"),
             note="step 3: the photons through the end of tight coupling on their "
                  "own hierarchy in (F.1)'s tau_l, Thomson at fbar_2 = 1/10 and "
                  "the baryons' drag, from first-order tight coupling to "
                  "1 - W <= 1e-4; the line of sight reads them with a fourth "
                  "slot and no diffusion factor (sec:a5-construction). The "
                  "registered test passes: (e); (f), the first maximum at 206.0 "
                  "against 206 +- 6; (g1); (h) to (m), (i) as restated. The "
                  "heights are recorded, not gated: within 4.8% of CAMB's at "
                  "the three maxima"),
    Artefact("T-21's k_D at the baryon loading, the envelope A-5 is scored against", "S", "v1.5.0",
             module="functions.spectra.decoupling",
             objects=("diffusion_scale",),
             script="scripts/diagnostic_d47_the_transition.py",
             tests=("test_the_hierarchy_damps_at_t21s_rate_where_tight_coupling_holds",
                    "test_the_envelope_is_the_restated_one"),
             note="the released path applies no factor; T-21's rate, integrated "
                  "from the start (T-209), is the envelope gate (i) scores the "
                  "hierarchy against, to 1.7%, 0.75% and 0.55% of the exponent "
                  "at k = 300, 600 and 1000"),

    # ---- v1.5.1: the patch (the PI, 9 December), registered in sec:release-v151 ----
    # Promoted R -> S by the release commit (10 December 2026): built in the
    # tree before it (a51e964), every stamped artefact regenerated under it
    # (1834d70), and scored as registered by supplement v1.5.6 (149b013).
    Artefact("the photons' exit decided over a period, not at an instant", "S", "v1.5.1",
             module="functions.spectra.photon_exit",
             objects=("integrate_to_exit", "PHOTON_EXIT_FRACTION", "EXIT_TOLERANCE"),
             script="scripts/diagnostic_d48_the_photons_exit.py",
             tests=("test_the_exit_moves_smoothly_where_it_fell_by_the_last_bit",
                    "test_the_exit_costs_the_transfer_less_than_the_tolerance",
                    "test_the_exit_at_900_is_no_longer_decided_by_the_last_bit",
                    "test_the_predecessor_returns_the_step_before_it",
                    "test_jumps_are_found_and_neighbouring_jumps_are_both_found"),
             note="T-217, T-219: the photons leave the constraints where their "
                  "share's mean over the coming period 2 pi/k falls below 1e-4, "
                  "in radiation_era and transition alike. Against the photons "
                  "kept to eta_0 the transfer moves by at most 1.6e-5 of its "
                  "maximum, where v1.5.0's instant moved it by 2.0e-4; gate (k) "
                  "scores k = 900 beside 910 on a record made again on the "
                  "step-2 tree with this exit. The registered test passes "
                  "(D48): (i-a), the exit moved by at most 5.0e-11 under "
                  "tolerances, 1.4e-11 under steps and 1.7e-5 under 128 "
                  "samples; (i-b), 51 and 3 places, as registered; (ii), "
                  "1.65e-5 and 1.41e-6 against 1e-4; (iii); (iv), no verdict "
                  "changed"),

    # ---- v1.6.0: the second order in the shear, registered in sec:v160-construction ----
    # Promoted to S by the release commit (24 December 2026): built in the tree
    # before it, every stamped artefact regenerated under it (4290726), and
    # scored as registered by supplement v1.6.14 (8c1ef3e).
    Artefact("the second order in the shear: Paper 1's O(eps^2 ell) couplings, and lensing as "
             "the hierarchy's own route", "S", "v1.6.0",
             module="functions.spectra.drift_control",
             objects=("drift_rows", "second_order_sky", "target_sky", "PAIRS", "PAIRS_SECOND"),
             script="scripts/diagnostic_d49_the_drift_control.py",
             tests=("test_q_the_drift_is_its_target_with_the_gradient_through_position",
                    "test_r_the_halves_carry_their_signs",
                    "test_p_the_source_is_bilinear",
                    "test_the_rows_are_the_transverse_derivative"),
             note="Step 1 (D49): the hierarchy's drift against each source lensed by "
                  "its own psi, (q) 3.8e-11 and (r) 1.9e-11 against 1e-2 on 36 pairs; "
                  "the remainder recorded (D53), the time delay plus a few per cent"),
    Artefact("the frame relabelled at second order, gate (s)", "S", "v1.6.0",
             module="functions.spectra.frame_control",
             objects=("shear_rows", "cdm_second_order_sky", "relabelling", "emission"),
             script="scripts/diagnostic_d51_the_frame_control.py",
             tests=("test_the_shear_rows_sum_to_the_direction_space_operator",
                    "test_each_shear_row_is_needed",
                    "test_the_cdm_sections_carry_the_hubble_term_and_the_solve_meets_the_cdm_equation"),
             note="Step 3 (D51): the CDM threading's drift, relabelled at the receiver, "
                  "is the Newtonian one less the emitter's term, both orderings; the "
                  "control misses by at least 0.39 of the drift"),
    Artefact("lensing as a whole-sky remapping on the production route, gates (t) to (w)", "S",
             "v1.6.0",
             module="functions.spectra.lensing",
             objects=("remap", "lensed_change", "second_order_change", "cross_second_order_change"),
             script="scripts/diagnostic_d52_the_lensed_spectrum.py",
             tests=("test_the_variance_is_conserved",
                    "test_halving_the_deflection_quarters_the_change",
                    "test_it_is_cambs_correlation_function_lensing",
                    "test_the_second_order_change_is_the_remappings_first_order"),
             note="Step 2 (D52): (t1) 3.78e-2, (t2) 6.31e-4, (t3) 3.82e-10 against CAMB's "
                  "method on the bundle's own inputs, (u), (v) 8.19e-5, (w1), (w2), (w3) "
                  "recorded at 2.47 times (t1); the source-distance bias below 7.3e-6 (D50)"),
    Artefact("the factorised interface of S24 (named bundle1-v1.5.0 there)", "S", "v1.6.0",
             module="functions.spectra.interface",
             objects=("transfer", "spectrum", "RELEASED", "Certificate", "Provenance"),
             script="scripts/diagnostic_d52_the_lensed_spectrum.py",
             tests=("test_the_transfer_is_the_released_line_of_sight",
                    "test_a_s_enters_exactly_linearly",
                    "test_a_k_grid_short_of_the_damping_scale_is_refused",
                    "test_w1_the_lensed_spectrum_at_twice_a_s"),
             note="option (a): transfer once per background, spectrum per (A_s, n_s), "
                  "lensed after the primordial step, with certificate, envelope, "
                  "configuration and provenance, at release scale in D52; gate (o), "
                  "scripts/check_containment.py: bit for bit against F9 on three "
                  "backgrounds in both threadings"),

    # ---- v1.7.0: the second order in the shear on every background, sec:v170-construction ----
    # Promoted to S by the release commit (29 December 2026): built in the tree
    # before it, every stamped artefact regenerated under it (cf89d14), and
    # scored as registered by supplement v1.7.5 (2105177).
    Artefact("the photons' exit decided over whole periods only (T-222)", "S", "v1.7.0",
             module="functions.spectra.photon_exit",
             objects=("integrate_to_exit", "PHOTON_EXIT_FRACTION", "SAMPLES_PER_PERIOD"),
             script="scripts/diagnostic_d48_the_photons_exit.py",
             tests=("test_a_window_past_the_end_decides_nothing",
                    "test_an_exit_leaves_a_whole_period_before_eta_0"),
             note="below k ~ 4.75 the exit's window runs past eta_0 and the photons are "
                  "kept to it; D48's places stand at 51 and 3 with T-222's edge listed "
                  "apart, (ii) 9.4e-5 against 1e-4; gate (x), D56: 4466 modes bit for bit "
                  "against v1.6.0's code, the 15 kept modes exact"),
    Artefact("v1.6.0's construction on every background, gates (y), (z1) and (z2)", "S", "v1.7.0",
             module="functions.spectra.interface",
             objects=("transfer", "spectrum", "MODELS"),
             script="scripts/diagnostic_d52_the_lensed_spectrum.py",
             tests=("test_einstein_de_sitter_lensing_is_its_geometric_integral",
                    "test_the_lensing_halves_sum_to_the_lensing_potential",
                    "test_the_cdm_drift_is_the_sum_of_its_three_parts"),
             note="D49, D51 and D52 on PLANCK, LCDM and Einstein-de Sitter: (t3) 3.8e-10, "
                  "3.9e-10 and 1.7e-9 against CAMB's method on the bundle's own inputs; "
                  "(z1) exact, (z2) 4.49e-5 against 1e-4; Einstein-de Sitter's grid to "
                  "k = 2400 (T-225)"),
    Artefact("the source's own width in distance, recorded (D50's primary part)", "S", "v1.7.0",
             module="functions.spectra.source_distance",
             objects=("primary_record", "accumulated_chi2", "PARTS"),
             script="scripts/diagnostic_d50_the_source_distance.py",
             tests=("test_the_recombination_shell_splits_at_the_visibilitys_quantiles",
                    "test_every_part_lensed_at_chi_star_records_nothing"),
             note="3.7e-5, 3.8e-5 and 1.3e-4 of C_l at 8 parts, its Delta chi^2 far below "
                  "the 0.1 at which a term enters production; on Einstein-de Sitter "
                  "converging in its steps, not yet in its value"),
    Artefact("the observer's own frame on the key figure's patch, recorded (D54)", "S", "v1.7.0",
             module="functions.spectra.patch",
             objects=("aberration_map", "aberrated", "lensed"),
             script="scripts/diagnostic_d54_the_observers_frame.py",
             tests=("test_no_motion_is_the_identity",
                    "test_the_local_scale_and_the_doppler_factor_are_the_exact_aberrations"),
             note="beta = 1.2e-3 on a 10-degree patch: the local scale changes by beta cos "
                  "theta to 9.2e-7, the Doppler factor to 1.6e-6, the control 3.8e-10"),

    # ---- v1.8.0: the massless neutrinos, sec:v180-construction ----
    # Promoted to S by the release commit (31 December 2026): built in the tree before it,
    # every stamped artefact regenerated under it (6063188), and scored as registered by
    # supplement v1.8.4 (37d6ca9).
    Artefact("the massless neutrinos at N_eff = 3.044 on the released route (G-39 to G-44)", "S",
             "v1.8.0",
             module="functions.spectra.transition",
             objects=("solve_transition", "start_readings", "comoving_curvature"),
             script="scripts/diagnostic_d57_the_neutrinos_start.py",
             tests=("test_the_start_lies_on_both_constraints_with_the_stress",
                    "test_an_earlier_start_changes_nothing_at_eta_star",
                    "test_the_neutrinos_leave_no_earlier_than_the_photons"),
             note="G-39 3.6e-11, G-40a 1.1e-4 and G-40b 3.6e-4 of 2/5 f_nu, G-40c 4e-16, G-41 "
                  "1.4e-6; G-42 5.13e-10 and 5.31e-10 against v1.7.0's 7.12e-10 and 7.65e-10; "
                  "G-43 1.2e-8 (D60); G-44 6.7e-5 (D59), both species recorded (N-229)"),
    Artefact("the background with the neutrinos, and v1.7.0's photons-only controls", "S", "v1.8.0",
             module="functions.background.flrw",
             objects=("with_neutrinos", "N_EFF", "PLANCK_MODEL_PHOTONS", "LCDM_MODEL_PHOTONS"),
             script="scripts/check_photons_only_containment.py",
             tests=("test_the_released_backgrounds_carry_the_neutrinos",
                    "test_the_route_refuses_neutrinos_it_was_not_given",
                    "test_without_neutrinos_their_rows_are_absent"),
             note="z_eq 3402.9 on Planck, as CAMB and CLASS give it; G-38 (D58): 4481 Planck and "
                  "4563 LCDM modes bit for bit against v1.7.0's code with the neutrinos off, "
                  "and 18 of 18 records on a predecessor's route and Einstein-de Sitter's"),
    Artefact("the drift rows from Legendre coefficients (T-226)", "S", "v1.8.0",
             module="functions.spectra.drift_control",
             objects=("legendre_coefficients", "drift_rows"),
             script="scripts/diagnostic_d55_the_seamless_ladder.py",
             tests=("test_the_legendre_route_is_the_pstf_route_and_holds_where_it_overflows",),
             note="D55's control converged at every rung, top rung tested, to rank 764, 779 "
                  "and 480 on Planck, LCDM and Einstein-de Sitter"),
]

#: What each release is waiting on, beyond its own artefacts.
GATES: dict[str, tuple[str, ...]] = {
    "v1.1.0": ("none. Tagged at the last commit whose content was "
               "v1.1.0 --- NOT at the tip, which has moved on to "
               "v1.2.0 and would mislabel the tree",),
    "v1.2.0": ("none. Criterion 5b closed 2026-10-15 under decision S4c: "
               "gated on (102) against (177)-(179) at 9.5e-06 against 1e-03, "
               "with CAMB and CLASS reported alongside as context",),
    "v1.4.0": ("none. The registered test of sec:a3-construction passes: "
               "(e), (f), (g1) and (g2) on F9 and D46",),
    "v1.5.0": ("none. The registered test of sec:a5-construction passes: "
               "(e), (f), (g1) and (h) to (m), (i) as restated, on F9, D46 "
               "and D47",),
    "v1.5.1": ("none. The registered test of sec:release-v151 passes: "
               "(i) as restated, (ii) to (iv), on D48, D46 and D47, with "
               "every gate of v1.5.0 keeping its verdict",),
    "v1.6.0": ("none. The registered test of sec:v160-construction passes: "
               "(n) to (w), scored by supplement v1.6.14 on D49 to D53 and gate (o); "
               "D48's score (ii) fails on two low-k modes, a stated limit (T-222)",),
    "v1.7.0": ("none. The registered test of sec:v170-construction passes: "
               "(x), (o), (y), (z1) and (z2), scored by supplement v1.7.5 on D48 to D56; "
               "D55's top rung is not tested for truncation, a stated limit (T-226)",),
}

#: **The R -> S promotion is part of the release act, not a follow-up.**
#: S27 defines S as "in a tagged release, hashed, cited", so the release
#: commit declares it and the tag points at that commit. Leaving it until
#: after the tag puts the tagged tree one rung below the release it is.
#: `tests/test_readme_artefacts.py` catches the gap: a README saying
#: "Released as vX" while the status still reads R fails, which is how
#: this step was found missing from the v1.2.0 sequence.
RUNG_NAMES = {"P": "prototype", "C": "proof of concept",
              "R": "release candidate", "S": "shipped"}


def _run_all_scripts() -> set[str]:
    """The scripts `run_all.py` actually runs, read out of it rather than assumed."""
    text = (ROOT / "scripts" / "run_all.py").read_text(encoding="utf-8")
    # `[^"]*` because a stage may carry arguments --- F9 is wired as
    # `... --replot`, its expensive half deliberately outside the harness. The
    # pattern used to require the closing quote immediately after `.py`, which
    # silently reported a wired script as unwired and so **failed a rung for a
    # punctuation reason**. A gate that fails on syntax rather than substance
    # teaches people to dismiss it.
    return set(re.findall(r'"(scripts/[A-Za-z0-9_]+\.py)[^"]*"', text))


def _test_names() -> set[str]:
    names: set[str] = set()
    for path in (ROOT / "tests").glob("test_*.py"):
        names |= set(re.findall(r"^def (test_[A-Za-z0-9_]+)",
                                path.read_text(encoding="utf-8"), re.M))
    return names


def verify(artefacts: list[Artefact]) -> list[str]:
    """Every claim that can be checked, checked. Returns the failures."""
    failures: list[str] = []
    wired, tests = _run_all_scripts(), _test_names()

    for art in artefacts:
        if art.module:
            try:
                module = importlib.import_module(art.module)
            except Exception as exc:                      # noqa: BLE001
                failures.append(f"{art.name}: {art.module} does not import ({exc})")
                module = None
            if module is not None:
                for obj in art.objects:
                    if not hasattr(module, obj):
                        failures.append(f"{art.name}: {art.module} has no {obj!r}")
        for test in art.tests:
            if test not in tests:
                failures.append(f"{art.name}: no test named {test!r}")
        if art.script and not (ROOT / art.script).exists():
            failures.append(f"{art.name}: {art.script} does not exist")
        # The rung's own condition: R and S mean the harness runs it.
        if art.rung in ("R", "S") and art.script and art.script not in wired:
            failures.append(
                f"{art.name}: claims rung {art.rung} but {art.script} is not in "
                "run_all.py --- that is the rung's definition, not a formality")
        # C means there is a check in tests/ that is not the artefact itself.
        if art.rung == "C" and not art.tests:
            failures.append(
                f"{art.name}: claims rung C with no test named. A proof of "
                "concept is a number checked against something it did not come "
                "from; without that it is a prototype")
    return failures


def _version_key(release: str) -> tuple[int, ...]:
    return tuple(int(part) for part in release.lstrip("v").split("."))


def releases(artefacts: list[Artefact]) -> list[str]:
    """Every release an artefact or a gate names, in version order (T-221)."""
    return sorted({a.release for a in artefacts} | set(GATES), key=_version_key)


def render(artefacts: list[Artefact]) -> str:
    lines = [
        "# Release status — where every artefact is on the ladder",
        "",
        "**Generated by `scripts/make_release_status.py`. Do not edit by hand.**",
        "",
        "Decision **S27**'s four rungs. The rung is declared in the script and the",
        "evidence for it is verified there: a claim whose module, object, test or",
        "harness entry is missing fails the script instead of appearing here.",
        "",
        "| rung | means |",
        "|---|---|",
        "| **P** | prototype — it runs and produces a number; no claim attaches |",
        "| **C** | proof of concept — checked against something it did not come from, with a negative control, in `tests/` |",
        "| **R** | release candidate — in `run_all.py`, portable, manifested, claims generated rather than typed |",
        "| **S** | shipped — in a tagged release, hashed, cited |",
        "",
    ]
    # **v1.3.0 was missing from this tuple until 2026-10-20 (T-87)**, so
    # the generated file had no v1.3.0 section at all while the tree was
    # v1.3.0-dev with D9-D17, S40-S45 and T-51..T-96 landed. A generator
    # that cannot emit a release is a register that silently omits it.
    # **v1.4.0 was missing from this tuple until 2026-11-24**, T-87's class
    # again: F11 was declared at v1.4.0 and the generated file never showed it.
    # **v1.5.1 was missing from it until its release commit (T-221)**, the
    # third time: its row went to R and then S and the file showed neither.
    # So the tuple is gone. The releases are read from the register they
    # render, every release an artefact or a gate names, in version order.
    for release in releases(artefacts):
        here = [a for a in artefacts if a.release == release]
        if not here:
            continue
        counts = {r: sum(1 for a in here if a.rung == r) for r in "PCRS"}
        tally = ", ".join(f"{counts[r]}×{r}" for r in "SRCP" if counts[r])
        lines += [f"## {release} — {tally}", ""]
        for gate in GATES.get(release, ()):
            lines.append(f"- **Gate:** {gate}")
        if GATES.get(release):
            lines.append("")
        lines += ["| | artefact | evidence |", "|---|---|---|"]
        for art in sorted(here, key=lambda a: "SRCP".index(a.rung)):
            evidence = []
            if art.module:
                evidence.append(f"`{art.module}`")
            if art.script:
                evidence.append(f"`{art.script}`")
            for test in art.tests:
                evidence.append(f"`{test}`")
            if art.note:
                evidence.append(art.note)
            for block in art.blocks:
                evidence.append(f"**blocked:** {block}")
            lines.append(f"| **{art.rung}** | {art.name} | "
                         + "; ".join(evidence) + " |")
        lines.append("")

    lines += [
        "## How to read this",
        "",
        "A release is ready when every artefact in its scope is at **R** and its",
        "gates are clear. That is a question the tree can answer; *is it done* is",
        "not, which is why S27 exists.",
        "",
        "**Demotion is normal.** Finding **T-24** moved the CDM-frame closure",
        "from C back to P and it re-entered at C with a different test — one that",
        "asserts the closure holds for *every* convention, so it can never again",
        "be cited as evidence for one. A ladder with no demotions on it is a",
        "ladder nobody is using.",
        "",
        "**Nothing sits at R with an unresolved convention beneath it.** The rule",
        "was broken for a day and the tree said so: F2, F5 and F7 reached R while",
        "C3.5 still read *stipulated*, and `RELEASE-STATUS` declared both at once",
        "--- finding **T-40**. It is closed now, and closed in two halves because",
        "C3.5 had been two questions under one name. **\\lambda**, the",
        "rank-dependent rescaling, is fixed by physics: cold dark matter falls",
        "into a potential well, so gravity does positive work on it, and that",
        "relative sign between a rank-0 potential and a rank-1 velocity cannot",
        "cancel. **s_Q**, the sign of a scalar's own mode coefficient, is fixed",
        "by nothing --- it carries one factor in the scalar, its gradient and its",
        "second gradient alike, so it cancels from every ratio. Stipulating it is",
        "correct and the sheet's *not fixed by any source* was right all along.",
        "Both halves are asserted in `tests/test_frames.py`, the first with a",
        "control that climbs out of the well.",
        "",
        "**The normative sheet still says *stipulated*, and this bundle cannot",
        "change it.** `provenance/conventions.md` is generated by",
        "`scripts/sync_conventions.py` from the project's sheet, which lives",
        "outside this repository; hand-editing the copy is the drift that script",
        "exists to prevent. The replacement wording is the PI's to apply at the",
        "source, and until it is, the copy here will keep reading *stipulated*",
        "while the tests say otherwise. That gap is visible rather than silent,",
        "which is the most this bundle can do about a file it does not own.",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    failures = verify(ARTEFACTS)
    if failures:
        print(f"FAIL  {len(failures)} unsupported rung claim(s):")
        for f in failures:
            print(f"      {f}")
        print()
        print("      A rung is a measurement. Fix the evidence or lower the rung.")
        return 1

    out = ROOT / "provenance" / "RELEASE-STATUS-v1.md"
    out.write_text(render(ARTEFACTS), encoding="utf-8", newline="\n")
    counts = {r: sum(1 for a in ARTEFACTS if a.rung == r) for r in "SRCP"}
    print(f"wrote {out.relative_to(ROOT)}      "
          + ", ".join(f"{counts[r]} at {r} ({RUNG_NAMES[r]})" for r in "SRCP"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
