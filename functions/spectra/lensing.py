r"""The remapping of Step 2: lensing the temperature spectrum on the full sky.

v1.6.0's production route (`sec:v160-construction`, Step 2) takes the part of
the second-order operator that grows with $\ell$ as a remapping of the sky by
$\boldsymbol\alpha=\nabla_\theta\psi$, applied to the whole sky and not to its
expansion. For a Gaussian deflection independent of the temperature, the
remapped spectrum follows from the correlation functions, exactly in the
dispersion $\sigma^2(\beta)$ and to second order in the anisotropic part
$C_{\rm gl,2}(\beta)$ of the deflection's correlation:

$$\tilde\xi(\beta)=\sum_\ell\frac{2\ell+1}{4\pi}C_\ell\Big[X_\ell^2d^\ell_{00}
  +\tfrac12\ell(\ell+1)C_{\rm gl,2}X_\ell^2d^\ell_{1,-1}
  +\tfrac1{16}\ell^2(\ell+1)^2C_{\rm gl,2}^2X_\ell^2\big(d^\ell_{00}+d^\ell_{2,-2}\big)\Big],$$

$X_\ell^2=e^{-\ell(\ell+1)\sigma^2/2}$, $\sigma^2(\beta)=C_{\rm gl}(0)-C_{\rm gl}(\beta)$,
$C_{\rm gl}=\sum_L\frac{2L+1}{4\pi}L(L+1)C^\psi_Ld^L_{11}$ and
$C_{\rm gl,2}=\sum_L\frac{2L+1}{4\pi}L(L+1)C^\psi_Ld^L_{-1,1}$ (Challinor and Lewis
2005, as CAMB's `correlations` implements it). The change is integrated back,
$\Delta C_\ell=2\pi\int d\cos\beta\,\Delta\xi(\beta)\,d^\ell_{00}(\beta)$, on
Gauss--Legendre nodes over the whole sphere; the unlensed part is subtracted
before the sum, so the change is not a small difference of large numbers.

**What it conserves.** $C_{\rm gl,2}(0)=0$ and $\sigma^2(0)=0$, so $\Delta\xi(0)=0$ and
$\sum_\ell(2\ell+1)\Delta C_\ell=0$ over the inputs' range, up to the power the
remapping carries past its top: gate (t2). The change is first order in
$C^\psi$ at small deflection and exact in $\sigma^2$, so halving $\psi$ quarters it
up to the next order: gate (t1).

**Eq. (90)'s second-order change** is the same sum linearised in $C^\psi$:
$X_\ell^2\to1-\tfrac12\ell(\ell+1)\sigma^2$ and the $C_{\rm gl,2}$ term to its first
order, the $C_{\rm gl,2}^2$ term dropped. Both $\sigma^2$ and $C_{\rm gl,2}$ are linear in
$C^\psi$, so it is exactly bilinear in the two spectra, and quadratic in $A_s$
(gate (w2)); the remapping is linear in the temperature's spectrum at fixed
$C^\psi$ (gate (w1)); the remapping less it is the higher orders (w3). `remap`
forms both in one pass: the deflection's correlations and the Wigner functions
are shared, and they are most of the cost.

Every Wigner $d$ comes from its three-term recurrence in $\ell$ at fixed $m,m'$,
vectorised over the nodes; nothing is tabulated.
"""

from __future__ import annotations

import functools
import math

import numpy as np

#: Gauss--Legendre nodes per multipole of the input range, as CAMB's default.
NODES_PER_MULTIPOLE = 1.4


