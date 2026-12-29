"""Slow decoupling: the optical depth, the two weights, and the diffusion scale.

The weight tests are the ones that matter. Approximation **A-1** in
`provenance/SOURCE-APPROXIMATIONS-v1.md` is that Annals II weights the integrated
sources with the visibility rather than the opacity, deliberately, and that this
cannot carry a late-ISW. These tests make that statement measurable instead of
rhetorical, so that a figure built on either weighting can say what it used.
"""

from __future__ import annotations

import numpy as np
import pytest

from functions.background.flrw import CDM_MODEL, LCDM_MODEL_PHOTONS
from functions.spectra.decoupling import (
    RecombinationHistory,
    Weighting,
    diffusion_scale,
    saha_ionisation,
)


@pytest.fixture(scope="module")
def history() -> RecombinationHistory:
    return RecombinationHistory.build(LCDM_MODEL_PHOTONS)


# ---------------------------------------------------------------------------
# recombination
# ---------------------------------------------------------------------------


def test_saha_is_monotone_and_spans_the_full_range():
    z = np.linspace(500.0, 3000.0, 400)
    x_e = saha_ionisation(z)
    assert np.all(np.diff(x_e) > 0.0)  # more ionised at higher z
    assert x_e[-1] > 0.99
    assert x_e[0] < 0.01


def test_recombination_happens_near_z_1100(history):
    """Saha puts last scattering early and sharp; both are known and bounded."""
    a_star = history.background.a_of_eta(history.eta_star)
    z_star = 1.0 / float(a_star) - 1.0
    assert 1000.0 < z_star < 1500.0


def test_optical_depth_vanishes_today_and_is_monotone_backwards(history):
    assert history.kappa[-1] == pytest.approx(0.0, abs=1e-12)
    assert np.all(np.diff(history.kappa) <= 1e-12)
    assert history.kappa[0] > 1.0  # optically thick before recombination


def test_the_visibility_is_a_normalised_probability_density(history):
    """Int V d(eta) = 1. This is what makes (visibe)'s D ~= e^{-(k/k_D)^2} hold."""
    assert history.visibility_norm() == pytest.approx(1.0, rel=2e-2)
    assert np.all(history.visibility >= 0.0)


# ---------------------------------------------------------------------------
# approximation A-1: the two weights
# ---------------------------------------------------------------------------


def test_the_two_weightings_are_distinct_objects(history):
    annals = history.weight(Weighting.ANNALS_II)
    standard = history.weight(Weighting.STANDARD_ISW)
    assert annals is history.visibility
    assert standard is history.opacity
    assert not np.allclose(annals, standard)


def test_the_visibility_weighting_cannot_carry_a_late_isw(history):
    """**Approximation A-1, made measurable.**

    The late-ISW accumulates at $z\\lesssim1$. Weighted by the opacity the
    integrand there is O(1), because $e^{-\\kappa}\\to1$ once reionisation is
    neglected; weighted by the visibility it is zero to many decimal places,
    because $\\mathcal V$ is a spike at last scattering.

    This is the whole content of A-1 and the reason the $\\Lambda$CDM spectrum
    cannot use Annals II's weighting. Asserted rather than described.
    """
    eta_late = history.background.eta_at_redshift(1.0)
    late = history.eta > eta_late
    assert late.sum() > 10

    opacity_there = history.opacity[late]
    visibility_there = history.visibility[late]

    assert np.all(opacity_there > 0.9)
    assert np.max(visibility_there) < 1e-6 * np.max(history.visibility)


def test_the_visibility_is_concentrated_at_last_scattering(history):
    """Its support is narrow in conformal time: that is what makes it a spike."""
    peak = np.max(history.visibility)
    wide = history.visibility > 0.01 * peak
    width = float(np.ptp(history.eta[wide]))
    assert width < 0.05 * history.background.eta_0


# ---------------------------------------------------------------------------
# the diffusion scale
# ---------------------------------------------------------------------------


def test_the_diffusion_scale_falls_backwards_in_time(history):
    """k_D^{-2} accumulates forwards, so k_D is larger early and smaller late.

    Small scales survive longer the earlier you look; by last scattering the
    damping scale has come down to the scale that cuts off the acoustic peaks.
    """
    k_d = diffusion_scale(history)
    eta = np.linspace(history.eta[1], history.eta_star, 50)
    values = k_d(eta)
    assert np.all(np.isfinite(values))
    assert np.all(np.diff(values) < 0.0)


