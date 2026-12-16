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

Every Wigner $d$ comes from its three-term recurrence in $\ell$ at fixed $m,m'$,
vectorised over the nodes; nothing is tabulated.
"""

from __future__ import annotations

import math

import numpy as np

#: Gauss--Legendre nodes per multipole of the input range, as CAMB's default.
NODES_PER_MULTIPOLE = 1.4


def lensed_change(cl: np.ndarray, cl_psi: np.ndarray, *,
                  nodes: int | None = None) -> np.ndarray:
    r"""$\Delta C_\ell=\tilde C_\ell-C_\ell$ for $\ell=0\ldots\ell_{\max}$.

    `cl` and `cl_psi` are the raw temperature and lensing-potential spectra,
    indexed by $\ell$ from 0, of one length $\ell_{\max}+1$; their $\ell<2$
    entries are not read. The result near $\ell_{\max}$ lacks the power the
    remapping would bring from beyond it, so it is read well below the top.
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

    # 2. The change in the correlation function, the unlensed part subtracted.
    dxi = np.zeros(n)
    for l, p, dm11, d2m2 in zip(range(lmax + 1), _d(0, 0, lmax, x), _d(1, -1, lmax, x),
                                _d(2, -2, lmax, x)):
        if weight_t[l] == 0.0:
            continue
        x2 = np.exp(-llp1[l] * sigma2 / 2.0)
        c2 = llp1[l] * cg2 / 2.0
        dxi += weight_t[l] * (np.expm1(-llp1[l] * sigma2 / 2.0) * p
                              + x2 * c2 * dm11
                              + x2 * c2 * c2 * (p + d2m2) / 4.0)

    # 3. Back to multipoles.
    out = np.zeros(lmax + 1)
    weighted = 2.0 * math.pi * w * dxi
    for l, p in zip(range(lmax + 1), _d(0, 0, lmax, x)):
        out[l] = float(np.dot(weighted, p))
    out[:2] = 0.0
    return out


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
