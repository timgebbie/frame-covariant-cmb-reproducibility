"""The flat patch and its exact remappings (functions/spectra/patch.py): F12's panel (d), D54."""

from __future__ import annotations

import math

import numpy as np
from scipy.ndimage import map_coordinates

from functions.spectra import patch as sky

PATCH = sky.Patch(128, math.radians(10.0))


def _field(seed=1):
    cl = 1.0 / (np.arange(3000) + 20.0) ** 2
    return sky.real_map(sky.gaussian_field(PATCH, cl, np.random.default_rng(seed)))


def test_lensing_is_the_remapping_by_the_gradient_of_psi():
    rng = np.random.default_rng(3)
    t_map = _field()
    psi_k = sky.gaussian_field(PATCH, 1e-12 / (np.arange(3000) + 5.0) ** 4, rng)
    ax, ay = sky.deflection(PATCH, psi_k)
    ii, jj = np.meshgrid(np.arange(PATCH.n), np.arange(PATCH.n), indexing="ij")
    direct = map_coordinates(t_map, [ii + ax, jj + ay], order=3, mode="grid-wrap")
    assert np.array_equal(sky.lensed(t_map, PATCH, psi_k), direct)


def test_no_motion_is_the_identity():
    t_map = _field()
    for angle in (0.0, 0.7, math.pi / 2):
        seen, doppler = sky.aberrated(t_map, PATCH, beta=0.0, angle=angle, centred=True)
        assert np.all(doppler == 1.0)
        assert np.max(np.abs(seen - t_map)) < 1e-9 * np.max(np.abs(t_map))


def test_the_local_scale_and_the_doppler_factor_are_the_exact_aberrations():
    """A step across the centre of the observed patch is D = gamma (1 + beta cos theta) steps of
    the threading's; D is the Doppler factor there."""
    beta = 1.2e-3
    gamma = 1.0 / math.sqrt(1.0 - beta * beta)
    c = PATCH.n // 2
    for angle in (0.0, math.pi / 4, math.pi / 2, math.pi):
        rows, columns, doppler = sky.aberration_map(PATCH, beta=beta, angle=angle, centred=True)
        assert (rows[c, c], columns[c, c]) == (c, c)
        step = 0.5 * (rows[c + 1, c] - rows[c - 1, c])
        expected = gamma * (1.0 + beta * math.cos(angle))
        assert abs(step - expected) < 5e-6
        assert abs(doppler[c, c] - expected) < 5e-6
