r"""v1.5.0, step 3: the tight-coupling transition (A-5), gates (i), (j) and (m).

`sec:a5-construction` registered these on 26 November 2026, before the build.
Each is scored against something the solve does not use: T-21's envelope and
the first-order damping rate, computed here by quadrature from $\kappa'(a)$;
the stress constraint's tight-coupling form in closed form; and the energy
constraint, which the solve never integrates.

**How (i) reads an amplitude.** With the potentials off, the photons are a
linear system, and the Wronskian of two independent solutions,
$W=(1+R)(\tau_0^{(1)}\tau_1^{(2)}-\tau_0^{(2)}\tau_1^{(1)})$, is the square of
the monopole's acoustic amplitude times a phase that does not change: for the
undamped pair (152)--(153) it is exactly conserved, so $\sqrt{W(\eta)/W(\eta_i)}$
is the hierarchy's amplitude divided by the undamped pair's, at every phase of
the oscillation and with no envelope to fit.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq

from functions.background.flrw import PLANCK_H, PLANCK_MODEL_PHOTONS, PLANCK_OMEGA_B_H2
from functions.spectra.acoustic import baryon_photon_ratio, common_start_eta
from functions.spectra.decoupling import (
    F2_ANISOTROPIC,
    F2_POLARISED,
    F2_TIGHT_COUPLING,
    RecombinationHistory,
)
from functions.spectra.radiation_era import solve_mode
from functions.spectra.scalar_spline import ScalarSpline
from functions.spectra.transition import (
    READ_END,
    SWITCH,
    read_end_scale_factor,
    solve_transition,
)
from functions.spectra.two_frame import SOLVED_PHI_I

K_MAX = 1500.0
COEFFICIENTS = {F2_ANISOTROPIC: "8/9", F2_POLARISED: "16/15", F2_TIGHT_COUPLING: "4/5"}

#: Gate (i)'s configuration (`sec:a5-construction`): k, and the epoch where
#: x = k/kappa' = 0.1 in units of eta_*, restated to the bundle's own kappa'.
#: The registration of 26 November put the epochs at 0.894, 0.827, 0.682 and
#: 0.565 eta_*, on a replica, and its exponents 0.0171, 0.0438, 0.0736 and
#: 0.0691 are T-21's integral from the recombination history's first point,
#: z = 3000, where the hierarchy damps from the start (finding T-209). Both
#: are restated: the epochs below, and the exponents in RESTATED_EXPONENTS.
REGISTERED_EPOCHS = {150.0: 0.8893, 300.0: 0.8260, 600.0: 0.6789, 1000.0: 0.5593}

#: T-21's k^2/k_D^2 from the start at those epochs, R(eta), for each coefficient,
#: as restated (`sec:a5-construction`), from a quadrature independent of this
#: file's: the test's own envelope is checked against it before it gates.
RESTATED_EXPONENTS = {
    F2_ANISOTROPIC: {150.0: 0.0183, 300.0: 0.0509, 600.0: 0.1014, 1000.0: 0.1458},
    F2_POLARISED: {150.0: 0.0215, 300.0: 0.0601, 600.0: 0.1205, 1000.0: 0.1738},
    F2_TIGHT_COUPLING: {150.0: 0.0167, 300.0: 0.0463, 600.0: 0.0919, 1000.0: 0.1318},
}


@pytest.fixture(scope="module")
def planck():
    rec = RecombinationHistory.build(PLANCK_MODEL_PHOTONS, omega_b_h2=PLANCK_OMEGA_B_H2, h=PLANCK_H)
    eta_i = common_start_eta(PLANCK_MODEL_PHOTONS, K_MAX)
    return PLANCK_MODEL_PHOTONS, rec, eta_i, float(rec.eta_star), rec.kappa_prime_at()


def _epoch(bg, kappa_prime_at, k, eta_star, x=0.1):
    """ln a where k/kappa' = x, before eta_*."""
    return brentq(lambda ln_a: k / float(kappa_prime_at(math.exp(ln_a))[0]) - x,
                  math.log(1e-7), math.log(float(bg.a_of_eta(eta_star))))


