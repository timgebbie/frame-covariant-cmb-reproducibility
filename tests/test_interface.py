"""S24's interface: the factorisation, its envelope, certificate and provenance.

One coarse transfer serves every test. A grid converged in k to 1e-3 runs past
the diffusion scale and costs minutes, so the arithmetic is checked on a coarse
grid with the convergence tolerance relaxed, and the tolerance itself is checked
on the same grid, where it must refuse: below the damping scale the Doppler and
Sachs--Wolfe tails of $j_\\ell^2$ have not died, even at $\\ell=2$.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from functions.background.flrw import PLANCK_N_S
from functions.provenance import package_digest
from functions.spectra import interface as s24
from functions.spectra import two_frame
from functions.spectra.angular import cl_covariant_route
from functions.spectra.bessel_table import BesselTable
from functions.spectra.decoupling import F2_DEFAULT
from functions.spectra.integral_solution import required_multipoles
from functions.spectra.line_of_sight import kernel_set, three_slots
from functions.spectra.pipeline import ETA_POINTS_PER_PERIOD, primordial_power
from functions.spectra.transfer import shape_parameter

ELLS = [2, 4]
LENSING_ELLS = [2, 10, 40]
K_MAX = 20.0


@pytest.fixture(scope="module")
def coarse(tmp_path_factory):
    checkpoint = tmp_path_factory.mktemp("s24") / "planck.npz"
    held = s24.transfer("PLANCK", configuration=s24.RELEASED, ells=ELLS,
                        k_max=K_MAX, lensing_ells=LENSING_ELLS, checkpoint=checkpoint)
    return held, checkpoint


@pytest.fixture
def relaxed(monkeypatch):
    monkeypatch.setattr(s24, "TRUNCATION_TOLERANCE", 1.0)


def test_the_transfer_is_the_released_line_of_sight(coarse):
    """Three modes recomputed as F9 computes them: the same numbers, bit for bit."""
    held, _ = coarse
    model = s24.MODELS["PLANCK"]
    bg = model.background
    env = two_frame.build_environment(
        K_MAX, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda, omega_r=bg.omega_r,
        omega_b_h2=model.omega_b_h2,
        transfer_gamma=shape_parameter(bg.omega_m, model.hubble_h),
        hubble_h=model.hubble_h, f_2=F2_DEFAULT, line_of_sight_weight="printed",
        acoustic_start="radiation era", potential="solved", transition="a5")
    ells = np.array(ELLS)
    needed = required_multipoles(ells)
    eta_0 = float(env.background.eta_0)
    table = BesselTable.build(ell_max=int(needed.max()), ells=needed,
                              x_max=float(held.k[-1] * (eta_0 - env.eta[0])) + 20.0)
    for j in (0, held.k.size // 2, held.k.size - 1):
        k = float(held.k[j])
        kernels = kernel_set(ells, k, eta=env.eta, eta_0=eta_0, table=table)
        newtonian, _ = two_frame.covariant_coefficient_sets(k, env)
        sources, damping = two_frame.line_of_sight_inputs(k, newtonian, env)
        assert np.array_equal(three_slots(kernels, sources).transfer(damping),
                              held.values[:, j])


def test_the_lensing_potential_is_the_weyl_potential_projected(coarse):
    """(87) with both halves, recomputed for three modes from their histories."""
    from scipy.special import spherical_jn

    held, _ = coarse
    model = s24.MODELS["PLANCK"]
    bg = model.background
    env = two_frame.build_environment(
        K_MAX, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda, omega_r=bg.omega_r,
        omega_b_h2=model.omega_b_h2,
        transfer_gamma=shape_parameter(bg.omega_m, model.hubble_h),
        hubble_h=model.hubble_h, f_2=F2_DEFAULT, line_of_sight_weight="printed",
        acoustic_start="radiation era", potential="solved", transition="a5")
    eta_0 = float(env.background.eta_0)
    chi, chi_star = eta_0 - env.eta, eta_0 - float(env.eta_star)
    inside = (chi > 0) & (chi <= chi_star)
    weight = np.where(inside, (chi_star - chi) / (chi_star * np.where(inside, chi, 1.0)), 0.0)
    assert list(held.lensing_ell) == LENSING_ELLS
    for j in (1, held.k.size // 2, held.k.size - 1):
        k = float(held.k[j])
        history = two_frame.mode_history(k, env)
        weyl = (history.phi_a - history.phi_h) * weight
        direct = [-np.trapezoid(weyl * spherical_jn(L, k * chi), env.eta)
                  for L in LENSING_ELLS]
        scale = np.max(np.abs(held.lensing), axis=1)     # each L's own size
        assert np.all(np.abs(held.lensing[:, j] - direct) <= 1e-5 * np.abs(direct)
                      + 1e-9 * scale), (held.lensing[:, j], direct)


def test_the_lensing_potential_scales_as_the_temperature_does(coarse, relaxed):
    held, _ = coarse
    one = s24.spectrum(held, a_s=2.1e-9, n_s=PLANCK_N_S)
    two = s24.spectrum(held, a_s=4.2e-9, n_s=PLANCK_N_S)
    assert np.allclose(two.lensing_potential, 2.0 * one.lensing_potential,
                       rtol=1e-14, atol=0.0)
    assert one.lensing_truncation_sensitivity is not None
    assert list(one.lensing_ell) == LENSING_ELLS


def test_a_s_enters_exactly_linearly(coarse, relaxed):
    held, _ = coarse
    one = s24.spectrum(held, a_s=2.1e-9, n_s=PLANCK_N_S).quadratic
    other = s24.spectrum(held, a_s=7.77e-9, n_s=PLANCK_N_S).quadratic
    assert np.allclose(other, 3.7 * one, rtol=1e-14, atol=0.0)


def test_n_s_enters_only_through_the_primordial_power(coarse, relaxed):
    held, _ = coarse
    got = s24.spectrum(held, a_s=2.0e-9, n_s=0.9).quadratic
    amplitude = s24.primordial_amplitude(2.0e-9, 0.9, s24.MODELS["PLANCK"].hubble_h)
    power = primordial_power(held.k, n_s=0.9, amplitude=amplitude)
    want = [cl_covariant_route(int(l), held.k, held.values[i], power)
            for i, l in enumerate(held.ell)]
    assert np.array_equal(got, want)


def test_the_amplitude_is_plancks(coarse, relaxed):
    """(186)'s amplitude from Planck's A_s, and C_2 in (dT/T)^2 against CAMB's.

    The coarse grid stops at k = 20, where the l = 2 integral still lacks about
    2%; a factor in the normalisation (4 for the brightness, 2 pi, 25/9) is
    far outside 3%.
    """
    h = s24.MODELS["PLANCK"].hubble_h
    k_pivot = 0.05 * 2997.92458 / h
    assert s24.primordial_amplitude(2.1e-9, 0.9649, h) == pytest.approx(
        2.0 * math.pi**2 * (3.0 / 5.0) ** 2 * 2.1e-9 * k_pivot ** (1.0 - 0.9649),
        rel=1e-15)
    held, _ = coarse
    c2 = s24.spectrum(held, a_s=2.1e-9, n_s=0.9649).quadratic[0]
    camb_c2 = 1.059591125302e+03 / 2.7255e6 ** 2      # reference/camb-tt-v1.2.0.csv, l = 2
    assert abs(c2 / camb_c2 - 1.0) < 0.03


def test_the_quartic_waits_for_v160s_lensing(coarse, relaxed):
    held, _ = coarse
    result = s24.spectrum(held, a_s=1.0, n_s=PLANCK_N_S)
    assert result.quartic is None
    assert result.total is result.quadratic


def test_a_k_grid_short_of_the_damping_scale_is_refused(coarse):
    held, _ = coarse
    assert held.certificate.damping_at_k_max > 0.99
    with pytest.raises(ValueError, match="has not converged at l = \\[2, 4\\]"):
        s24.spectrum(held, a_s=1.0, n_s=PLANCK_N_S)


@pytest.mark.parametrize("a_s, n_s", [(1.0, 0.79), (1.0, 1.41), (0.0, 0.96),
                                      (-1.0, 0.96), (math.nan, 0.96),
                                      (math.inf, 0.96)])
def test_the_primordial_envelope_raises(coarse, a_s, n_s):
    held, _ = coarse
    with pytest.raises(ValueError):
        s24.spectrum(held, a_s=a_s, n_s=n_s)


@pytest.mark.parametrize("change", [
    {"ells": [1]}, {"ells": [1001]}, {"ells": [2.0]}, {"ells": []},
    {"model": "EdS"}, {"k_max": 0.01}, {"k_max": math.inf},
])
def test_the_solve_envelope_raises_before_computing(change):
    call = {"model": "PLANCK", "ells": ELLS, "k_max": K_MAX} | change
    with pytest.raises(ValueError):
        s24.transfer(call.pop("model"), configuration=s24.RELEASED, **call)


def test_the_configuration_is_required():
    with pytest.raises(TypeError):
        s24.transfer("PLANCK", ells=ELLS, k_max=K_MAX)
    with pytest.raises(TypeError):
        s24.transfer("PLANCK", configuration=None, ells=ELLS, k_max=K_MAX)


@pytest.mark.parametrize("name, value", [("B_SLOT_REPAIR", True),
                                         ("BULK_SOURCE_CONTROLS", {"x": True}),
                                         ("A5_READING", {"factor": False})])
def test_a_diagnostic_control_is_refused(monkeypatch, name, value):
    monkeypatch.setattr(two_frame, name, value)
    with pytest.raises(RuntimeError, match=name):
        s24.transfer("PLANCK", configuration=s24.RELEASED, ells=ELLS, k_max=K_MAX)


def test_the_certificate_measures_the_run(coarse):
    held, _ = coarse
    c = held.certificate
    assert (c.ell_min, c.ell_max) == (2, 4)
    assert (c.k_min, c.k_max, c.n_k) == (s24.K_MIN, K_MAX, held.k.size)
    assert abs(c.k_samples_per_period - 3.0) < 0.1          # T-56's grid
    assert c.eta_samples_per_period >= ETA_POINTS_PER_PERIOD  # T-3's grid
    assert c.frame_difference < 1e-12                        # l >= 2: one spectrum


def test_the_provenance_names_the_code_and_the_controls(coarse):
    held, _ = coarse
    p = held.provenance
    assert p.code == package_digest()
    assert p.commit is None or len(p.commit) == 40
    assert p.controls == s24.controls()


def test_the_configuration_digest_moves_with_what_moves_the_numbers():
    ell, controls = np.array(ELLS), s24.controls()
    base = s24._digest(s24._record("PLANCK", s24.RELEASED, ell, K_MAX, 60, controls))
    assert base == s24._digest(s24._record("PLANCK", s24.RELEASED, ell, K_MAX, 60,
                                           dict(controls)))
    others = [
        s24._record("PLANCK", s24.RELEASED, ell, K_MAX, 60, controls, np.array([2, 10])),
        s24._record("LCDM", s24.RELEASED, ell, K_MAX, 60, controls),
        s24._record("PLANCK", s24.Configuration(0.75, "printed", "radiation era",
                                                "solved", "a5"), ell, K_MAX, 60,
                    controls),
        s24._record("PLANCK", s24.RELEASED, np.array([2, 5]), K_MAX, 60, controls),
        s24._record("PLANCK", s24.RELEASED, ell, K_MAX, 61, controls),
        s24._record("PLANCK", s24.RELEASED, ell, K_MAX, 60,
                    controls | {"functions.spectra.decoupling.Y_P": 0.0}),
    ]
    assert len({base, *map(s24._digest, others)}) == 1 + len(others)


def test_results_are_read_only(coarse, relaxed):
    held, _ = coarse
    result = s24.spectrum(held, a_s=1.0, n_s=PLANCK_N_S)
    for array in (held.ell, held.k, held.values, result.quadratic):
        with pytest.raises(ValueError):
            array[0] = 0


class _Recomputed(Exception):
    pass


def _refuse_to_compute(*args, **kwargs):
    raise _Recomputed


def test_a_checkpoint_resumes_its_own_run_and_nothing_else(coarse, monkeypatch,
                                                            tmp_path):
    held, checkpoint = coarse
    monkeypatch.setattr(s24, "kernel_set", _refuse_to_compute)
    again = s24.transfer("PLANCK", configuration=s24.RELEASED, ells=ELLS,
                         k_max=K_MAX, lensing_ells=LENSING_ELLS, checkpoint=checkpoint)
    assert np.array_equal(again.values, held.values)
    assert np.array_equal(again.lensing, held.lensing)

    with np.load(checkpoint) as saved:
        arrays = {name: saved[name] for name in ("newtonian", "cdm", "lensing", "done")}
    foreign = tmp_path / "foreign.npz"
    np.savez(foreign, key=np.array("not this run"), **arrays)
    garbage = tmp_path / "garbage.npz"
    garbage.write_bytes(b"not a checkpoint")
    for path in (foreign, garbage):
        with pytest.raises(_Recomputed):
            s24.transfer("PLANCK", configuration=s24.RELEASED, ells=ELLS,
                         k_max=K_MAX, lensing_ells=LENSING_ELLS, checkpoint=path)
