"""The remapping of Step 2: its Wigner functions, its limits, and CAMB's method.

The comparison with CAMB's correlation-function lensing runs where CAMB is
installed; it is context code here, as it is for criterion 5b, and nothing
under `functions/` imports it.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from functions.spectra.lensing import (_d, cross_second_order_change, deflection_variance,
                                      lensed_change, remap, second_order_change)


def _toy(lmax: int):
    """A damped Sachs--Wolfe-like temperature and a deflection peaked near L = 40."""
    ell = np.arange(lmax + 1, dtype=float)
    cl = np.zeros(lmax + 1)
    cpsi = np.zeros(lmax + 1)
    l2 = ell[2:]
    cl[2:] = 1e-9 / (l2 * (l2 + 1)) * (1 + (l2 / 220.0) ** 2) * np.exp(-(l2 / 600.0) ** 2)
    cpsi[2:] = 2 * math.pi * 1e-7 / (l2 * (l2 + 1)) ** 2 * (l2 / 40.0) / (1 + (l2 / 40.0) ** 2)
    return cl, cpsi


def test_the_wigner_functions_are_their_closed_forms():
    x = np.linspace(-0.97, 0.97, 9)
    p = list(_d(0, 0, 3, x))
    d11 = list(_d(1, 1, 3, x))
    dm11 = list(_d(1, -1, 3, x))
    d2m2 = list(_d(2, -2, 4, x))
    assert np.allclose(p[3], (5 * x**3 - 3 * x) / 2, rtol=1e-14, atol=1e-15)
    assert np.allclose(d11[2], (1 + x) * (2 * x - 1) / 2, rtol=1e-14, atol=1e-15)
    assert np.allclose(dm11[2], (1 - x) * (2 * x + 1) / 2, rtol=1e-14, atol=1e-15)
    assert np.allclose(d2m2[3], (1 - x) ** 2 * (3 * x + 2) / 4, rtol=1e-14, atol=1e-15)
    assert not np.any(d2m2[1]) and not np.any(d11[0])


def test_no_deflection_moves_nothing():
    cl, cpsi = _toy(600)
    assert not np.any(lensed_change(cl, 0.0 * cpsi))


def test_the_variance_is_conserved():
    """sum (2l+1) dC_l over the inputs' range is the power carried past the top."""
    cl, cpsi = _toy(2000)
    ell = np.arange(cl.size)
    change = lensed_change(cl, cpsi)
    ratio = np.sum((2 * ell + 1) * change) / np.sum((2 * ell + 1) * cl)
    assert abs(ratio) < 1e-4
    assert np.max(np.abs(change[2:1001] / cl[2:1001])) > 1e-3     # it did lens


def test_halving_the_deflection_quarters_the_change():
    """First order in C^psi, up to the next order: measured against the change's size,
    which a pointwise ratio cannot be near the change's zero crossings."""
    cl, cpsi = _toy(2000)
    full, quarter = lensed_change(cl, cpsi), lensed_change(cl, cpsi / 4.0)
    window = slice(2, 1001)
    assert np.max(np.abs(quarter[window] - full[window] / 4)) \
        < 0.05 * np.max(np.abs(full[window] / 4))


def test_it_is_cambs_correlation_function_lensing():
    """The same inputs through CAMB's own implementation of the method: (t3)'s form."""
    camb = pytest.importorskip("camb")
    from camb import correlations

    pars = camb.CAMBparams()
    pars.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.12, tau=0.0, mnu=0.0,
                       num_massive_neutrinos=0, nnu=0.0, YHe=0.245)
    pars.InitPower.set_params(As=2.1e-9, ns=0.9649)
    pars.set_for_lmax(2000, lens_potential_accuracy=1)
    pars.NonLinear = camb.model.NonLinear_none
    results = camb.get_results(pars)
    lmax = 1500
    tt = results.get_unlensed_scalar_cls(lmax=lmax, raw_cl=True)[:, 0]
    pp = results.get_lens_potential_cls(lmax=lmax, raw_cl=True)[:, 0]
    ell = np.arange(lmax + 1)
    dl = ell * (ell + 1) / (2 * np.pi)
    cls = np.zeros((lmax + 1, 4))
    cls[:, 0] = tt * dl
    theirs = correlations.lensed_cls(cls, pp * (ell * (ell + 1)) ** 2 / (2 * np.pi),
                                     lmax=lmax, delta_cls=True, theta_max=None)[:, 0]
    theirs = theirs / np.where(dl > 0, dl, 1.0)
    mine = lensed_change(tt, pp)
    window = slice(2, 1001)
    assert np.max(np.abs(mine[window] - theirs[window]) / tt[window]) < 1e-9


def test_the_second_order_change_is_the_remappings_first_order():
    """Eq. (90)'s change is the remapping's first order in C^psi: scale the deflection
    by eps and the remapping, divided by eps, meets it as eps goes to zero."""
    cl, cpsi = _toy(1200)
    eps = 1e-3
    window = slice(2, 801)
    second = second_order_change(cl, cpsi)
    scaled = lensed_change(cl, eps * cpsi) / eps
    assert np.max(np.abs(scaled[window] - second[window])) < 3e-3 * np.max(np.abs(second[window]))
    assert np.max(np.abs(second[window] / cl[window])) > 1e-3          # it is not empty


def test_the_second_order_change_is_bilinear():
    """Linear in each spectrum, so at 2A_s it is four times the change at A_s: (w2)."""
    cl, cpsi = _toy(1200)
    one, both = second_order_change(cl, cpsi), second_order_change(2.0 * cl, 3.0 * cpsi)
    assert np.max(np.abs(both - 6.0 * one)) <= 1e-12 * np.max(np.abs(one))


def test_the_remapping_is_linear_in_the_temperature():
    """At fixed C^psi the remapping is linear in the unlensed spectrum: (w1)'s identity."""
    cl, cpsi = _toy(1200)
    one, three = lensed_change(cl, cpsi), lensed_change(3.0 * cl, cpsi)
    assert np.max(np.abs(three - 3.0 * one)) <= 1e-12 * np.max(np.abs(one))


def test_one_pass_gives_both_changes():
    cl, cpsi = _toy(600)
    both = remap(cl, cpsi)
    assert np.array_equal(both[0], lensed_change(cl, cpsi))
    assert np.array_equal(both[1], second_order_change(cl, cpsi))


def test_one_source_lensed_by_its_own_potential_is_the_second_order_change():
    cl, cpsi = _toy(800)
    own = cross_second_order_change(cl, cpsi, deflection_variance(cpsi))
    assert np.max(np.abs(own - second_order_change(cl, cpsi))) \
        <= 1e-12 * np.max(np.abs(own))


def test_the_cross_change_reads_the_cross_deflection_at_the_separation_and_each_own_variance():
    """Lensed by psi and by lambda psi: the gradient term, bilinear in the two deflections, scales as
    lambda; the two curvature terms, each source's own variance at zero lag, as (1 + lambda^2)/2."""
    cl, cpsi = _toy(800)
    lam = 0.6
    gradient = cross_second_order_change(cl, cpsi, 0.0)
    curvature = second_order_change(cl, cpsi) - gradient
    got = cross_second_order_change(cl, lam * cpsi, 0.5 * (1.0 + lam ** 2) * deflection_variance(cpsi))
    want = lam * gradient + 0.5 * (1.0 + lam ** 2) * curvature
    assert np.max(np.abs(got - want)) <= 1e-12 * np.max(np.abs(want))
