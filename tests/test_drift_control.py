"""Step 1's control: its first-order field, the drift's rows, and gates (p), (q) and (r) on a
small pair. The control's own pairs are D49's to run; these check the pieces on a pair cheap
enough for every commit."""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy.special import sph_harm_y

from functions.spectra import drift_control as dc
from functions.spectra import interface as s24
from functions.spectra import two_frame
from functions.spectra.decoupling import F2_DEFAULT
from functions.spectra.line_of_sight import kernel_set, three_slots
from functions.spectra.transfer import shape_parameter

SMALL = dc.Pair(6.0, 3.0, 60.0)


@pytest.fixture(scope="module")
def env():
    model = s24.MODELS["PLANCK"]
    bg = model.background
    return two_frame.build_environment(
        16.0, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda, omega_r=bg.omega_r, nu_fraction=bg.nu_fraction,
        omega_b_h2=model.omega_b_h2, transfer_gamma=shape_parameter(bg.omega_m, model.hubble_h),
        hubble_h=model.hubble_h, f_2=F2_DEFAULT, line_of_sight_weight="printed",
        acoustic_start="radiation era", potential="solved", transition="a5")


@pytest.fixture(scope="module")
def built(env):
    grid = dc.sky(48, 96)
    bracket = dc.field_bracket(SMALL.k_t, env)
    lens = dc.lens_potential(SMALL.k_l, env)
    x, w = np.polynomial.legendre.leggauss(80)
    field, _ = dc.field_at_ray_time(SMALL.k_t, x, env, bracket)
    rows = dc.drift_rows(dc.multipole_amplitudes(field, x, w, 50), -grid.cos_theta)
    return grid, bracket, lens, rows


