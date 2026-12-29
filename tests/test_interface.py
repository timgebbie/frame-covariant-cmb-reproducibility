"""S24's interface: the factorisation, its envelope, certificate and provenance,
and the lensing it applies after the primordial step.

One coarse transfer serves the solve's tests. A grid converged in k to 1e-3 runs
past the diffusion scale and costs minutes, so the arithmetic is checked on a
coarse grid with the convergence tolerance relaxed, and the tolerance itself is
checked on the same grid, where it must refuse: below the damping scale the
Doppler and Sachs--Wolfe tails of $j_\\ell^2$ have not died, even at $\\ell=2$.
Its lensing samples stop far short of the remapping's inputs, so `spectrum`
refuses it as it stands and reads it with the lensing set aside.

The lensing path is checked on a transfer built by hand over the remapping's
whole input range (`synthetic`): each sample a Gaussian bump in k, scaled so
the spectra take the physical shapes. The identities (w1) and (w2) hold for any
inputs; what the hand-built transfer cannot stand in for, the release's own
transfer, is the overnight run's.
"""

from __future__ import annotations

import dataclasses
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
from functions.spectra.lensing import remap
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


def _unlensed(held):
    """The coarse transfer with its lensing samples set aside: they stop at L = 40,
    far short of the remapping's inputs, so `spectrum` refuses them."""
    return dataclasses.replace(held, lensing_ell=None, lensing=None)


def _bumps(centres, k):
    """Each sample a Gaussian in k at k = l, its width growing with l as a
    transfer's does, so a tilt moves the spectra smoothly across the samples."""
    centre = np.asarray(centres, dtype=float)[:, None]
    return np.exp(-0.5 * ((k[None, :] - centre) / (0.15 * centre + 0.5)) ** 2)


@pytest.fixture(scope="module")
def synthetic():
    """A lensing transfer by hand, over the remapping's whole input range.

    At `REFERENCE_A_S` and Planck's n_s its unlensed $D_\\ell$ is a plateau with
    acoustic-like peaks every 300, about twice its troughs, and a damping tail,
    and its lensing potential peaks near L = 40 at the physical height; the
    interpolation is measured as `transfer` measures it.
    """
    h = s24.MODELS["PLANCK"].hubble_h
    k = np.linspace(s24.K_MIN, 3500.0, 14000)          # linear, as the interface's grid
    ell, lens = s24.TEMPERATURE_SAMPLE, s24.LENSING_SAMPLE
    power = primordial_power(k, n_s=PLANCK_N_S,
                             amplitude=s24.primordial_amplitude(s24.REFERENCE_A_S, PLANCK_N_S, h))
    l, big_l = ell.astype(float), lens.astype(float)
    d_ell = 2.0e-10 * (1.0 + 1.2 * (1.0 + np.cos(2 * np.pi * (l - 220.0) / 300.0)) / 2.0
                       * l / (l + 150.0)) * np.exp(-(l / 1300.0) ** 2)
    target = 2 * np.pi * d_ell / (l * (l + 1.0))
    target_psi = 2 * np.pi * 3.6e-7 / (big_l * (big_l + 1.0)) ** 2 \
        * (big_l / 40.0) / (1.0 + (big_l / 40.0) ** 2)
    values, lensing = _bumps(ell, k), _bumps(lens, k)
    values *= np.sqrt(target / s24._quadrature(ell, k, values, power))[:, None]
    lensing *= np.sqrt(target_psi / s24._quadrature(lens, k, lensing, power))[:, None]
    certificate = s24.Certificate(
        ell_min=int(ell[0]), ell_max=int(ell[-1]), k_min=float(k[0]), k_max=float(k[-1]),
        n_k=k.size, k_samples_per_period=1.0, eta_samples_per_period=1.0,
        damping_at_k_max=0.0, frame_difference=0.0,
        lensing_interpolation=s24._interpolation_error(ell, values, k, lens, lensing, h))
    provenance = s24.Provenance(code="by hand", commit=None, configuration="by hand",
                                controls={})
    held = s24.Transfer(model="PLANCK", configuration=s24.RELEASED, ell=s24._frozen(ell),
                        k=s24._frozen(k), values=s24._frozen(values), certificate=certificate,
                        provenance=provenance, lensing_ell=s24._frozen(lens),
                        lensing=s24._frozen(lensing))
    one = s24.spectrum(held, a_s=s24.REFERENCE_A_S, n_s=PLANCK_N_S)
    two = s24.spectrum(held, a_s=2.0 * s24.REFERENCE_A_S, n_s=PLANCK_N_S)
    return held, one, two


