"""D53's products, checked where they can be checked without a run.

The Thomson products T1--T5 are the mixed second difference, in the field and in the baryon
velocity, of the exact boosted Thomson term (P1-T's check on the specification page, replayed
here); and the one table D53 integrates, `terms`, is those products on a plane wave.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import diagnostic_d53_the_remainder as d53  # noqa: E402


def _sphere(n_mu: int = 48, n_phi: int = 96):
    mu, w_mu = np.polynomial.legendre.leggauss(n_mu)
    phi = 2.0 * np.pi * np.arange(n_phi) / n_phi
    m, p = np.meshgrid(mu, phi, indexing="ij")
    w = (w_mu[:, None] * np.ones_like(p)).ravel() * (2.0 * np.pi / n_phi)
    s = np.sqrt(1.0 - m * m)
    e = np.stack([s * np.cos(p), s * np.sin(p), m], -1).reshape(-1, 3)
    return e, w


def _stf(a: np.ndarray) -> np.ndarray:
    a = 0.5 * (a + a.T)
    return a - np.trace(a) / 3.0 * np.eye(3)


def test_t1_to_t5_are_the_boosted_thomson_term_at_second_order():
    rng = np.random.default_rng(3)
    e, w = _sphere()
    y0, y1, y2 = rng.normal(), rng.normal(size=3), _stf(rng.normal(size=(3, 3)))
    octupole = np.einsum("ijk,ni,nj,nk->n", rng.normal(size=(3, 3, 3)), e, e, e)
    # Strip the octupole's l < 3 parts, so that y0, y1, y2 are the field's own moments.
    m0 = np.sum(w * octupole) / (4 * np.pi)
    m1 = 3 * np.einsum("n,ni->i", w * octupole, e) / (4 * np.pi)
    m2 = (15 / (8 * np.pi)) * np.einsum("n,nij->ij", w * octupole,
                                         np.einsum("ni,nj->nij", e, e) - np.eye(3) / 3)
    octupole = octupole - (m0 + e @ m1 + np.einsum("ij,ni,nj->n", m2, e, e))
    y = y0 + e @ y1 + np.einsum("ij,ni,nj->n", y2, e, e) + octupole

    def exact(eps: float, v: np.ndarray) -> np.ndarray:
        speed = np.linalg.norm(v)
        gamma = 1.0 / np.sqrt(1.0 - speed * speed)
        pi_n = 1.0 + 4.0 * eps * y
        d = gamma * (1.0 - e @ v)
        vh = v / speed
        e_b = (e + np.outer((gamma - 1.0) * (e @ vh), vh) - gamma * v) / d[:, None]
        pi_b, w_b = d ** 4 * pi_n, w / d ** 2
        b0 = np.sum(w_b * pi_b) / (4 * np.pi)
        b2 = (15 / (8 * np.pi)) * np.einsum("n,nij->ij", w_b * pi_b,
                                             np.einsum("ni,nj->nij", e_b, e_b) - np.eye(3) / 3)
        g_b = b0 + 0.1 * np.einsum("ij,ni,nj->n", b2, e_b, e_b)
        return d ** -3 * g_b - d * pi_n

    direction = rng.normal(size=3)
    direction /= np.linalg.norm(direction)
    h = 1e-3
    mixed = (exact(h, h * direction) - exact(h, -h * direction) - exact(-h, h * direction)
             + exact(-h, -h * direction)) / (4 * h * h) / 4
    products = d53.thomson_vector(e, direction, y0, y1, y2, y)
    total = sum(products.values())
    scale = np.max(np.abs(total))
    assert np.max(np.abs(mixed - total)) < 1e-4 * scale
    for name, term in products.items():
        if name != "T5" or np.max(np.abs(term)) > 1e-3 * scale:
            assert np.max(np.abs(mixed - (total - term))) > 1e-2 * scale, name


def test_the_table_d53_integrates_is_those_products_on_a_plane_wave():
    rng = np.random.default_rng(7)
    e, _ = _sphere(12, 24)
    k_f = rng.normal(size=3)
    k_g = rng.normal(size=3)
    k_f, k_g = k_f / np.linalg.norm(k_f), k_g / np.linalg.norm(k_g)
    y0, y1a, y2a, va = rng.normal(), rng.normal(), rng.normal(), rng.normal()
    y = rng.normal(size=e.shape[0])
    vector = d53.thomson_vector(e, va * k_g, y0, y1a * k_f,
                                y2a * (np.outer(k_f, k_f) - np.eye(3) / 3.0), y)
    table = d53.terms(e @ k_f, e @ k_g, float(k_f @ k_g), 1.0, 1.0)
    value = {"Y:V v": va * y, "V v y0": va * y0, "V v y1": va * y1a, "V v y2": va * y2a}
    for name in ("T1", "T2", "T3", "T4", "T5"):
        got = sum(c * value[key] for c, key in table[name])
        assert np.allclose(got, vector[name], atol=1e-13), name


def test_every_amplitude_the_table_names_is_built():
    class Env:
        opacity = np.ones(3)
        visibility = np.ones(3)

    one = np.ones(3)
    m = d53.Mode(k=1.0, phi_a=one, phi_h=one, phi_h_prime=one, v=1j * one, delta_b=one,
                 bracket=(), y0=one, y1=one, y2=one, monopole=0.0)
    built = set(d53.amplitudes(m, m, Env()))
    named = {key for parts in d53.terms(0.3, 0.4, 0.5, 1.0, 2.0).values() for _, key in parts}
    assert named == built
    assert set(d53.terms(0.3, 0.4, 0.5, 1.0, 2.0)) == set(d53.PRODUCTS)