def _rates(bg, kappa_prime_at, k, f_2, ln_a):
    r"""Per unit ln a: $-2\Gamma$ of eq:a5-damping (T-21), and $\mathrm d\ln W/\mathrm d\eta$ at first order.

    The second is the trace of the first-order tight-coupling system with the
    potentials off, written out independently of the solve: T-21's $k^2$ rate
    plus the terms in $\mathcal H$ that a constant-coefficient analysis drops.
    """
    a = math.exp(ln_a)
    kp, dkp = (float(v) for v in kappa_prime_at(a))
    h = float(bg.conformal_hubble(a))
    h0, o_r, o_m, o_l = bg.h0, bg.omega_r, bg.omega_m, bg.omega_lambda
    dh = 0.5 * h0**2 * (-2.0 * o_r / a**2 - o_m / a + 2.0 * o_l * a**2)
    r = float(baryon_photon_ratio(a, omega_b_h2=PLANCK_OMEGA_B_H2))
    kpp = h * dkp
    c = r / ((1.0 + r) * kp)
    dc = h * r / ((1.0 + r) ** 2 * kp) - r * kpp / ((1.0 + r) * kp**2)
    t21 = -(k**2 / (3.0 * (1.0 + r) * kp)) * (r**2 / (1.0 + r) + 0.8 / f_2)
    trace = ((-h * r - 0.8 / 3.0 * k**2 / (f_2 * kp)
              + r * (dc * h - c * k**2 / 3.0 + c * dh + c * h**2))
             / (1.0 + r - r * c * h))
    return t21 / h, (h * r / (1.0 + r) + trace) / h


def _exponents(bg, kappa_prime_at, k, f_2, ln_a):
    """T-21's k^2/k_D^2 and the first-order system's, both integrated from the start."""
    lo = math.log(1e-9)
    t21 = quad(lambda x: _rates(bg, kappa_prime_at, k, f_2, x)[0], lo, ln_a,
               limit=400, epsabs=0.0, epsrel=1e-10)[0]
    full = quad(lambda x: _rates(bg, kappa_prime_at, k, f_2, x)[1], lo, ln_a,
                limit=400, epsabs=0.0, epsrel=1e-10)[0]
    return -0.5 * t21, -0.5 * full


def _measured_exponent(bg, eta_i, eta_star, kappa_prime_at, k, f_2, eta_x):
    """-ln of the hierarchy's acoustic amplitude over the undamped pair's, by the Wronskian."""
    grid = np.array([eta_i * (1.0 + 1e-6), eta_x])
    runs = [solve_transition(k, bg, grid, eta_i=eta_i, eta_star=eta_star,
                             kappa_prime_at=kappa_prime_at, a_read_end=1.0, f_2=f_2,
                             gravity=False, initial=start, omega_b_h2=PLANCK_OMEGA_B_H2)
            for start in ((1.0, 0.0), (0.0, 1.0))]
    r = baryon_photon_ratio(np.asarray(bg.a_of_eta(grid)), omega_b_h2=PLANCK_OMEGA_B_H2)
    # tau_0 = -delta_t
    w = (1.0 + r) * (-runs[0].delta_t * runs[1].tau_1 + runs[1].delta_t * runs[0].tau_1)
    return -0.5 * math.log(w[1] / w[0])


@pytest.fixture(scope="module")
def envelope(planck):
    bg, _, eta_i, eta_star, kp_at = planck
    out = {}
    for k in REGISTERED_EPOCHS:
        ln_a = _epoch(bg, kp_at, k, eta_star)
        eta_x = float(bg.eta_of_a(math.exp(ln_a)))
        for f_2 in COEFFICIENTS:
            t21, full = _exponents(bg, kp_at, k, f_2, ln_a)
            measured = _measured_exponent(bg, eta_i, eta_star, kp_at, k, f_2, eta_x)
            out[k, f_2] = dict(epoch=eta_x / eta_star, t21=t21, full=full, measured=measured)
    return out