def remap(cl: np.ndarray, cl_psi: np.ndarray, *,
          nodes: int | None = None) -> tuple[np.ndarray, np.ndarray]:
    r"""The remapping's change $\tilde C_\ell-C_\ell$ to all orders in $\sigma^2$, and
    Eq. (90)'s second-order change, for $\ell=0\ldots\ell_{\max}$.

    `cl` and `cl_psi` are the raw temperature and lensing-potential spectra,
    indexed by $\ell$ from 0, of one length $\ell_{\max}+1$; their $\ell<2$
    entries are not read. Both results near $\ell_{\max}$ lack the power the
    remapping would bring from beyond it, so they are read well below the top.
    """
    cl = np.asarray(cl, dtype=float)
    cl_psi = np.asarray(cl_psi, dtype=float)
    if cl.ndim != 1 or cl.shape != cl_psi.shape or cl.size < 3:
        raise ValueError("cl and cl_psi must be one-dimensional, of one length, "
                         "and reach l = 2")
    lmax = cl.size - 1
    n = int(nodes) if nodes is not None else int(NODES_PER_MULTIPOLE * lmax) + 1
    x, w = np.polynomial.legendre.leggauss(n)
    ell = np.arange(lmax + 1, dtype=float)
    llp1 = ell * (ell + 1.0)
    use = ell >= 2
    weight_psi = np.where(use, (2.0 * ell + 1.0) / (4.0 * math.pi) * llp1 * cl_psi, 0.0)
    weight_t = np.where(use, (2.0 * ell + 1.0) / (4.0 * math.pi) * cl, 0.0)

    # 1. The deflection's correlations at every node.
    sigma2 = np.zeros(n)
    cg2 = np.zeros(n)
    for l, d11, dm11 in zip(range(lmax + 1), _d(1, 1, lmax, x), _d(1, -1, lmax, x)):
        if weight_psi[l] != 0.0:
            sigma2 += weight_psi[l] * (1.0 - d11)
            cg2 += weight_psi[l] * dm11

    # 2. The change in the correlation function, the unlensed part subtracted: to
    #    all orders in sigma^2, and its first order in C^psi, Eq. (90).
    dxi = np.zeros(n)
    dxi_2 = np.zeros(n)
    for l, p, dm11, d2m2 in zip(range(lmax + 1), _d(0, 0, lmax, x), _d(1, -1, lmax, x),
                                _d(2, -2, lmax, x)):
        if weight_t[l] == 0.0:
            continue
        x2 = np.exp(-llp1[l] * sigma2 / 2.0)
        c2 = llp1[l] * cg2 / 2.0
        dxi += weight_t[l] * (np.expm1(-llp1[l] * sigma2 / 2.0) * p
                              + x2 * c2 * dm11
                              + x2 * c2 * c2 * (p + d2m2) / 4.0)
        dxi_2 += weight_t[l] * (-llp1[l] * sigma2 / 2.0 * p + c2 * dm11)

    # 3. Back to multipoles.
    out = np.zeros(lmax + 1)
    out_2 = np.zeros(lmax + 1)
    weighted = 2.0 * math.pi * w * dxi
    weighted_2 = 2.0 * math.pi * w * dxi_2
    for l, p in zip(range(lmax + 1), _d(0, 0, lmax, x)):
        out[l] = float(np.dot(weighted, p))
        out_2[l] = float(np.dot(weighted_2, p))
    out[:2] = 0.0
    out_2[:2] = 0.0
    return out, out_2


def lensed_change(cl: np.ndarray, cl_psi: np.ndarray, *,
                  nodes: int | None = None) -> np.ndarray:
    r"""$\Delta C_\ell=\tilde C_\ell-C_\ell$, the remapping to all orders in $\sigma^2$ (`remap`)."""
    return remap(cl, cl_psi, nodes=nodes)[0]


def second_order_change(cl: np.ndarray, cl_psi: np.ndarray, *,
                        nodes: int | None = None) -> np.ndarray:
    r"""Eq. (90)'s change, first order in $C^\psi$ (`remap`)."""
    return remap(cl, cl_psi, nodes=nodes)[1]


def deflection_variance(cl_psi: np.ndarray) -> float:
    r"""$C_{\rm gl}(0)=\sum_L\frac{2L+1}{4\pi}L(L+1)C^\psi_L$, the deflection's variance per axis
    times two: the zero lag of its correlation."""
    cl_psi = np.asarray(cl_psi, dtype=float)
    ell = np.arange(cl_psi.size, dtype=float)
    use = ell >= 2
    return float(np.sum(np.where(use, (2.0 * ell + 1.0) / (4.0 * math.pi)
                                 * ell * (ell + 1.0) * cl_psi, 0.0)))


