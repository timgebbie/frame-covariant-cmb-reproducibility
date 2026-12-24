"""Step 3's operator (functions/spectra/frame_control.py): Eq. (61)'s rows and the lens mode."""

from __future__ import annotations

import numpy as np

from functions.spectra import drift_control as dc
from functions.spectra import frame_control as fc
from functions.spectra import interface as s24


def _field(top: int, seed: int = 7):
    rng = np.random.default_rng(seed)
    t = rng.normal(size=(top + 1, 3)) + 1j * rng.normal(size=(top + 1, 3))
    mu = np.linspace(-0.97, 0.98, 41)
    beta = dc._beta(np.arange(top + 1))
    derivative = np.stack([np.polynomial.legendre.legval(
        mu, np.polynomial.legendre.legder(beta * t[:, j])) for j in range(3)], axis=1)
    return t, mu, derivative


def test_the_shear_rows_sum_to_the_direction_space_operator():
    """Summed, Eq. (61)'s three rows are (sigma e)_perp . d_e F: no sigma_ee and no
    sigma(k_perp, k_perp) part, and the sigma(e, k_perp) part is dF/dmu."""
    t, mu, derivative = _field(14)
    rows = fc.shear_rows(t, mu)
    scale = np.max(np.abs(derivative))
    assert np.max(np.abs(rows["ee"])) < 1e-12 * scale
    assert np.max(np.abs(rows["kk"])) < 1e-12 * scale
    assert np.max(np.abs(rows["ek"] - derivative)) < 1e-12 * scale


def test_each_shear_row_is_needed():
    """Dropping the rank-preserving row breaks the sum: the triple is three rows."""
    t, mu, derivative = _field(10)
    top = t.shape[0] - 1
    n = np.arange(top + 1, dtype=float)
    beta = dc._beta(np.arange(top + 1))
    values, first, _ = fc._legendre(mu, top)
    x_ek = first
    row_two_ek = 3.0 / (2.0 * n + 3.0) * (x_ek - 2.0 * (n - 1.0) * first / (2.0 * n - 1.0))
    rows = fc.shear_rows(t, mu)
    without = rows["ek"] - (row_two_ek * beta[None, :]) @ t
    assert np.max(np.abs(without - derivative)) > 1e-2 * np.max(np.abs(derivative))


def test_the_cdm_sections_carry_the_hubble_term_and_the_solve_meets_the_cdm_equation():
    env = s24.environment("PLANCK", s24.RELEASED, 20.0)
    lens = fc.lens_mode(10.0, env)
    assert np.array_equal(lens.phi_c("newtonian"), lens.phi_h)
    assert np.allclose(lens.phi_c() - lens.phi_h, lens.conformal_h * lens.v / 10.0)
    assert fc.cdm_equation(lens, env) < 1e-3


def test_the_cdm_drift_is_the_sum_of_its_three_parts():
    """v1.7.0's record of each threading's attribution: the CDM threading's parts, each alone, add to its drift, bit for bit in order."""
    import numpy as np
    from functions.spectra import drift_control as dc
    from functions.spectra import frame_control as fc
    pair = dc.Pair(k_t=6.0, k_l=3.0, angle_deg=60.0)
    grid = dc.sky(12, 24)
    eta = np.linspace(0.0, 1.0, 9)
    env = type("E", (), {})()
    env.eta, env.opacity = eta, np.exp(-eta)
    env.background = type("B", (), {"eta_0": 1.0})()
    lens = type("L", (), {"v": 0.3 * np.cos(eta), "phi_c": lambda self, s: 0.2 * np.sin(eta)})()
    rows = (np.full((12, 9), 0.5 + 0.1j), np.full((12, 9), -0.2j))
    shear = {p: np.full((12, 9), c) for p, c in (("ee", 0.3), ("ek", -0.1j), ("kk", 0.05))}
    field = np.full((12, 9), 1.0 - 0.5j)
    kw = dict(lens=lens, rows=rows, shear=shear, field=field)
    whole = fc.cdm_second_order_sky(pair, grid, env, **kw)
    parts = sum(fc.cdm_second_order_sky(pair, grid, env, parts=(p,), **kw)
                for p in ("sections", "shear", "tilt"))
    assert np.allclose(whole, parts, rtol=1e-13, atol=0.0)
    assert np.array_equal(fc.cdm_second_order_sky(pair, grid, env, tilt=False, **kw),
                          fc.cdm_second_order_sky(pair, grid, env, parts=("sections", "shear"), **kw))