def test_the_transfer_is_the_released_line_of_sight(coarse):
    """Three modes recomputed as F9 computes them: the same numbers, bit for bit."""
    held, _ = coarse
    model = s24.MODELS["PLANCK"]
    bg = model.background
    env = two_frame.build_environment(
        K_MAX, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda, omega_r=bg.omega_r, nu_fraction=bg.nu_fraction,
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
        K_MAX, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda, omega_r=bg.omega_r, nu_fraction=bg.nu_fraction,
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


def test_the_lensing_potential_scales_as_the_temperature_does(synthetic):
    held, one, two = synthetic
    assert np.allclose(two.lensing_potential, 2.0 * one.lensing_potential,
                       rtol=1e-14, atol=0.0)
    assert one.lensing_truncation_sensitivity is not None
    assert np.array_equal(one.lensing_ell, s24.LENSING_SAMPLE)


def test_a_s_enters_exactly_linearly(coarse, relaxed):
    held = _unlensed(coarse[0])
    one = s24.spectrum(held, a_s=2.1e-9, n_s=PLANCK_N_S).unlensed
    other = s24.spectrum(held, a_s=7.77e-9, n_s=PLANCK_N_S).unlensed
    assert np.allclose(other, 3.7 * one, rtol=1e-14, atol=0.0)


def test_n_s_enters_only_through_the_primordial_power(coarse, relaxed):
    held = _unlensed(coarse[0])
    got = s24.spectrum(held, a_s=2.0e-9, n_s=0.9).unlensed
    amplitude = s24.primordial_amplitude(2.0e-9, 0.9, s24.MODELS["PLANCK"].hubble_h)
    power = primordial_power(held.k, n_s=0.9, amplitude=amplitude)
    want = [cl_covariant_route(int(l), held.k, held.values[i], power)
            for i, l in enumerate(held.ell)]
    assert np.array_equal(got, want)


def test_n_s_enters_the_lensing_potential_only_through_the_primordial_power(synthetic):
    held = synthetic[0]
    got = s24.spectrum(held, a_s=2.0e-9, n_s=0.9).lensing_potential
    amplitude = s24.primordial_amplitude(2.0e-9, 0.9, s24.MODELS["PLANCK"].hubble_h)
    power = primordial_power(held.k, n_s=0.9, amplitude=amplitude)
    want = [cl_covariant_route(int(l), held.k, held.lensing[i], power)
            for i, l in enumerate(held.lensing_ell)]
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
    held = _unlensed(coarse[0])
    c2 = s24.spectrum(held, a_s=2.1e-9, n_s=0.9649).unlensed[0]
    camb_c2 = 1.059591125302e+03 / 2.7255e6 ** 2      # reference/camb-tt-v1.2.0.csv, l = 2
    assert abs(c2 / camb_c2 - 1.0) < 0.03


def test_a_transfer_without_the_lensing_potential_is_not_lensed(coarse, relaxed):
    result = s24.spectrum(_unlensed(coarse[0]), a_s=1.0, n_s=PLANCK_N_S)
    assert result.lensed is None and result.second_order_change is None
    assert result.lensing_potential is None


def test_lensing_samples_short_of_the_remappings_inputs_are_refused(coarse, relaxed):
    held, _ = coarse
    assert held.certificate.lensing_interpolation is None
    with pytest.raises(ValueError, match="the remapping reads the temperature and the "
                                         "lensing potential at every multipole to 2000"):
        s24.spectrum(held, a_s=1.0, n_s=PLANCK_N_S)


def test_the_lensed_spectrum_is_the_remapping_of_the_unlensed(synthetic):
    held, one, _ = synthetic
    power = primordial_power(held.k, n_s=PLANCK_N_S, amplitude=s24.primordial_amplitude(
        s24.REFERENCE_A_S, PLANCK_N_S, s24.MODELS["PLANCK"].hubble_h))
    computed = s24._quadrature(held.ell, held.k, held.values, power)
    full, second = remap(*s24._remapping_inputs(held.ell, computed, held.lensing_ell,
                                                 one.lensing_potential))
    assert np.array_equal(one.lensed, one.unlensed + full[one.ell])
    assert np.array_equal(one.second_order_change, second[one.ell])
    assert np.max(np.abs(one.lensed / one.unlensed - 1.0)) > 1e-3      # it did lens


def test_only_the_multipoles_this_release_compares_are_returned(synthetic):
    held, one, _ = synthetic
    want = s24.TEMPERATURE_SAMPLE[s24.TEMPERATURE_SAMPLE <= s24.ELL_RANGE[1]]
    assert np.array_equal(one.ell, want)
    for array in (one.unlensed, one.lensed, one.second_order_change):
        assert array.shape == want.shape


def test_w1_the_lensed_spectrum_at_twice_a_s(synthetic):
    """(w1): the lensed spectrum at 2A_s is twice the remapping, by C^psi at 2A_s, of
    the unlensed spectrum at A_s, to 1e-10 of C_l."""
    held, one, two = synthetic
    power = primordial_power(held.k, n_s=PLANCK_N_S, amplitude=s24.primordial_amplitude(
        s24.REFERENCE_A_S, PLANCK_N_S, s24.MODELS["PLANCK"].hubble_h))
    computed = s24._quadrature(held.ell, held.k, held.values, power)
    full = remap(*s24._remapping_inputs(held.ell, computed, held.lensing_ell,
                                         two.lensing_potential))[0]
    want = 2.0 * (one.unlensed + full[one.ell])
    assert np.max(np.abs(two.lensed - want) / two.unlensed) < 1e-10


def test_w2_the_second_order_change_is_quadratic_in_a_s(synthetic):
    held, one, two = synthetic
    assert np.max(np.abs(two.second_order_change - 4.0 * one.second_order_change)
                  / two.unlensed) < 1e-10


def test_w3_the_higher_orders_are_recorded_and_small(synthetic):
    held, one, _ = synthetic
    second = one.second_order_change
    higher = one.lensed - one.unlensed - second
    assert np.any(higher)
    assert np.max(np.abs(higher)) < 0.1 * np.max(np.abs(second))


def test_the_interpolation_is_measured_and_enforced(synthetic):
    held = synthetic[0]
    measured = held.certificate.lensing_interpolation
    assert measured is not None and 0.0 < measured <= s24.INTERPOLATION_TOLERANCE
    sparse = dataclasses.replace(held, certificate=dataclasses.replace(
        held.certificate, lensing_interpolation=2.0 * s24.INTERPOLATION_TOLERANCE))
    with pytest.raises(ValueError, match="sampled too sparsely"):
        s24.spectrum(sparse, a_s=s24.REFERENCE_A_S, n_s=PLANCK_N_S)
    # The lensing's share of C_l, and so the error, is linear in A_s.
    near = dataclasses.replace(held, certificate=dataclasses.replace(
        held.certificate, lensing_interpolation=0.75 * s24.INTERPOLATION_TOLERANCE))
    s24.spectrum(near, a_s=s24.REFERENCE_A_S, n_s=PLANCK_N_S)
    with pytest.raises(ValueError, match="sampled too sparsely"):
        s24.spectrum(near, a_s=2.0 * s24.REFERENCE_A_S, n_s=PLANCK_N_S)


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
    {"ells": [2, 3001], "lensing_ells": [2, 10]}, {"lensing_ells": [2, 3001]},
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
                                                "solved", "a5", "free", 32), ell, K_MAX, 60,
                    controls),
        s24._record("PLANCK", s24.Configuration(s24.RELEASED.f_2, "printed", "radiation era",
                                                "solved", "a5", "fluid", 32), ell, K_MAX, 60,
                    controls),
        s24._record("PLANCK", s24.Configuration(s24.RELEASED.f_2, "printed", "radiation era",
                                                "solved", "a5", "free", 48), ell, K_MAX, 60,
                    controls),
        s24._record("PLANCK", s24.RELEASED, np.array([2, 5]), K_MAX, 60, controls),
        s24._record("PLANCK", s24.RELEASED, ell, K_MAX, 61, controls),
        s24._record("PLANCK", s24.RELEASED, ell, K_MAX, 60,
                    controls | {"functions.spectra.decoupling.Y_P": 0.0}),
    ]
    assert len({base, *map(s24._digest, others)}) == 1 + len(others)


