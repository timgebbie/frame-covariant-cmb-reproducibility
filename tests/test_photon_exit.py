r"""v1.5.1: the photons' exit decided over a period (T-217, sec:release-v151).

**The helper**, on a system whose answer is known: a share that oscillates
about a decaying mean leaves at the mean's crossing whatever its phase, where
the instant's crossing moves with the phase.

**The score**, on F9's Planck environment. (i) The exit no longer depends on
the oscillation: from $k=899$ to $901$, where it fell at $0.113$ or near
$0.22$ by the last bit, it moves smoothly. (ii) Against photons kept in the
constraints to $\eta_0$, the transfer moves by less than `EXIT_TOLERANCE` of
its maximum, on a sample including $k=850$ to $920$ and both sides of the
place, $k=880.5$, where the period mean's slower modulation moves the exit.
(iii) is gate (k) at $k=900$, in `test_transition_line_of_sight.py`.
"""

from __future__ import annotations

import functools
import math

import numpy as np
import pytest

import functions.spectra.two_frame as two_frame
from functions.background.flrw import PLANCK_H, PLANCK_MODEL_PHOTONS, PLANCK_OMEGA_B_H2
from functions.spectra.decoupling import F2_ANISOTROPIC, F2_POLARISED
from functions.spectra.line_of_sight import kernel_set, three_slots
from functions.spectra.photon_exit import EXIT_TOLERANCE, PHOTON_EXIT_FRACTION, integrate_to_exit
from functions.spectra.transfer import shape_parameter

ELLS = np.array([2, 10, 60, 220, 540, 810, 1100])


# ---- the helper ------------------------------------------------------------

OMEGA, DECAY, DEPTH = 40.0, 0.5, 0.9


def _toy(phase, fraction=0.05, x_end=12.0):
    """A rotation at OMEGA carries the phase; the share is exp(-DECAY x) (1 + DEPTH cos)."""
    def rhs(x, y):
        return np.array([-OMEGA * y[1], OMEGA * y[0]])

    def share(x, ys):
        return np.exp(-DECAY * x) * (1.0 + DEPTH * ys[0])

    y0 = np.array([math.cos(phase), math.sin(phase)])
    return integrate_to_exit([(rhs, x_end / 4), (rhs, x_end)], 0.0, y0, share=share,
                             eta_of_x=float, x_of_eta=np.asarray, k=OMEGA,
                             fraction=fraction, rtol=1e-10, atol=1e-12)


def test_the_exit_is_the_means_crossing_whatever_the_phase():
    r"""The period mean of $e^{-\lambda x}(1+0.9\cos)$ is
    $e^{-\lambda x}(1-e^{-\lambda T})/\lambda T$ up to a ripple of relative size
    $0.9\lambda/\omega$, which moves the crossing by $0.9/\omega$, a seventh of
    a period, whatever $\lambda$ is. The instant's crossing is a trough, where
    $0.1e^{-\lambda x}=f$, $\ln10/\lambda$ earlier, and it moves by a whole
    period with the phase."""
    period = 2 * math.pi / OMEGA
    mean_crossing = math.log((1 - math.exp(-DECAY * period)) / (DECAY * period * 0.05)) / DECAY
    exits = np.array([_toy(p)[1] for p in np.linspace(0.0, 2 * math.pi, 17)])
    assert np.all(np.abs(exits - mean_crossing) < 0.9 / OMEGA * 1.1), exits - mean_crossing
    x = np.linspace(0.0, 12.0, 2_000_001)
    instants = [x[np.argmax(np.exp(-DECAY * x) * (1 + DEPTH * np.cos(OMEGA * x + p)) < 0.05)]
                for p in np.linspace(0.0, 2 * math.pi, 17)]
    assert max(instants) < mean_crossing - 4.0 and max(instants) - min(instants) > 0.9 * period


def test_the_exit_is_continuous_in_the_phase():
    """Where the instant's exit jumps by a period, the mean's moves by 1e-4 of one."""
    exits = np.array([_toy(p)[1] for p in np.linspace(0.0, 0.2, 21)])
    assert np.max(np.abs(np.diff(exits))) < 1e-4 * 2 * math.pi / OMEGA * 10


def test_the_runs_end_at_the_exit_and_carry_its_state():
    runs, x_exit = _toy(0.3)
    index, x0, x1, sol = runs[-1]
    assert (index, x1, sol.status) == (1, x_exit, 1)
    assert sol.t[-1] == x_exit
    assert np.allclose(sol.y[:, -1], sol.sol(x_exit), rtol=0, atol=1e-13)
    assert np.allclose(sol.y[:, -1], [math.cos(OMEGA * x_exit + 0.3),
                                      math.sin(OMEGA * x_exit + 0.3)], atol=1e-8)
    assert runs[0][2] == pytest.approx(3.0) and runs[0][3].status == 0