def test_damping_suppresses_small_scales_and_leaves_large_ones(history):
    k_d = diffusion_scale(history)
    k_star = float(k_d(history.eta_star))
    assert np.exp(-((0.1 * k_star) ** 2) / k_star**2) > 0.98
    assert np.exp(-((3.0 * k_star) ** 2) / k_star**2) < 1e-3


def test_a_matter_only_model_also_builds(history):
    """The CDM model is the Annals II case and must not need Lambda to work."""
    cdm = RecombinationHistory.build(CDM_MODEL)
    assert cdm.visibility_norm() == pytest.approx(1.0, rel=5e-2)
    assert cdm.eta_star < cdm.background.eta_0


def test_the_damping_uses_dif_damp_correct_and_f2_reaches_all_three_coefficients():
    r"""**(dif-damp-correct), in *Annals II*'s own parameter. Finding T-43.**

    The paper prints the tight-coupling rate at (dif-damp) with a coefficient of
    $4/5$, then corrects it *"to include the effect of anisotropic scattering
    [...] and polarization"*, following Kaiser, to $\frac45 f_2^{-1}$ --- *"where,
    first, for the anisotropic effect, $f_2=\frac9{10}$, and second, to
    compensate for the polarization, $f_2=\frac34$."*

    So all three coefficients this project has argued about are the
    antecedent's, reached through one parameter it names. **S31 had believed
    $16/15$ was a departure from the paper; it is (dif-damp-correct) at
    $f_2=3/4$** --- decision S31a.

    **The default is the corrected form**, which is what the paper itself
    carries downstream: \S*The Visibility Function* builds the damping envelope
    from `dif-damp-correct`, cited by label.
    """
    from functions.spectra.decoupling import (
        F2_ANISOTROPIC,
        F2_DEFAULT,
        F2_POLARISED,
        F2_TIGHT_COUPLING,
        RecombinationHistory,
        diffusion_scale,
        quadrupole_from_f2,
    )
    from functions.background.flrw import PLANCK_MODEL_PHOTONS, PLANCK_OMEGA_B_H2

    # The paper's three values, as exact rationals where they are exact.
    assert F2_TIGHT_COUPLING == 1.0
    assert F2_ANISOTROPIC == 9.0 / 10.0
    assert F2_POLARISED == 3.0 / 4.0
    assert quadrupole_from_f2(F2_TIGHT_COUPLING) == 0.8
    assert abs(quadrupole_from_f2(F2_ANISOTROPIC) - 8.0 / 9.0) < 1e-15
    assert abs(quadrupole_from_f2(F2_POLARISED) - 16.0 / 15.0) < 1e-15

    # **The default is the released collision term's one input** (v1.5.0,
    # T-206): unpolarised Thomson scattering, fbar_2 = 1/10, since Paper 1
    # computes no polarisation (the PI, 26 November 2026). The 2026-10-15
    # default, the polarised 3/4, was for a factor on a path with no collision
    # term; the predecessor names F2_POLARISED.
    assert F2_DEFAULT == F2_ANISOTROPIC

    # A positive f_2 is required; the coefficient is a division by it.
    import pytest

    with pytest.raises(ValueError):
        quadrupole_from_f2(0.0)

    # And it moves k_D by the amount T-39 measured (619.92 -> 536.87 before
    # T-108 raised kappa'; 642.14 -> 556.11 after; 643.18 -> 557.01 since the
    # recombination grid went to 8000) on PLANCK_MODEL_PHOTONS, a factor of 0.866.
    # **The ratio is what T-39 is about and it has not moved across any of
    # the three**: 0.8660 at every pinning, to four figures. The pins move
    # with the rate; the factor is the finding.
    history = RecombinationHistory.build(PLANCK_MODEL_PHOTONS, omega_b_h2=PLANCK_OMEGA_B_H2)
    zero = np.zeros_like(history.eta)
    tight = float(diffusion_scale(history, r_of_eta=zero,
                                  f_2=F2_TIGHT_COUPLING)(history.eta_star))
    corrected = float(diffusion_scale(history, r_of_eta=zero,
                                      f_2=F2_POLARISED)(history.eta_star))
    released = float(diffusion_scale(history, r_of_eta=zero)(history.eta_star))
    # **619.92 until 2026-10-21; 642.14 after T-108; 643.18 since
    # 2026-10-30.** k_D follows kappa', and kappa' was low by 1/h: the
    # released Thomson scale used c/H_0 at h = 1 on a docstring's claim that
    # the surviving h "cancels", which it does not. This number is PINNED,
    # not derived, so it moves when the rate it is built from is corrected --
    # and it moving is the point. D20 carries T-108's measurement; the +3.6%
    # there is its damping half.
    #
    # **The third move is T-180**: `RecombinationHistory.build`'s `n_eta`
    # went 4000 -> 8000 under P1-T's ruling on `P1B->P1T #18`, because
    # `c12`'s bound wants 21.5 samples across the visibility FWHM and 4000
    # gave 10.0. kappa' is read off that grid, so k_D follows it here as it
    # followed the h correction there -- +0.16%, which is the size of a
    # quadrature improvement rather than of a physics change, and the ratio
    # above is untouched at 0.8660.
    #
    # **The fourth move is v1.5.0's helium (T-208)**, 2026-12-01: the
    # recombination carries n_H = (1 - Y_p) n_b with Y_p = 0.245, which
    # lowers kappa' and moves the visibility maximum from z = 1079.4 to
    # 1088.1. Both pins fall by 4.5% (643.18 -> 614.53, 557.01 -> 532.19), and
    # the ratio is 0.866 still.
    assert abs(tight - 614.53) < 1.0
    # The same T-108 shift on the f_2-corrected branch: 536.87 -> 556.11.
    # Both pinned values move together and by the same ~3.6%, which is the
    # check that this is kappa' and not something that reached only one of
    # them. T-39's RATIO -- what f_2 is worth -- is unchanged by it.
    assert abs(corrected - 532.19) < 1.0
    assert abs(corrected / tight - 0.866) < 0.005
    # **v1.5.0: the default is the unpolarised 9/10 (T-206), 8/9 in the
    # coefficient**, and k_D at R = 0 is 583.0: sqrt(9/10) of the tight
    # coupling value, as the one input says it must be.
    assert abs(released - 583.0) < 1.0
    assert abs(released / tight - (9.0 / 10.0) ** 0.5) < 1e-6