def test_the_epochs_are_the_restated_ones(envelope):
    """x = 0.1 falls at the restated epochs, to the four places they are stated with."""
    for k, restated in REGISTERED_EPOCHS.items():
        assert envelope[k, F2_ANISOTROPIC]["epoch"] == pytest.approx(restated, abs=1e-4)


def test_the_envelope_is_the_restated_one(envelope):
    """The test's T-21 exponents equal the restatement's independent quadrature, to its figures."""
    for f_2, table in RESTATED_EXPONENTS.items():
        for k, restated in table.items():
            assert envelope[k, f_2]["t21"] == pytest.approx(restated, abs=6e-5), (
                COEFFICIENTS[f_2], k)


@pytest.mark.parametrize("k", [300.0, 600.0, 1000.0])
def test_the_hierarchy_damps_at_t21s_rate_where_tight_coupling_holds(envelope, k):
    r"""Gate (i): the amplitude ratio is $e^{-k^2/k_D^2(\eta)}$ to 3% of the exponent.

    For each $\bar f_2$ against its own coefficient, and the negative control:
    the same run misses the other two coefficients' envelopes by more than 3%,
    so the hierarchy's damping identifies its collision term.
    """
    for f_2, name in COEFFICIENTS.items():
        m = envelope[k, f_2]["measured"]
        assert m == pytest.approx(envelope[k, f_2]["t21"], rel=0.03), name
        for other in COEFFICIENTS:
            if other != f_2:
                assert abs(m / envelope[k, other]["t21"] - 1.0) > 0.03, (name, COEFFICIENTS[other])


@pytest.mark.xfail(strict=True, reason=(
    "The registered point that was ill-posed (sec:a5-construction): at k = 150 "
    "the epoch's H/k is 0.15, and T-21's constant-coefficient rate omits the "
    "first-order system's terms in H^2/kappa', which lower its rate by 4.8%. "
    "The hierarchy measures 6.7% below T-21 and 2.1% from the first-order rate, "
    "which the next test gates at every k. Kept as the record of that point."))
def test_the_envelope_at_k_150_as_registered(envelope):
    for f_2 in COEFFICIENTS:
        assert envelope[150.0, f_2]["measured"] == pytest.approx(
            envelope[150.0, f_2]["t21"], rel=0.03)


@pytest.mark.parametrize("k", list(REGISTERED_EPOCHS))
def test_the_hierarchy_damps_at_the_first_order_rate(envelope, k):
    r"""The hierarchy's amplitude follows first-order tight coupling, $\mathcal H$ terms included, to 3%.

    What remains is second order in $x\le0.1$, and it falls with $k$.
    """
    for f_2, name in COEFFICIENTS.items():
        e = envelope[k, f_2]
        assert e["measured"] == pytest.approx(e["full"], rel=0.03), name
        # The negative control: the other two coefficients' first-order rates
        # lie 10% and more away, and the measurement resolves them.
        for other in COEFFICIENTS:
            if other != f_2:
                assert abs(e["measured"] / envelope[k, other]["full"] - 1.0) > 0.03, (
                    name, COEFFICIENTS[other])