def test_no_fraction_keeps_the_photons_to_the_end():
    runs, x_exit = _toy(0.3, fraction=0.0)
    assert x_exit is None
    assert [r[0] for r in runs] == [0, 1] and runs[-1][2] == pytest.approx(12.0)


# ---- the score, on the solved potential ------------------------------------

def _planck(path):
    bg = PLANCK_MODEL_PHOTONS
    f_2, transition = (F2_POLARISED, "held") if path == "held" else (F2_ANISOTROPIC, "a5")
    return two_frame.build_environment(
        1500.0, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda, omega_r=bg.omega_r,
        omega_b_h2=PLANCK_OMEGA_B_H2, transfer_gamma=shape_parameter(bg.omega_m, PLANCK_H),
        hubble_h=PLANCK_H, line_of_sight_weight="printed", acoustic_start="radiation era",
        potential="solved", f_2=f_2, transition=transition)


@pytest.fixture(scope="module")
def held():
    return _planck("held")


@pytest.fixture(scope="module")
def a5():
    return _planck("a5")


def test_the_exit_moves_smoothly_where_it_fell_by_the_last_bit(held):
    """Score (i) where T-217 was found: 0.3764 to 0.3758 over k = 899 to 901."""
    ks = np.arange(899.0, 901.01, 0.25)
    exits = np.array([two_frame.mode_history(k, held).solved.eta_exit for k in ks])
    assert np.all(np.abs(np.diff(exits)) < 1e-4), exits
    assert exits[0] == pytest.approx(0.3764, abs=2e-4)
    assert exits[-1] == pytest.approx(0.3758, abs=2e-4)


def _transfers(env, k, fraction=None):
    solve_mode, solve_transition = two_frame.solve_mode, two_frame.solve_transition
    if fraction is not None:
        two_frame.solve_mode = functools.partial(solve_mode, exit_fraction=fraction)
        two_frame.solve_transition = functools.partial(solve_transition, exit_fraction=fraction)
    try:
        kern = kernel_set(ELLS, k, eta=env.eta, eta_0=float(env.background.eta_0))
        out = []
        for cs in two_frame.covariant_coefficient_sets(k, env):
            sources, damping = two_frame.line_of_sight_inputs(k, cs, env)
            out.append(three_slots(kern, sources).transfer(damping))
        return out
    finally:
        two_frame.solve_mode, two_frame.solve_transition = solve_mode, solve_transition


@pytest.mark.parametrize("path, k", [("held", 850.0), ("held", 880.4), ("held", 880.6),
                                     ("held", 900.0), ("held", 920.0),
                                     ("a5", 30.0), ("a5", 150.0)])
def test_the_exit_costs_the_transfer_less_than_the_tolerance(held, a5, path, k):
    """Score (ii): the exit against the photons kept to eta_0, both frames."""
    env = held if path == "held" else a5
    for got, kept in zip(_transfers(env, k), _transfers(env, k, fraction=0.0)):
        assert np.max(np.abs(got - kept)) < EXIT_TOLERANCE * np.max(np.abs(kept))


def test_the_fraction_is_the_supplements():
    assert PHOTON_EXIT_FRACTION == 1e-4 and EXIT_TOLERANCE == 1e-4


def test_a_window_past_the_end_decides_nothing():
    """T-222: a share that falls below the fraction only in the last, cut-short
    period is no exit; the photons stay to the end."""
    # Whole windows' means stay above 0.0505 to x_end = 6; the last, cut-short
    # windows dip below it for some phases.
    for phase in np.linspace(0.0, 2 * math.pi, 9)[:-1]:
        runs, x_exit = _toy(phase, fraction=0.0505, x_end=6.0)
        assert x_exit is None, phase


@pytest.mark.parametrize("path", ["held", "a5"])
def test_an_exit_leaves_a_whole_period_before_eta_0(held, a5, path):
    """T-222: where an exit is decided, the period it was read over ends by eta_0;
    D48's two low-k modes keep their photons to eta_0 and match the reference."""
    env = held if path == "held" else a5
    eta_0 = float(env.background.eta_0)
    for k in (2.5, 3.063, 3.398, 4.5, 5.0, 8.0, 30.0):
        exit_ = two_frame.mode_history(k, env).solved.eta_exit
        assert exit_ == eta_0 or exit_ + 2 * math.pi / k <= eta_0 + 1e-12, (k, exit_)
    for k in (3.063, 3.398):
        for got, kept in zip(_transfers(env, k), _transfers(env, k, fraction=0.0)):
            assert np.array_equal(got, kept)