def test_results_are_read_only(coarse, relaxed, synthetic):
    held, _ = coarse
    result = s24.spectrum(_unlensed(held), a_s=1.0, n_s=PLANCK_N_S)
    lensed = synthetic[1]
    for array in (held.ell, held.k, held.values, held.lensing, result.ell, result.unlensed,
                  lensed.lensed, lensed.second_order_change, lensed.lensing_potential):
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


def test_chunks_assemble_to_the_transfer_bit_for_bit():
    """A transfer run on several workers is the transfer run on one."""
    args = dict(configuration=s24.RELEASED, ells=np.array([2, 10, 30]), k_max=6.0,
                lensing_ells=np.array([2, 10, 30]))
    whole = s24.transfer("PLANCK", **args)
    parts = [s24.transfer_chunk("PLANCK", chunk=c, chunks=3, **args) for c in range(3)]
    assembled = s24.transfer("PLANCK", chunks=parts, **args)
    assert np.array_equal(assembled.values, whole.values)
    assert np.array_equal(assembled.lensing, whole.lensing)
    assert assembled.certificate == whole.certificate
    with pytest.raises(ValueError):
        s24.transfer("PLANCK", chunks=parts[:2], **args)
    with pytest.raises(ValueError):
        s24.transfer("PLANCK", chunks=parts + parts[:1], **args)


