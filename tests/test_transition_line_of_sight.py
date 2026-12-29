r"""v1.5.0, step 3: A-5 through the line of sight, gates (k) and (e), and the restated (g2).

**(k), the predecessor.** With $\bar f_2=0$, the slip held at zero, the pair
held from $6\eta_*$ and the factor applied --- `transition="held"` with the
factor's $f_2$ of step 2 --- the construction returns the transfer of the step
before it to $10^{-10}$. The reference below was computed on the step-2 tree
(`a5-build` at `d11abfe`, the merge of supplement v1.5.2), F9's Planck
environment, before any of step 3 existed: it is a record, not a recomputation.
v1.5.1 corrects the photons' exit in that step as well (`photon_exit`,
sec:release-v151), so the record was made again on the same tree with the
corrected exit applied to it and nothing else: the exit is the one change the
patch makes to the step before it.

**(e), the frames.** Under A-5 the Doppler slot reads the baryons' own velocity
and the boost moves it as it moves the photons' dipole, so $\hat v_B+C_2$ stays
invariant; the fourth slot reads $\tau_2$, which a first-order boost leaves
unmoved, so its two frames are one array.
"""

from __future__ import annotations

import numpy as np
import pytest

from functions.background.flrw import (
    CDM_MODEL,
    PLANCK_H,
    PLANCK_MODEL_PHOTONS,
    PLANCK_OMEGA_B_H2,
)
from functions.spectra.decoupling import F2_ANISOTROPIC, F2_POLARISED
from functions.spectra.line_of_sight import kernel_set, three_slots
from functions.spectra.transfer import shape_parameter
from functions.spectra.two_frame import (
    _released_potential,
    build_environment,
    covariant_coefficient_sets,
    line_of_sight_inputs,
    mode_history,
)

ELLS = np.array([2, 10, 60, 220, 540, 810, 1100])
#: Gate (k)'s points. k = 900 is scored beside 910 (score (iii) of
#: sec:release-v151): up to v1.5.0 the exit there fell in a trough a sliver of
#: a period wide, at eta = 0.113 or near 0.22 by the last bit (T-217), and the
#: transfer moved by 1.2e-4 of its maximum. Decided over a period, it falls at
#: 0.376 on every machine. `test_each_point_takes_one_exit` holds that.
K = (30.0, 150.0, 400.0, 900.0, 910.0, 1400.0)

#: T_l(k) on the step-2 tree with v1.5.1's exit, both frames (gate (k)'s reference).
STEP_TWO = {
    ("newtonian", 30.0): (0.022748135274903658, 0.013224985159737421, -0.0035721825466362845, -6.43933631361668e-60, 0.0, 0.0, 0.0),
    ("cdm", 30.0): (0.022748135274903825, 0.013224985159737489, -0.003572182546636278, -6.43933631361668e-60, 0.0, 0.0, 0.0),
    ("newtonian", 150.0): (0.0006967569014851804, -0.00014698392685536714, -0.0011468291609924492, 9.455257645250713e-05, -2.1453040343853847e-15, 5.186928710348985e-120, 4.706749411368936e-287),
    ("cdm", 150.0): (0.000696756901486147, -0.0001469839268549058, -0.0011468291609922701, 9.455257645256535e-05, -2.145304034385385e-15, 5.1869287103489854e-120, 4.706749411368935e-287),
    ("newtonian", 400.0): (0.00029243529811280827, 0.0001759545290657921, 0.00041565105115370395, 0.00016411154376042765, -0.0003718205125476092, -0.00019023987315823452, -0.0004105361517229516),
    ("cdm", 400.0): (0.00029243529811401716, 0.00017595452906638725, 0.0004156510511540185, 0.00016411154376059332, -0.0003718205125475206, -0.00019023987315820265, -0.00041053615172293703),
    ("newtonian", 900.0): (3.5610926380939345e-05, 2.0056905520500514e-05, 2.6873574919392193e-06, 7.729086487924071e-06, 4.175537564638951e-06, 3.3451709083016025e-07, 1.1364693921304763e-06),
    ("cdm", 900.0): (3.5610926380742115e-05, 2.0056905520366148e-05, 2.6873574918679466e-06, 7.729086487925788e-06, 4.1755375646132895e-06, 3.3451709082408723e-07, 1.1364693921596606e-06),
    ("newtonian", 910.0): (3.3479550282822784e-05, 1.8421434005935108e-05, 3.91740184613895e-06, 7.386064151593769e-06, 2.0644913338969207e-06, -5.213023589842484e-06, 5.502617698199839e-06),
    ("cdm", 910.0): (3.34795502838903e-05, 1.842143400618241e-05, 3.917401846176528e-06, 7.386064151641261e-06, 2.064491333910952e-06, -5.213023589873819e-06, 5.502617698180433e-06),
    ("newtonian", 1400.0): (1.0267044752154023e-05, 5.015083648358792e-06, 1.994140967815037e-06, 8.795519671004345e-07, 4.047137754071188e-07, 2.2832765567331046e-07, 1.441071336522994e-07),
    ("cdm", 1400.0): (1.0267044752798818e-05, 5.0150836488552505e-06, 1.9941409679739936e-06, 8.79551967160152e-07, 4.0471377546497345e-07, 2.2832765571920646e-07, 1.441071336690993e-07),
}