def test_the_stress_constraint_before_decoupling(planck):
    r"""Gate (j): outside the horizon, while $\mathcal H/\kappa'\le10^{-2}$, the stress is eq:a5-stress.

    $(\Phi_A+\Phi_H)/\Phi_A$ is negative and equals
    $\tfrac{16}9\mathcal H^2\Omega_\gamma(k/\kappa')\tau_1/(k^2\Phi_A)$ to 10%, read
    from the solve's own $\tau_1$ and $\Phi_A$; and deep in the radiation era,
    where $\tau_1=-\tfrac12k\eta\Phi_A$, it is $-\tfrac89\Omega_\gamma/(\eta\kappa')$,
    the closed form, which the sign of the growing mode decides.
    """
    bg, _, eta_i, eta_star, kp_at = planck
    k = 1e-2
    eta = np.geomspace(eta_i * 1.01, 0.8 * eta_star, 60)
    m = solve_transition(k, bg, eta, eta_i=eta_i, eta_star=eta_star, kappa_prime_at=kp_at,
                         a_read_end=1.0, phi_i=SOLVED_PHI_I, omega_b_h2=PLANCK_OMEGA_B_H2)
    a = np.asarray(bg.a_of_eta(eta))
    h = np.asarray(bg.conformal_hubble(a))
    kp = np.asarray(kp_at(a)[0])
    tight = (h / kp <= SWITCH) & (k * eta < 0.1)
    assert tight.sum() > 40
    stress = (m.phi_a + m.phi_h) / m.phi_a
    omega_gamma_h2 = bg.h0**2 * bg.omega_r / a**2          # H^2 Omega_gamma(a)
    eq_a5_stress = 16.0 / 9.0 * omega_gamma_h2 * (k / kp) * m.tau_1 / (k**2 * m.phi_a)
    assert np.all(stress[tight] < 0.0)
    assert np.allclose(stress[tight], eq_a5_stress[tight], rtol=0.10, atol=0.0)
    deep = tight & (a < 1e-6)
    omega_gamma = (bg.omega_r / a**2) / (bg.omega_r / a**2 + bg.omega_m / a)
    closed = -8.0 / 9.0 * omega_gamma / (eta * kp)
    assert deep.sum() > 10
    assert np.allclose(stress[deep], closed[deep], rtol=0.01, atol=0.0)


@pytest.mark.parametrize("k", [0.5, 10.0, 100.0, 300.0, 1000.0, 1500.0])
def test_the_energy_constraint_closes_at_last_scattering(planck, k):
    r"""Gate (m): the energy constraint, never integrated, to $10^{-9}$ of its terms at $\eta_*$.

    Now with the photons' slip and quadrupole in the momentum and stress
    constraints. It holds because the summed photon and baryon rows conserve
    momentum, through tight coupling and the drag alike.
    """
    bg, rec, eta_i, eta_star, kp_at = planck
    eta = np.linspace(eta_i * 1.01, 2.0 * eta_star, 50)
    a_read = read_end_scale_factor(rec.opacity, np.asarray(bg.a_of_eta(rec.eta)))
    m = solve_transition(k, bg, eta, eta_i=eta_i, eta_star=eta_star, kappa_prime_at=kp_at,
                         a_read_end=a_read, phi_i=SOLVED_PHI_I, omega_b_h2=PLANCK_OMEGA_B_H2)
    assert abs(m.energy_residual_star) < 1e-9


def test_the_pair_derivative_leaves_the_momentum_budget_open(planck):
    r"""The registration's $\Delta'$, along the zeroth-order pair, misses (m) at $k=10$.

    The summed rows conserve the pair's momentum exactly only when the slip's
    derivative is the derivative of the slip itself; along the zeroth-order
    pair it differs at second order in $1/\kappa'$, and the energy constraint
    opens by $2\times10^{-8}$. Hence `slip_derivative="trajectory"`.
    """
    bg, rec, eta_i, eta_star, kp_at = planck
    eta = np.linspace(eta_i * 1.01, 1.5 * eta_star, 30)
    kw = dict(eta_i=eta_i, eta_star=eta_star, kappa_prime_at=kp_at, a_read_end=1.0,
              phi_i=SOLVED_PHI_I, omega_b_h2=PLANCK_OMEGA_B_H2)
    pair = solve_transition(10.0, bg, eta, slip_derivative="pair", **kw)
    trajectory = solve_transition(10.0, bg, eta, slip_derivative="trajectory", **kw)
    assert abs(pair.energy_residual_star) > 5e-9
    assert abs(trajectory.energy_residual_star) < 1e-9


