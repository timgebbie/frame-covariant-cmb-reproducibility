r"""v1.5.0's first step: helium in the recombination, on every background.

Supplement `sec:a5-construction`, gate *(h)*, registered 26 November 2026
before the step was built; finding T-208. The CAMB and CLASS references carry
$Y_{\rm He}=0.245$, and the recombination was hydrogen alone. Helium enters
through $n_{\rm H}=(1-Y_p)\,n_b$ in Saha, in the Peebles equation and in the
Thomson scale; helium's own electrons are not carried.
"""
from __future__ import annotations

import numpy as np
import pytest

from functions.background.flrw import PLANCK_H, PLANCK_MODEL_PHOTONS, PLANCK_OMEGA_B_H2
from functions.spectra.acoustic import baryon_photon_ratio
from functions.spectra.decoupling import (
    F2_POLARISED, Y_P, RecombinationHistory, _thomson_scale, diffusion_scale,
    saha_ionisation)

#: c/H0 in Mpc on PLANCK_MODEL_PHOTONS: the bundle's conformal time is in Hubble lengths.
HUBBLE_LENGTH_MPC = 2997.92458 / PLANCK_H


def _last_scattering(y_he: float) -> tuple[float, float]:
    """The visibility maximum's redshift and k_D there, at R(eta) with 16/15, in 1/Mpc."""
    rec = RecombinationHistory.build(PLANCK_MODEL_PHOTONS, omega_b_h2=PLANCK_OMEGA_B_H2,
                                     h=PLANCK_H, y_he=y_he)
    eta_star = rec.eta_star
    z_star = 1.0 / float(PLANCK_MODEL_PHOTONS.a_of_eta(eta_star)) - 1.0
    loading = baryon_photon_ratio(PLANCK_MODEL_PHOTONS.a_of_eta(rec.eta),
                                  omega_b_h2=PLANCK_OMEGA_B_H2)
    k_d = diffusion_scale(rec, r_of_eta=loading, f_2=F2_POLARISED)(eta_star)
    return z_star, float(k_d) / HUBBLE_LENGTH_MPC


def test_h_last_scattering_moves_where_it_was_registered():
    """*(h)*: the visibility maximum at z = 1088.1 and k_D(eta_*) at 0.1365/Mpc, to 1e-3."""
    z_star, k_d = _last_scattering(Y_P)
    assert abs(z_star / 1088.1 - 1.0) < 1e-3, z_star
    assert abs(k_d / 0.1365 - 1.0) < 1e-3, k_d


def test_without_helium_the_recombination_is_the_released_one():
    """The control: `y_he=0` is v1.4.0's hydrogen-only history (z = 1079.4, 0.1430/Mpc)."""
    z_star, k_d = _last_scattering(0.0)
    assert abs(z_star - 1079.44) < 0.01 and abs(k_d - 0.14304) < 1e-5, (z_star, k_d)


def test_helium_enters_as_the_hydrogen_density_and_nothing_else():
    """Saha and the Thomson scale at Y_p are the hydrogen-only ones at (1-Y_p) Omega_b h^2."""
    z = np.array([1100.0, 1500.0, 2500.0])
    with_helium = saha_ionisation(z, omega_b_h2=0.0224, y_he=Y_P)
    rescaled = saha_ionisation(z, omega_b_h2=0.0224 * (1.0 - Y_P), y_he=0.0)
    assert np.allclose(with_helium, rescaled, rtol=1e-12, atol=0.0)
    assert _thomson_scale(0.0224, 0.674, y_he=Y_P) == pytest.approx(
        (1.0 - Y_P) * _thomson_scale(0.0224, 0.674, y_he=0.0), rel=1e-14)


def test_helium_is_the_released_default():
    assert Y_P == 0.245