def cross_second_order_change(cl: np.ndarray, cl_psi: np.ndarray, zero_lag: float, *,
                              nodes: int | None = None) -> np.ndarray:
    r"""Eq. (90)'s change for two sources lensed by two potentials, $\psi_s$ and $\psi_{s'}$.

    `cl` is the sources' cross spectrum $C^{ss'}_\ell$ and `cl_psi` the deflections' cross
    spectrum $C^{\psi_s\psi_{s'}}_L$; `zero_lag` is
    $\tfrac12[C^{ss}_{\rm gl}(0)+C^{s's'}_{\rm gl}(0)]$, each source's own deflection variance
    (`deflection_variance`). Expanding $T_s(\mathbf n+\boldsymbol\alpha_s)T_{s'}(\mathbf n'+
    \boldsymbol\alpha_{s'})$ to second order in the deflections, with the deflections independent of
    the temperature: the cross gradient term reads the deflections' cross correlation at the
    separation, $C^{ss'}_{\rm gl}(\beta)$ and $C^{ss'}_{\rm gl,2}(\beta)$, and the two curvature terms
    each source's own variance at zero lag. With $s=s'$ it is `second_order_change`.
    """
    cl = np.asarray(cl, dtype=float)
    cl_psi = np.asarray(cl_psi, dtype=float)
    if cl.ndim != 1 or cl.shape != cl_psi.shape or cl.size < 3:
        raise ValueError("cl and cl_psi must be one-dimensional, of one length, "
                         "and reach l = 2")
    lmax = cl.size - 1
    n = int(nodes) if nodes is not None else int(NODES_PER_MULTIPOLE * lmax) + 1
    w, d00, d11, d1m1 = _rotation_matrices(lmax, n)
    ell = np.arange(lmax + 1, dtype=float)
    llp1 = ell * (ell + 1.0)
    use = ell >= 2
    weight_psi = np.where(use, (2.0 * ell + 1.0) / (4.0 * math.pi) * llp1 * cl_psi, 0.0)
    weight_t = np.where(use, (2.0 * ell + 1.0) / (4.0 * math.pi) * llp1 * cl, 0.0)
    cgl = weight_psi @ d11
    cg2 = weight_psi @ d1m1
    sigma2 = float(zero_lag) - cgl
    dxi = -sigma2 / 2.0 * (weight_t @ d00) + cg2 / 2.0 * (weight_t @ d1m1)
    out = d00 @ (2.0 * math.pi * w * dxi)
    out[:2] = 0.0
    return out


@functools.lru_cache(maxsize=2)
def _rotation_matrices(lmax: int, nodes: int):
    r"""Gauss--Legendre weights and $d^\ell_{00}$, $d^\ell_{11}$, $d^\ell_{1-1}$ at the nodes, as
    matrices over $\ell$, held for the calls of one record."""
    x, w = np.polynomial.legendre.leggauss(nodes)
    return (w, np.array(list(_d(0, 0, lmax, x))), np.array(list(_d(1, 1, lmax, x))),
            np.array(list(_d(1, -1, lmax, x))))


def _d(m: int, mp: int, lmax: int, x: np.ndarray):
    r"""$d^\ell_{m m'}(x)$ for $\ell=0\ldots\ell_{\max}$, yielded in order; zero below $|m|$.

    $\ell\sqrt{[(\ell+1)^2-m^2][(\ell+1)^2-m'^2]}\,d^{\ell+1}
     =(2\ell+1)[\ell(\ell+1)x-mm']\,d^\ell
     -(\ell+1)\sqrt{(\ell^2-m^2)(\ell^2-m'^2)}\,d^{\ell-1}$,
    started at $\ell=|m|$ from its closed form ($|m|=|m'|$ here).
    """
    if abs(m) != abs(mp):
        raise ValueError("only |m| = |m'| is needed and implemented")
    start = abs(m)
    if m == 0:
        first = np.ones_like(x)
    elif m == mp:
        first = ((1.0 + x) / 2.0) ** start
    else:
        first = ((1.0 - x) / 2.0) ** start
    zero = np.zeros_like(x)
    for _ in range(min(start, lmax + 1)):
        yield zero
    if start > lmax:
        return
    previous, current = zero, first
    yield current
    for l in range(start, lmax):
        if l == 0:
            following = x.copy()                        # d^1_00 = P_1
        else:
            a = l * math.sqrt(((l + 1) ** 2 - m * m) * ((l + 1) ** 2 - mp * mp))
            b = (2 * l + 1) * (l * (l + 1) * x - m * mp)
            c = (l + 1) * math.sqrt((l * l - m * m) * (l * l - mp * mp))
            following = (b * current - c * previous) / a
        previous, current = current, following
        yield current