def test_the_field_is_the_three_slots_at_the_time_of_the_ray(env):
    """The integral solution in direction space, Legendre-projected, is the released assembly
    with its end-point moved: at eta_0 and at a time half-way along the ray."""
    k = SMALL.k_t
    bracket = dc.field_bracket(k, env)
    x, w = np.polynomial.legendre.leggauss(60)
    field, _ = dc.field_at_ray_time(k, x, env, bracket)
    history = two_frame.mode_history(k, env)
    newtonian, _ = two_frame.coefficient_sets(k, env, source="paper 1", history=history)
    sources, _ = two_frame.line_of_sight_inputs(k, newtonian, env)
    ells = np.arange(2, 9)
    eta = np.asarray(env.eta)
    for r in (eta.size - 1, eta.size // 2):
        cut = sources.__class__(**{
            name: (value[:r + 1] if isinstance(value, np.ndarray) else value)
            for name, value in ((f, getattr(sources, f)) for f in sources.__dataclass_fields__)})
        kernels = kernel_set(ells, k, eta=eta[:r + 1], eta_0=float(eta[r]))
        want = three_slots(kernels, cut).transfer(1.0) / float(env.opacity[r])
        legendre = np.polynomial.legendre.legvander(x, int(ells[-1])).T
        got = np.array([(1j) ** l / 2.0 * np.sum(w * field[:, r] * legendre[l]) for l in ells])
        assert np.max(np.abs(got - want)) < 1e-9 * np.max(np.abs(want))


def test_the_pstf_identity_the_rows_are_reduced_by():
    """e_A G^<a X^A> is the degree-l part of (G.e) X(e) on the sphere, and equals
    (G.e) X(e) - (l-1)/(2l-1) G^b X_{bA} e^A, the closed form `drift_rows` uses."""
    rng = np.random.default_rng(17)
    khat = rng.normal(size=3); khat /= np.linalg.norm(khat)
    g = rng.normal(size=3)
    cos_t, w = np.polynomial.legendre.leggauss(24)
    phi = np.linspace(0.0, 2 * math.pi, 48, endpoint=False)
    theta = np.arccos(cos_t)[:, None]
    e = np.stack([np.sin(theta) * np.cos(phi), np.sin(theta) * np.sin(phi),
                  np.cos(theta) * np.ones_like(phi)], axis=-1)
    for ell in range(2, 7):
        beta = math.factorial(ell - 1) / np.prod(np.arange(1, 2 * (ell - 1), 2, dtype=float))
        mu = e @ khat
        p = np.polynomial.legendre.Legendre.basis(ell - 1)
        x_of_e = beta * p(mu)
        h = (e @ g) * x_of_e
        point = e[5, 11]
        projected = 0.0
        for m in range(-ell, ell + 1):
            y = sph_harm_y(ell, m, theta, phi)
            coefficient = np.sum(w[:, None] * (2 * math.pi / phi.size) * h * np.conj(y))
            projected += coefficient * sph_harm_y(ell, m, np.arccos(point[2]),
                                                  math.atan2(point[1], point[0]))
        m0 = float(point @ khat)
        closed = (g @ point) * beta * p(m0) - (ell - 1) / (2 * ell - 1) * beta * (
            (g @ point) * p(m0) + p.deriv()(m0) * (g @ khat - m0 * (g @ point)) / (ell - 1))
        assert abs(projected - closed) < 1e-12 * max(1.0, abs(closed))


def test_the_rows_are_the_transverse_derivative(env, built):
    """Table I's aberration rows: the (G.e) parts cancel order by order and the transverse parts
    sum to dF/dmu, so the multipole form is G_perp . d tau/de."""
    grid, bracket, _, (a, b) = built
    _, derivative = dc.field_at_ray_time(SMALL.k_t, -grid.cos_theta, env, bracket)
    assert not np.any(a)
    assert np.max(np.abs(b - derivative)) < 1e-6 * np.max(np.abs(derivative))


def test_p_the_source_is_bilinear(env, built):
    grid, bracket, lens, rows = built
    base = dc.second_order_sky(SMALL, grid, env, lens=lens, rows=rows)
    assert not np.any(dc.second_order_sky(SMALL, grid, env, lens=0.0 * lens, rows=rows))
    zero_rows = (0.0 * rows[0], 0.0 * rows[1])
    assert not np.any(dc.second_order_sky(SMALL, grid, env, lens=lens, rows=zero_rows))
    scaled = dc.second_order_sky(SMALL, grid, env, lens=2.5 * lens,
                                 rows=(-0.4 * rows[0], -0.4 * rows[1]))
    assert np.max(np.abs(scaled + base)) < 1e-12 * np.max(np.abs(base))


def test_q_the_drift_is_its_target_with_the_gradient_through_position(env, built):
    grid, bracket, lens, rows = built
    drift = dc.second_order_sky(SMALL, grid, env, lens=lens, rows=rows)
    ell_max = grid.cos_theta.size - 1
    size = dc.harmonic_amplitude(drift, grid, ell_max).max()
    position = dc.target_sky(SMALL, grid, env, lens=lens, bracket=bracket)
    full = dc.target_sky(SMALL, grid, env, lens=lens, bracket=bracket, gradient="full")
    assert dc.harmonic_amplitude(drift - position, grid, ell_max).max() < 1e-6 * size
    assert dc.harmonic_amplitude(drift - full, grid, ell_max).max() > 1e-3 * size
    # the negative control: the deflection counted twice fails by the drift's own size
    twice = drift + position
    assert dc.harmonic_amplitude(twice - position, grid, ell_max).max() > 0.99 * size


def test_r_the_halves_carry_their_signs(env, built):
    """D_A from Phi_A and D_H from -Phi_H (Eq. (50)'s minus) sum to the drift of Phi_A - Phi_H,
    and each half meets its own target."""
    grid, bracket, _, rows = built
    halves = {h: dc.lens_potential(SMALL.k_l, env, h) for h in ("A", "H", "both")}
    assert np.array_equal(halves["A"] + halves["H"], halves["both"])
    fields = {h: dc.second_order_sky(SMALL, grid, env, lens=v, rows=rows) for h, v in halves.items()}
    scale = np.max(np.abs(fields["both"]))
    assert np.max(np.abs(fields["A"] + fields["H"] - fields["both"])) < 1e-12 * scale
    for h in ("A", "H"):
        target = dc.target_sky(SMALL, grid, env, lens=halves[h], bracket=bracket)
        assert np.max(np.abs(fields[h] - target)) < 1e-6 * scale


def test_the_legendre_route_is_the_pstf_route_and_holds_where_it_overflows():
    """T-226: the rows from c_m = beta_m t_m equal the PSTF rows where both are finite,
    and stay finite at 1700 rows, where 1/beta_m has overflowed (from m = 1030)."""
    x, w = np.polynomial.legendre.leggauss(240)
    field = np.exp(1j * 37.0 * x)[:, None] * np.array([1.0, 0.3])[None, :]
    mu = np.linspace(-0.9, 0.9, 7)
    pstf = dc.drift_rows(dc.multipole_amplitudes(field, x, w, 200), mu)
    leg = dc.drift_rows(dc.legendre_coefficients(field, x, w, 200), mu, legendre=True)
    for p_rows, l_rows in zip(pstf, leg):
        assert np.max(np.abs(p_rows - l_rows)) <= 1e-12 * np.max(np.abs(p_rows))
    x, w = np.polynomial.legendre.leggauss(1740)
    field = np.exp(1j * 37.0 * x)[:, None]
    big = dc.drift_rows(dc.legendre_coefficients(field, x, w, 1700), mu, legendre=True)
    assert all(np.all(np.isfinite(r)) for r in big)
    with np.errstate(all="ignore"):
        assert not all(np.all(np.isfinite(r)) for r in dc.drift_rows(
            dc.multipole_amplitudes(field, x, w, 1700), mu))
