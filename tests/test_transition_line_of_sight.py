r"""v1.5.0, step 3: A-5 through the line of sight, gates (k) and (e), and the restated (g2).

**(k), the predecessor.** With $\bar f_2=0$, the slip held at zero, the pair
held from $6\eta_*$ and the factor applied --- `transition="held"` with the
factor's $f_2$ of step 2 --- the construction returns the transfer of the step
before it to $10^{-10}$. The reference below was computed on the step-2 tree
(`a5-build` at `d11abfe`, the merge of supplement v1.5.2), F9's Planck
environment, before any of step 3 existed: it is a record, not a recomputation.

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
    PLANCK_MODEL,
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
#: Gate (k)'s points. Each is one where the solved potential's photon exit is
#: decided by the physics and not by the last bit (T-217): between k ~ 899 and
#: 901 the photons' envelope grazes the exit fraction, the exit falls at
#: eta = 0.113 or near 0.22 by rounding, and the transfer moves by 1.2e-4 of
#: its maximum, which a record kept to 1e-10 cannot survive on another machine.
#: `test_each_point_takes_one_exit` holds the choice.
K = (30.0, 150.0, 400.0, 910.0, 1400.0)

#: T_l(k) on the step-2 tree, both frames (gate (k)'s reference).
STEP_TWO = {
    ("newtonian", 30.0): (0.022748126732870366, 0.013224979573613158, -0.0035721854998017376, -6.439336313564761e-60, 0.0, 0.0, 0.0),
    ("cdm", 30.0): (0.022748126732870733, 0.013224979573613311, -0.0035721854998016964, -6.43933631356476e-60, 0.0, 0.0, 0.0),
    ("newtonian", 150.0): (0.000696756802177171, -0.0001469839881722897, -0.0011468292482502943, 9.455251644719272e-05, -2.1453040343764173e-15, 5.186928710476194e-120, 4.706749411402439e-287),
    ("cdm", 150.0): (0.0006967568021771479, -0.00014698398817224287, -0.0011468292482502826, 9.455251644725796e-05, -2.1453040343764173e-15, 5.18692871047619e-120, 4.706749411402437e-287),
    ("newtonian", 400.0): (0.0002924352332427638, 0.00017595465327568293, 0.0004156513818009349, 0.00016411171405885308, -0.00037182103878016256, -0.00019024200256786487, -0.0004105345813191424),
    ("cdm", 400.0): (0.00029243523324468297, 0.00017595465327673, 0.00041565138180138565, 0.00016411171405905227, -0.00037182103878003023, -0.0001902420025678518, -0.00041053458131912397),
    ("newtonian", 910.0): (3.347945054960365e-05, 1.842142259961656e-05, 3.917476971077249e-06, 7.3862426816432815e-06, 2.0644369199146786e-06, -5.213362192608071e-06, 5.503930243357026e-06),
    ("cdm", 910.0): (3.3479450550511046e-05, 1.842142259976651e-05, 3.917476971141592e-06, 7.386242681663867e-06, 2.0644369199295546e-06, -5.213362192605646e-06, 5.503930243372077e-06),
    ("newtonian", 1400.0): (1.0266978042552043e-05, 5.0150349762373e-06, 1.994073627922365e-06, 8.796964900355164e-07, 4.0474533673512067e-07, 2.2847970599654224e-07, 1.4409623980793437e-07),
    ("cdm", 1400.0): (1.026697804275728e-05, 5.01503497653403e-06, 1.994073628066033e-06, 8.796964901209769e-07, 4.0474533679457047e-07, 2.284797060481845e-07, 1.4409623983010723e-07),
}


def _planck(**options):
    bg = PLANCK_MODEL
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
    depend on which side of a grazing exit a machine's rounding falls."""
    exits = [mode_history(k * (1.0 + e), predecessor).solved.eta_exit
             for e in (-1e-9, 0.0, 1e-9)]
    assert max(exits) - min(exits) < 1e-6, (k, exits)


def test_a_grazing_exit_is_seen():
    """The control: at k = 900 the exit is decided by the last bit, which is
    why the gate does not score there."""
    env = _planck(f_2=F2_POLARISED, transition="held")
    exits = [mode_history(900.0 * (1.0 + e), env).solved.eta_exit
             for e in (-1e-9, -1e-10, 0.0, 1e-10, 1e-9)]
    assert max(exits) - min(exits) > 1e-2, exits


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
    (PLANCK_MODEL.omega_r, "released"),   # Planck, the released potential asked for (F10)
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
    bg = PLANCK_MODEL if omega_r > 0.0 else CDM_MODEL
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
