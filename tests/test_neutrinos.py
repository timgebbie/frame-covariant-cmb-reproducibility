"""v1.8.0's neutrinos in the solve (`sec:v180-construction`): their rows, start, stress and exit."""

import math

import numpy as np
import pytest

from functions.background.flrw import (
    CDM_MODEL, LCDM_MODEL, PLANCK_H, PLANCK_MODEL, PLANCK_MODEL_PHOTONS, PLANCK_OMEGA_B_H2,
)
from functions.spectra import transition as tr
from functions.spectra import two_frame as tf
from functions.spectra.radiation_era import solve_mode


def _env(bg, **options):
    return tf.build_environment(
        1500.0, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda, omega_r=bg.omega_r,
        nu_fraction=bg.nu_fraction, omega_b_h2=PLANCK_OMEGA_B_H2, hubble_h=PLANCK_H,
        acoustic_start="radiation era", potential="solved", transition="a5", **options)


@pytest.fixture(scope="module")
def env():
    return _env(PLANCK_MODEL)


def _solve(env, k, eta, **options):
    kp_at, a_read_end = tf._kappa_prime_at(env, tr.READ_END)
    return tr.solve_transition(k, env.background, eta, phi_i=tf.SOLVED_PHI_I, eta_i=env.eta_i,
                               eta_star=float(env.eta_star), kappa_prime_at=kp_at,
                               a_read_end=a_read_end, omega_b_h2=env.omega_b_h2,
                               f_2=env.f_2, **options)


def _start(env, k, neutrinos="free"):
    kp_at, _ = tf._kappa_prime_at(env, tr.READ_END)

    def kpa(a):
        kp, dkp = kp_at(a)
        return float(kp), float(dkp)

    bg = env.background
    mode = tr._Mode(k, bg, env.omega_b_h2, env.f_2, True, tr.STEP_TWO_ELL_MAX, bg.eta_of_a,
                    neutrinos=neutrinos)
    y = tr._start_with_neutrinos(mode, bg, k, env.eta_i, tf.SOLVED_PHI_I, kpa, "trajectory")
    a = float(bg.a_of_eta(env.eta_i))
    _, f = mode.tight(a, y, *kpa(a), "trajectory")
    return mode, a, f


def test_without_neutrinos_their_rows_are_absent():
    """G-38's construction: no neutrinos, or no gravity, and the state is v1.7.0's."""
    for bg, gravity in ((PLANCK_MODEL_PHOTONS, True), (CDM_MODEL, True), (PLANCK_MODEL, False)):
        mode = tr._Mode(30.0, bg, PLANCK_OMEGA_B_H2, 0.9, gravity, 32, bg.eta_of_a)
        assert mode.nn == 0
    assert tr._Mode(30.0, PLANCK_MODEL, PLANCK_OMEGA_B_H2, 0.9, True, 32,
                    PLANCK_MODEL.eta_of_a).nn == 33


@pytest.mark.parametrize("k", [0.05, 30.0, 1500.0])
def test_the_start_lies_on_both_constraints_with_the_stress(env, k):
    """Exact on the energy constraint; (Phi_A+Phi_H)/Phi_A = -2/5 f_nu (G-40a); R = -5/3 (G-40c)."""
    mode, a, f = _start(env, k)
    assert abs(float(mode.energy_residual(a, f))) < 1e-14
    stress = float((f["phi_a"] + f["phi_h"]) / f["phi_a"])
    target = -0.4 * env.background.nu_fraction
    assert abs(stress - target) < 1e-3 * abs(target)
    bg = env.background
    h = float(bg.conformal_hubble(a))
    o_r, o_m, o_l = bg.omega_r / a**4, bg.omega_m / a**3, bg.omega_lambda
    curvature = float(f["phi_h"]) + 2.0 / 3.0 * (float(f["phi_h_prime"]) / h
                                                - float(f["phi_a"])) / ((4.0 / 3.0 * o_r + o_m)
                                                                       / (o_r + o_m + o_l))
    assert curvature == pytest.approx(-5.0 / 3.0, rel=1e-12)
    assert float(f["phi_a"]) == pytest.approx((10.0 / 9.0) / (1.0 + 4.0 / 15.0 * bg.nu_fraction),
                                              rel=2e-3)


def test_the_fluid_carries_no_stress(env):
    """The recorded first step: monopole and dipole alone, so the potentials are equal."""
    mode, a, f = _start(env, 30.0, neutrinos="fluid")
    assert mode.nn == 2
    assert abs(float((f["phi_a"] + f["phi_h"]) / f["phi_a"])) < 1e-6


def test_an_earlier_start_changes_nothing_at_eta_star(env):
    """G-39 on the lowest mode, at eta_i and eta_i/2: a decaying admixture, not a growing one."""
    eta = np.array([float(env.eta_star), float(env.background.eta_0)])
    kp_at, a_read_end = tf._kappa_prime_at(env, tr.READ_END)
    values = []
    for d in (1, 2):
        m = tr.solve_transition(0.05, env.background, eta, phi_i=tf.SOLVED_PHI_I,
                                eta_i=env.eta_i / d, eta_star=float(env.eta_star),
                                kappa_prime_at=kp_at, a_read_end=a_read_end,
                                omega_b_h2=env.omega_b_h2, f_2=env.f_2)
        values.append(float(m.phi_a[0]))
    assert abs(values[1] - values[0]) < 1e-5 * abs(values[0])


def test_the_neutrinos_leave_no_earlier_than_the_photons(env):
    eta = np.linspace(float(env.eta[0]), float(env.background.eta_0), 50)
    m = _solve(env, 300.0, eta)
    assert m.eta_exit_nu >= m.eta_exit
    kept = _solve(env, 300.0, eta, nu_exit_fraction=0.0)
    assert kept.eta_exit_nu == pytest.approx(float(env.background.eta_0))
    assert abs(float(m.energy_residual_star)) < 1e-9


def test_the_route_refuses_neutrinos_it_was_not_given():
    """The released route needs their share named; the predecessors' routes carry none."""
    bg = PLANCK_MODEL
    with pytest.raises(ValueError, match="nu_fraction"):
        tf.build_environment(100.0, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda,
                             omega_r=bg.omega_r, omega_b_h2=PLANCK_OMEGA_B_H2, hubble_h=PLANCK_H)
    with pytest.raises(ValueError, match="released route alone"):
        tf.build_environment(100.0, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda,
                             omega_r=bg.omega_r, nu_fraction=bg.nu_fraction,
                             omega_b_h2=PLANCK_OMEGA_B_H2, hubble_h=PLANCK_H,
                             acoustic_start="radiation era", potential="solved",
                             transition="held")
    with pytest.raises(ValueError, match="no neutrinos"):
        solve_mode(30.0, LCDM_MODEL, np.array([0.1, 3.0]), eta_i=1e-5, eta_star=0.07,
                   eta_couple=0.42)