def _planck(**options):
    bg = PLANCK_MODEL_PHOTONS
    return build_environment(
        1500.0, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda, omega_r=bg.omega_r,
        omega_b_h2=PLANCK_OMEGA_B_H2, transfer_gamma=shape_parameter(bg.omega_m, PLANCK_H),
        hubble_h=PLANCK_H, line_of_sight_weight="printed", acoustic_start="radiation era",
        potential="solved", **options)


def _transfers(env, k):
    kern = kernel_set(ELLS, k, eta=env.eta, eta_0=float(env.background.eta_0))
    out = {}
    for name, cs in zip(("newtonian", "cdm"), covariant_coefficient_sets(k, env)):
        sources, damping = line_of_sight_inputs(k, cs, env)
        out[name] = three_slots(kern, sources).transfer(damping)
    return out


@pytest.fixture(scope="module")
def predecessor():
    return _planck(f_2=F2_POLARISED, transition="held")


@pytest.fixture(scope="module")
def a5():
    return _planck(f_2=F2_ANISOTROPIC, transition="a5")


@pytest.mark.parametrize("k", K)
def test_each_point_takes_one_exit(predecessor, k):
    """**T-217.** A gate point is well conditioned: the photons leave the
    constraint at one epoch under a change of k by 1e-9, so the record does not
    depend on how a machine's rounding meets an oscillation."""
    exits = [mode_history(k * (1.0 + e), predecessor).solved.eta_exit
             for e in (-1e-9, 0.0, 1e-9)]
    assert max(exits) - min(exits) < 1e-6, (k, exits)


def test_the_exit_at_900_is_no_longer_decided_by_the_last_bit(predecessor):
    """Score (iii)'s condition. Up to v1.5.0 these five modes left at 0.113 or
    near 0.22 by rounding; decided over a period they leave together."""
    exits = [mode_history(900.0 * (1.0 + e), predecessor).solved.eta_exit
             for e in (-1e-9, -1e-10, 0.0, 1e-10, 1e-9)]
    assert max(exits) - min(exits) < 1e-6, exits
    assert exits[2] == pytest.approx(0.376, abs=1e-3)


@pytest.mark.parametrize("k", K)
def test_the_predecessor_returns_the_step_before_it(predecessor, k):
    """Gate (k): to 1e-10 of each mode's largest transfer, in both frames."""
    got = _transfers(predecessor, k)
    for frame in ("newtonian", "cdm"):
        ref = np.array(STEP_TWO[frame, k])
        assert np.max(np.abs(got[frame] - ref)) <= 1e-10 * np.max(np.abs(ref))


@pytest.mark.parametrize("k", [30.0, 400.0, 1400.0])
def test_one_transfer_in_both_frames_under_a5(a5, k):
    r"""Gate (e) per mode: the two frames differ by rounding.

    The gap is $\sim10^{-16}$ in absolute terms, as on the predecessor's path,
    so it is held below $10^{-12}$ of the largest transfer at any of these modes
    (2.3e-2, at $k=30$); relative to a high-$k$ mode's own small maximum,
    rounding alone reaches $10^{-11}$ on both paths.
    """
    got = _transfers(a5, k)
    assert np.max(np.abs(got["newtonian"] - got["cdm"])) <= 1e-12 * 2.3e-2


def test_the_fourth_slot_is_one_array_in_both_frames(a5):
    newtonian, cdm = covariant_coefficient_sets(400.0, a5)
    assert newtonian.quadrupole is not None
    assert np.array_equal(newtonian.quadrupole, cdm.quadrupole)
    assert np.max(np.abs(newtonian.quadrupole)) > 0.0


def test_a5_reads_the_photons_and_the_baryons_and_applies_no_factor(a5):
    k = 400.0
    h = mode_history(k, a5)
    newtonian, _ = covariant_coefficient_sets(k, a5, )
    sources, damping = line_of_sight_inputs(k, newtonian, a5)
    assert damping == 1.0
    np.testing.assert_allclose(sources.v_hat_b, h.solved.v_b / k, rtol=0, atol=0)
    assert not np.allclose(h.v_b, h.tau_1)        # the slip: the two are not one
    np.testing.assert_allclose(newtonian.quadrupole, 0.1 * h.photon_quadrupole,
                               rtol=1e-15, atol=0)
    from functions.spectra.two_frame import _kappa_prime_at
    _, a_read = _kappa_prime_at(a5)
    past = np.asarray(a5.a) > a_read
    assert past.any() and not np.any(h.delta_t[past]) and not np.any(h.photon_quadrupole[past])
    assert np.all(np.isfinite(h.delta_t)) and np.all(np.isfinite(h.v_b))