def test_the_switch_falls_where_it_is_registered(planck):
    r"""$\mathcal H/\kappa'$ reaches $10^{-2}$ at $z=1360.57$ for every $k$; $x$ first, above it, for larger $k$.

    The two numbers as restated to the bundle's own $\kappa'$: $z=1360.57$
    (registered as 1358 on a replica), and $x$ reaching $10^{-2}$ at the
    history's first point, $z=3000$, for $k=156.1$, above which $\kappa'$ is
    continued in Saha.
    """
    bg, rec, eta_i, eta_star, kp_at = planck
    eta = np.array([eta_i * 1.01, eta_star])
    kw = dict(eta_i=eta_i, eta_star=eta_star, kappa_prime_at=kp_at, a_read_end=1.0,
              phi_i=SOLVED_PHI_I, omega_b_h2=PLANCK_OMEGA_B_H2)
    z_of = lambda m: 1.0 / float(bg.a_of_eta(m.eta_switch)) - 1.0  # noqa: E731
    slow = solve_transition(1.0, bg, eta, **kw)
    assert z_of(slow) == pytest.approx(1360.57, abs=0.01)
    z_grid = 1.0 / float(bg.a_of_eta(rec.eta[0])) - 1.0
    k_at_grid = 0.01 * float(kp_at(1.0 / (1.0 + z_grid))[0])
    assert k_at_grid == pytest.approx(156.1, abs=0.05)
    assert z_of(solve_transition(1.1 * k_at_grid, bg, eta, **kw)) > z_grid


def test_kappa_prime_is_the_historys_own_and_continues_in_saha(planck):
    """On the grid kappa' is the history's to rounding; above it, Saha's, continuous at the join."""
    bg, rec, *_, kp_at = planck
    a = np.asarray(bg.a_of_eta(rec.eta))
    kp, _ = kp_at(a[1:-1])
    assert np.max(np.abs(kp / rec.kappa_prime[1:-1] - 1.0)) < 1e-12
    below, above = (float(v) for v in (kp_at(a[0] * (1 + 1e-9))[0], kp_at(a[0] * (1 - 1e-9))[0]))
    assert below == pytest.approx(above, rel=1e-6)
    # scalar and array calls are one function
    for x in (1e-7, 2e-4, float(a[0]) * 0.999, 1e-3, 0.3):
        s, v = kp_at(x), kp_at(np.array([x]))
        assert s[0] == pytest.approx(float(v[0][0]), rel=1e-13)
        assert s[1] == pytest.approx(float(v[1][0]), rel=1e-12)


def test_the_scalar_spline_is_the_spline():
    x = np.linspace(0.0, 3.0, 41)
    spline = CubicSpline(x, np.sin(3 * x) + x**2)
    fast = ScalarSpline(spline)
    for t in (-0.2, 0.0, 0.37, 1.5, 2.999, 3.0, 3.4):
        value, slope = fast.with_slope(t)
        assert value == pytest.approx(float(spline(t)), rel=1e-13, abs=1e-13)
        assert slope == pytest.approx(float(spline(t, 1)), rel=1e-12, abs=1e-12)
        assert fast(t) == value


def test_the_read_end_is_registered_and_the_held_pair_is_untouched(planck):
    r"""$1-W\le10^{-4}$ falls at $7.9\eta_*$ on Planck; and A-5 lives in its own module.

    `radiation_era.solve_mode`, the predecessor, reports the covariant
    quadrupole at its interface ($\tau_2=-s_2$), and nothing it computes moves.
    """
    bg, rec, eta_i, eta_star, kp_at = planck
    a_read = read_end_scale_factor(rec.opacity, np.asarray(bg.a_of_eta(rec.eta)))
    assert READ_END == 1e-4
    assert float(bg.eta_of_a(a_read)) / eta_star == pytest.approx(7.9, abs=0.06)
    eta = np.linspace(1.2 * eta_star, 2.0 * eta_star, 5)
    held = solve_mode(30.0, bg, eta, eta_i=eta_i, eta_star=eta_star, eta_couple=6 * eta_star,
                      phi_i=SOLVED_PHI_I, omega_b_h2=PLANCK_OMEGA_B_H2)
    stress = (held.phi_a + held.phi_h) / held.phi_a
    photon_stress = (16.0 / 15.0) * 1.5 * bg.h0**2 * bg.omega_r / (
        30.0**2 * np.asarray(bg.a_of_eta(eta)) ** 2) * held.photon_quadrupole / held.phi_a
    assert np.allclose(stress, photon_stress, rtol=1e-10, atol=1e-14)