def test_t191_one_kappa_makes_the_visibility_the_derivative_of_the_opacity():
    r"""**Finding T-191.** On a line-of-sight grid, $W$ and $\mathcal V$ come
    from one $\kappa$ integrated there, so they are a function and its
    derivative and $\int\mathcal V-[W]$ is quadrature: it falls by four when
    the step halves. Interpolating the two separately, as every grid did
    before v1.4.0, froze the recombination grid's own trapezoid bias into
    every finer grid --- $8.6\times10^{-4}$ on Planck at any step.
    """
    from functions.background.flrw import PLANCK_MODEL_PHOTONS, PLANCK_OMEGA_B_H2

    history = RecombinationHistory.build(PLANCK_MODEL_PHOTONS, omega_b_h2=PLANCK_OMEGA_B_H2)
    kp, op, vi = history.weights_on(history.eta)
    assert np.array_equal(kp, history.kappa_prime)
    assert np.array_equal(op, history.opacity)
    assert np.array_equal(vi, history.visibility)

    gaps, frozen = [], []
    for n in (16000, 32000, 64000):
        eta = np.linspace(history.eta[0], history.background.eta_0, n)
        kp, op, vi = history.weights_on(eta)
        assert np.array_equal(vi, kp * op)
        gaps.append(abs(np.trapezoid(vi, eta) - (op[-1] - op[0])))
        old_v = np.interp(eta, history.eta, history.visibility)
        old_w = np.interp(eta, history.eta, history.opacity)
        frozen.append(abs(np.trapezoid(old_v, eta) - (old_w[-1] - old_w[0])))
    for coarse, fine in zip(gaps, gaps[1:]):
        assert 3.9 < coarse / fine < 4.1
    assert min(frozen) > 0.9 * max(frozen)      # the floor the repair removes