def test_the_predecessor_is_selected_by_name_and_a5_needs_the_one_start():
    with pytest.raises(ValueError):
        build_environment(100.0, transition="a5")          # derived start
    with pytest.raises(ValueError):
        _planck(transition="pair")


def test_einstein_de_sitter_keeps_the_released_potential_under_a5():
    r"""The restated (g2): the potential bit for bit; the spectrum moves by A-5 alone.

    And the potential the photons feel through the transition is the same
    potential: the spline handed to them equals the environment's arrays on
    the grid.
    """
    held, a5 = (build_environment(
        1500.0, omega_m=CDM_MODEL.omega_m, omega_lambda=CDM_MODEL.omega_lambda,
        omega_r=0.0, omega_b_h2=0.0224, transfer_gamma=shape_parameter(1.0, 0.5),
        hubble_h=0.5, line_of_sight_weight="printed", acoustic_start="radiation era",
        potential="solved", transition=t) for t in ("held", "a5"))
    k = 200.0
    h_held, h_a5 = mode_history(k, held), mode_history(k, a5)
    for name in ("phi_a", "phi_h", "phi_a_prime", "phi_h_prime"):
        assert np.array_equal(getattr(h_held, name), getattr(h_a5, name)), name
    handed = _released_potential(a5.background, a5, a5.transfer_at(k))
    phi_a, phi_h_prime = handed(a5.eta, "eta")
    np.testing.assert_allclose(phi_a, h_a5.phi_a, rtol=1e-10, atol=1e-14)
    np.testing.assert_allclose(phi_h_prime, h_a5.phi_h_prime, rtol=0, atol=1e-8)
    assert not np.allclose(h_held.delta_t, h_a5.delta_t)


@pytest.mark.parametrize("omega_r, potential", [
    (0.0, "solved"),                      # Einstein-de Sitter: the released potential
    (PLANCK_MODEL_PHOTONS.omega_r, "released"),   # Planck, the released potential asked for (F10)
])
def test_a5_starts_the_photons_where_the_predecessor_does(omega_r, potential):
    r"""A-5 changes the photons' passage through the transition and nothing before it (T-213).

    Where the potential is handed to the photons, they start on the
    predecessor's adiabatic mode, the radiation era's wherever the background
    has radiation. Outside the horizon the two paths' $\delta T$ then agree at
    the history's first point, and at $\eta_*$ to the order of tight coupling
    there. Started on the matter era's mode on Planck, A-5's $\delta T$ was
    $4/3$ of the predecessor's at the start and 29% larger at $\eta_*$: the
    offset, $-\tfrac16\Phi_A(\eta_i)$, is a homogeneous solution of the driven
    pair and is carried outside the horizon unchanged.
    """
    bg = PLANCK_MODEL_PHOTONS if omega_r > 0.0 else CDM_MODEL
    h = PLANCK_H if omega_r > 0.0 else 0.5
    held, a5 = (build_environment(
        400.0, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda, omega_r=omega_r,
        omega_b_h2=PLANCK_OMEGA_B_H2, transfer_gamma=shape_parameter(bg.omega_m, h),
        hubble_h=h, line_of_sight_weight="printed", acoustic_start="radiation era",
        potential=potential, transition=t,
        f_2=F2_POLARISED if t == "held" else F2_ANISOTROPIC) for t in ("held", "a5"))
    i_star = int(np.argmin(np.abs(held.eta - held.eta_star)))
    for k in (0.5, 3.0):
        h_held, h_a5 = mode_history(k, held), mode_history(k, a5)
        assert h_a5.delta_t[0] == pytest.approx(h_held.delta_t[0], rel=1e-6), k
        assert h_a5.delta_t[i_star] == pytest.approx(h_held.delta_t[i_star], rel=1e-4), k


@pytest.mark.parametrize("key, value, transition", [
    ("factor", False, "held"), ("doppler", "photons", "a5"), ("quadrupole", False, "a5")])
def test_each_reading_of_a5_in_four_moves_the_transfer(predecessor, a5, key, value, transition):
    """The record's controls are connected: each moves the transfer, and one set
    on the wrong path raises rather than measuring the released configuration."""
    from functions.spectra import two_frame
    env = predecessor if transition == "held" else a5
    other = a5 if transition == "held" else predecessor
    k = 400.0
    base = _transfers(env, k)["newtonian"]
    two_frame.A5_READING[key] = value
    try:
        moved = _transfers(env, k)["newtonian"]
        with pytest.raises(ValueError):
            _transfers(other, k)
    finally:
        two_frame.A5_READING.clear()
    assert np.max(np.abs(moved - base)) > 1e-3 * np.max(np.abs(base))