def test_the_lensing_halves_sum_to_the_lensing_potential():
    """Phi_A alone and -Phi_H alone, from the same modes, at the same samples."""
    args = dict(configuration=s24.RELEASED, ells=np.array([2, 10]), k_max=6.0,
                lensing_ells=np.array([2, 10, 30]))
    plain = s24.transfer("PLANCK", **args)
    split = s24.transfer("PLANCK", halves=True, **args)
    assert plain.lensing_halves is None
    assert np.array_equal(split.lensing, plain.lensing)
    a, h = split.lensing_halves
    assert np.allclose(a + h, split.lensing, rtol=0, atol=1e-15 * np.max(np.abs(split.lensing)))
    assert np.max(np.abs(a)) > 0 and np.max(np.abs(h)) > 0


def test_einstein_de_sitter_lensing_is_its_geometric_integral():
    """v1.7.0's (z1) and (z2) on a small grid: with no anisotropic stress the halves are one, and
    the lensing transfer is -2 Phi_A times its geometric integral by an independent quadrature."""
    import importlib.util
    from pathlib import Path
    script = Path(__file__).resolve().parents[1] / "scripts" / "diagnostic_d52_the_lensed_spectrum.py"
    spec = importlib.util.spec_from_file_location("d52_for_test", script)
    d52 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(d52)
    d52.MODEL, d52.K_MAXES = "CDM", {**d52.K_MAXES, "CDM": 30.0}
    lens = np.array([2, 5, 12, 30, 60])
    tr = s24.transfer("CDM", configuration=s24.RELEASED, ells=np.array([2, 10]), k_max=30.0,
                      lensing_ells=lens, halves=True)
    a, h = tr.lensing_halves
    assert np.max(np.abs(a - h)) <= 1e-12 * np.max(np.abs(a))
    z = d52.geometric_check(tr)
    assert z["misses"][-1] < 1e-4 and z["steps_agree"] < 1e-6 and z["stress"] < 1e-12
