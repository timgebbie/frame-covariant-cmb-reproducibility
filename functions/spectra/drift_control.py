r"""Step 1 of v1.6.0, the seamless control: the hierarchy's own second-order drift, switched on,
against the deflection Step 2 applies as a remapping (`sec:v160-construction`, gates (p), (q), (r)
and (v); P1-T's specification of 16 December).

**The pairs.** Two first-order modes, a temperature mode $\mathbf k_T$ and a lens mode $\mathbf k_L$,
on the released path's Planck background in the Newtonian threading ($\sigma_{ab}=0=\omega_a$,
$A_a=\mathrm D_a\Phi_A$, conformally flat sections with $\Phi_C=\Phi_H$). `PAIRS` is the set named
before the run. Everything is bilinear, so each mode is carried as one complex plane wave and the
pair's second-order field as their product's; the two sides of every gate are built from the same
two waves.

**The first-order field at the time of the ray** (§2: the hierarchy's late multipoles will not do,
since its closure at $\ell_{\max}=32$ returns the free-streaming front down the ladder). It is the
integral solution in direction space, the released assembly's three slots with the endpoint moved
from $\eta_0$ to $\eta_r$:

$$\tau^{(1)}(\mathbf x,\mathbf e,\eta_r)=e^{i\mathbf k\cdot\mathbf x}F(\mu,\eta_r),\qquad
F(\mu,\eta_r)=\frac1{W(\eta_r)}\int_0^{\eta_r}d\eta\,e^{ik\mu(\eta-\eta_r)}
\big[a_0+a_1\,ik\mu+a_2(ik\mu)^2\big],$$

$\mu=\hat{\mathbf k}\cdot\mathbf e$ with $\mathbf e$ the photon's direction, and $a_0=-\mathcal VG+W(C_0-G')+
\mathcal Vq/3$, $a_1=-\mathcal V(\hat v_B+C_2)$, $a_2=\mathcal Vq/k^2$ from `line_of_sight_inputs`
($G=C_1^{\rm grav}-C_2'$, $q=\bar f_2\tau_2$). Its Legendre projection is `three_slots` at $\eta_r$.
In this frame $C_2\equiv0$, so the by-parts end-point terms are a monopole and the drift, which reads
$\partial_\mathbf e\tau$, sees none of them.

**The drift**, $\mathcal D=G^a_\perp\partial\tau^{(1)}/\partial e^a$ with $G_a=\mathrm D_a(\Phi_A-\Phi_H)$
of the lens mode, is evaluated from Table I's aberration rows, Eq. (42) with $A\to G$,
$$\mathcal D^{A_\ell}=-(\ell-1)G^{\langle a_\ell}\tau^{A_{\ell-1}\rangle}
+\frac{(\ell+1)(\ell+2)}{2\ell+3}G_b\tau^{bA_\ell},$$
on the PSTF amplitudes $\tau^{A_m}=t_m\hat k^{\langle A_m\rangle}$ of the field above
($F=\sum_mt_m\beta_mP_m(\mu)$, $\beta_m=m!/(2m-1)!!$), and contracted back:
$\mathcal D(\mathbf e)=(G\cdot\mathbf e)\,\mathcal A+(G\cdot\hat{\mathbf k}_T-\mu\,G\cdot\mathbf e)\,\mathcal B$.
The rows give $\mathcal A\equiv0$ order by order and $\mathcal B=\sum_mt_m\beta_mP_m'=\partial_\mu F$: the
multipole form is $G_\perp\cdot\partial_\mathbf e\tau$, and `drift_rows` returns both so the build checks it.

**The second-order field** at the observer is the integral solution along the background ray,
$\tau^{(2)}(\mathbf n)=\int_0^{\eta_0}d\eta\,W(\eta)\,\mathcal D\big((\eta_0-\eta)\mathbf n,-\mathbf n,\eta\big)$:
no hierarchy, so no closure, and the drift's own $W$ for the photons scattered out.

**(q)'s target**, exchanging the two integrals:
$\sum_s\{\nabla_\theta\psi_s\cdot\nabla_\theta\tau_s-\Delta\mathbf e_\perp(\chi_s)\cdot
\partial_\mathbf e\tau_s|_{\rm intrinsic}\}$, with
$\psi_s=-\int_0^{\chi_s}d\chi\frac{\chi_s-\chi}{\chi_s\chi}(\Phi_A-\Phi_H)$ and
$\Delta\mathbf e_\perp=-\int_0^{\chi_s}d\chi\,\nabla_\perp(\Phi_A-\Phi_H)$. Its first term's gradient acts
through the source's position (`gradient="position"`); the full angular gradient of
$\tau_s(\mathbf n)$ adds $-\boldsymbol\alpha_s\cdot\partial_\mathbf e\tau_s|_{\rm intrinsic}$
(`gradient="full"`), which the exchange does not produce. Which one (q) scores is P1-T's.

**Units.** $k$ in $H_0/c$, $\chi=\eta_0-\eta$ comoving, gradients comoving.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from functions.spectra import two_frame as _two_frame

__all__ = ["Pair", "PAIRS", "Sky", "sky", "field_bracket", "field_at_ray_time",
           "multipole_amplitudes", "legendre_coefficients", "drift_rows", "lens_potential", "second_order_sky",
           "target_sky", "harmonic_amplitude"]


@dataclass(frozen=True)
class Pair:
    """A temperature mode and a lens mode, $k$ in $H_0/c$, at an angle between them."""

    k_t: float
    k_l: float
    angle_deg: float


#: The control's pairs, named before the run: $\ell\approx k_Tr_\theta$ near 47 and 94, $L$ near 5,
#: 16 and 47, three angles including 0 and 90 degrees.
PAIRS = tuple(Pair(k_t, k_l, a) for k_t in (15.0, 30.0) for k_l in (3.0, 10.0, 30.0)
              for a in (0.0, 60.0, 90.0))
#: The same pairs with the roles swapped: the drift's second ordering, the temperature mode's
#: $G$ on the lens mode's $\partial_e\tau$. A slip that reads the wrong mode's potential passes
#: one ordering and not both.
PAIRS_SECOND = tuple(Pair(p.k_l, p.k_t, p.angle_deg) for p in PAIRS)


@dataclass(frozen=True)
class Sky:
    """Directions $\\mathbf n$: Gauss--Legendre in $\\cos\\theta$, uniform in $\\phi$."""

    cos_theta: np.ndarray
    weight: np.ndarray
    phi: np.ndarray


def sky(n_theta: int, n_phi: int) -> Sky:
    cos_theta, weight = np.polynomial.legendre.leggauss(int(n_theta))
    phi = np.linspace(0.0, 2.0 * math.pi, int(n_phi), endpoint=False)
    return Sky(cos_theta, weight, phi)


def field_bracket(k: float, env) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """$a_0,a_1,a_2$: the three slots' integrand in direction space, on `env.eta`."""
    history = _two_frame.mode_history(k, env)
    newtonian, _ = _two_frame.coefficient_sets(k, env, source="paper 1", history=history)
    s, damping = _two_frame.line_of_sight_inputs(k, newtonian, env)
    if damping != 1.0:
        raise ValueError("the control is built on A-5's path, where the hierarchy damps")
    if np.any(s.c2):
        raise ValueError("C_2 is not zero: this is not the Newtonian threading")
    q = np.zeros_like(s.eta) if s.quadrupole is None else s.quadrupole
    g = s.c1_grav - s.c2_prime
    g_prime = s.c1_grav_prime - s.c2_second
    a0 = -s.visibility * g + s.opacity * (s.c0 - g_prime) + s.visibility * q / 3.0
    a1 = -s.visibility * (s.v_hat_b + s.c2)
    a2 = s.visibility * q / k**2
    return a0, a1, a2


def _cumulative(f: np.ndarray, x: np.ndarray) -> np.ndarray:
    out = np.zeros_like(f)
    out[..., 1:] = np.cumsum(0.5 * (f[..., 1:] + f[..., :-1]) * np.diff(x), axis=-1)
    return out


def field_at_ray_time(k: float, mu: np.ndarray, env, bracket) -> tuple[np.ndarray, np.ndarray]:
    r"""$F(\mu,\eta_r)$ and $\partial_\mu F$ at every $\eta_r$ of `env.eta`, shape `(mu, eta)`."""
    a0, a1, a2 = bracket
    eta = np.asarray(env.eta, dtype=float)
    opacity = np.asarray(env.opacity, dtype=float)
    ik = 1j * float(k)
    mu = np.asarray(mu, dtype=float)[:, None]
    phase = np.exp(ik * mu * eta[None, :])
    b = a0 + a1 * ik * mu + a2 * (ik * mu) ** 2
    db = a1 * ik + 2.0 * a2 * ik * ik * mu
    cb = _cumulative(b * phase, eta)
    back = np.exp(-ik * mu * eta[None, :]) / opacity[None, :]
    field = back * cb
    derivative = back * (_cumulative(db * phase, eta)
                         + ik * (_cumulative(eta * b * phase, eta) - eta[None, :] * cb))
    return field, derivative


def _beta(m: np.ndarray) -> np.ndarray:
    """$\\beta_m=m!/(2m-1)!!$, by its ratio $\\beta_{m}/\\beta_{m-1}=m/(2m-1)$."""
    out = np.ones(m.size)
    for i in range(1, m.size):
        out[i] = out[i - 1] * m[i] / (2.0 * m[i] - 1.0)
    return out


def multipole_amplitudes(field: np.ndarray, mu: np.ndarray, weight: np.ndarray,
                         ell_max: int) -> np.ndarray:
    r"""PSTF amplitudes $t_m$, $m=0\ldots\ell_{\max}$, with $F=\sum_mt_m\beta_mP_m(\mu)$, from `field`
    on the Gauss--Legendre nodes `mu`: $t_m=\frac{2m+1}{2\beta_m}\int F P_m\,d\mu$."""
    m = np.arange(int(ell_max) + 1)
    legendre = np.polynomial.legendre.legvander(np.asarray(mu, dtype=float), int(ell_max)).T
    projection = (legendre * np.asarray(weight)[None, :]) @ field
    return projection * ((2.0 * m + 1.0) / (2.0 * _beta(m)))[:, None]


def legendre_coefficients(field: np.ndarray, mu: np.ndarray, weight: np.ndarray,
                          ell_max: int) -> np.ndarray:
    r"""$c_m=\beta_mt_m=\frac{2m+1}2\int FP_m\,d\mu$: the PSTF amplitudes with their
    normalisation multiplied in, finite at every $m$ (T-226).

    $\beta_m$ falls as $2^{-m}$ and $1/\beta_m$ overflows double precision at $m=1030$, so
    $t_m$ cannot be held above it. `drift_rows(..., legendre=True)` reads $c_m$, and every
    product it forms is $\beta_mt_m$ already.
    """
    m = np.arange(int(ell_max) + 1)
    legendre = np.polynomial.legendre.legvander(np.asarray(mu, dtype=float), int(ell_max)).T
    projection = (legendre * np.asarray(weight)[None, :]) @ field
    return projection * ((2.0 * m + 1.0) / 2.0)[:, None]


def drift_rows(t: np.ndarray, mu: np.ndarray, *, legendre: bool = False
               ) -> tuple[np.ndarray, np.ndarray]:
    r"""Table I's aberration rows on the amplitudes `t`, contracted with $\mathbf e^{A_\ell}$.

    $\mathcal D(\mathbf e)=(G\cdot\mathbf e)\mathcal A+(G\cdot\hat k-\mu\,G\cdot\mathbf e)\mathcal B$. Row one,
    $-(\ell-1)G^{\langle a_\ell}\tau^{A_{\ell-1}\rangle}$, gives $t_m$ the coefficients
    $-\frac{m(m+1)}{2m+1}$ on $(G\cdot\mathbf e)\beta_mP_m$ and $\frac m{2m+1}$ on $\beta_mP_m'$; row two,
    $\frac{(\ell+1)(\ell+2)}{2\ell+3}G_b\tau^{bA_\ell}$, gives $+\frac{m(m+1)}{2m+1}$ and
    $\frac{m+1}{2m+1}$. These are the rows reduced by two PSTF identities,
    $e_{A_\ell}G^{\langle a_\ell}X^{A_{\ell-1}\rangle}=(G\cdot\mathbf e)X(\mathbf e)-\frac{\ell-1}{2\ell-1}
    G^bX_{bA_{\ell-2}}e^{A_{\ell-2}}$ and $G^bX_{bA_m}e^{A_m}=G\cdot\nabla X(\mathbf e)/(m+1)$; each row is
    kept apart and the two summed, and `tests/test_drift_control.py` checks the reduction against
    explicit tensors.
    """
    m = np.arange(t.shape[0])
    # `legendre=True`: `t` holds c_m = beta_m t_m (`legendre_coefficients`), so the rows
    # carry no beta of their own, and nothing overflows at any m (T-226).
    beta = np.ones(m.size) if legendre else _beta(m)
    x = np.asarray(mu, dtype=float)
    legendre = np.polynomial.legendre.legvander(x, m[-1])               # (mu, m)
    derivative = np.zeros_like(legendre)
    for j in range(1, m.size):
        derivative[:, j] = np.polynomial.legendre.legval(
            x, np.polynomial.legendre.legder(np.eye(m.size)[j]))
    weight = (2.0 * m + 1.0)
    row_one_a = -m * (m + 1.0) / weight
    row_one_b = m / weight
    row_two_a = np.where(m >= 1, m * (m + 1.0) / weight, 0.0)
    row_two_b = np.where(m >= 1, (m + 1.0) / weight, 0.0)
    a = (legendre * (beta * (row_one_a + row_two_a))[None, :]) @ t
    b = (derivative * (beta * (row_one_b + row_two_b))[None, :]) @ t
    return a, b


def lens_potential(k_l: float, env, half: str = "both") -> np.ndarray:
    r"""The lens mode's $\Phi_A-\Phi_H$ on `env.eta`, or one half of it: `"A"`, $\Phi_A$, for
    $\mathcal D_A$; `"H"`, $-\Phi_H$, for $\mathcal D_H$, which carries its minus from Eq. (50)."""
    history = _two_frame.mode_history(k_l, env)
    return {"both": history.phi_a - history.phi_h, "A": history.phi_a,
            "H": -history.phi_h}[half]


def _geometry(pair: Pair, cos_theta: float, phi: np.ndarray):
    sin_theta = math.sqrt(max(0.0, 1.0 - cos_theta * cos_theta))
    beta = math.radians(pair.angle_deg)
    nx, nz = sin_theta * np.cos(phi), np.full_like(phi, cos_theta)
    mu_t = -cos_theta                                   # khat_T . e, e = -n
    mu_l = -(math.sin(beta) * nx + math.cos(beta) * nz)
    return mu_t, mu_l, math.cos(beta), pair.k_t * nz, pair.k_l * (-mu_l)


def second_order_sky(pair: Pair, grid: Sky, env, *, lens: np.ndarray, rows) -> np.ndarray:
    r"""$\tau^{(2)}(\mathbf n)$ on `grid`: the drift from `rows` (`drift_rows` at the grid's
    $\mu_T=-\cos\theta$), integrated along each ray with $W$."""
    eta = np.asarray(env.eta, dtype=float)
    opacity = np.asarray(env.opacity, dtype=float)
    chi = float(env.background.eta_0) - eta
    a_rows, b_rows = rows
    g = 1j * pair.k_l * lens                             # G = i k_L khat_L (Phi_A - Phi_H)
    out = np.zeros((grid.cos_theta.size, grid.phi.size), complex)
    for i, ct in enumerate(grid.cos_theta):
        mu_t, mu_l, cos_beta, kt_n, kl_n = _geometry(pair, float(ct), grid.phi)
        phase = np.exp(1j * np.outer(kt_n + kl_n, chi))
        drift = (mu_l[:, None] * a_rows[i][None, :]
                 + (cos_beta - mu_t * mu_l)[:, None] * b_rows[i][None, :]) * (g * opacity)[None, :]
        out[i] = np.trapezoid(phase * drift, eta, axis=1)
    return out


def target_sky(pair: Pair, grid: Sky, env, *, lens: np.ndarray, bracket,
               gradient: str = "position") -> np.ndarray:
    r"""(q)'s target on `grid`: each source lensed by its own $\psi_s$, and the aberration at
    emission. `gradient`:

    - `"position"`, as registered: the gradient through the source's position, with
      $-\Delta\mathbf e_\perp$ on the intrinsic direction dependence;
    - `"second"`, the registered second form: the whole sky's gradient, with
      $-(\Delta\mathbf e_\perp-\boldsymbol\alpha_s)$; it equals the first to rounding;
    - `"full"`, the reading v1.6.9 withdrew: the whole sky's gradient with
      $-\Delta\mathbf e_\perp$, which applies $\boldsymbol\alpha_s$ twice to the intrinsic part.
    """
    if gradient not in ("position", "second", "full"):
        raise ValueError("gradient is 'position', 'second' or 'full'")
    a0, a1, a2 = bracket
    eta = np.asarray(env.eta, dtype=float)
    chi = float(env.background.eta_0) - eta
    ik = 1j * pair.k_t
    increasing = chi[::-1]
    out = np.zeros((grid.cos_theta.size, grid.phi.size), complex)
    for i, ct in enumerate(grid.cos_theta):
        mu_t, mu_l, cos_beta, kt_n, kl_n = _geometry(pair, float(ct), grid.phi)
        along = (lens[None, :] * np.exp(1j * np.outer(kl_n, chi)))[:, ::-1]
        first = _cumulative(along, increasing)
        moment = _cumulative(along * increasing[None, :], increasing)
        with np.errstate(divide="ignore", invalid="ignore"):
            alpha = -1j * pair.k_l * np.where(increasing > 0.0,
                                              first - moment / increasing[None, :], 0.0)
        bend = -1j * pair.k_l * first
        alpha, bend = alpha[:, ::-1], bend[:, ::-1]
        source = a0 + a1 * ik * mu_t + a2 * (ik * mu_t) ** 2
        intrinsic = a1 * ik + 2.0 * a2 * ik * ik * mu_t
        position = alpha * (1j * pair.k_t * chi * source)[None, :]
        if gradient == "position":
            terms = position - bend * intrinsic[None, :]
        else:
            whole = position - alpha * intrinsic[None, :]
            emission = bend if gradient == "full" else bend - alpha
            terms = whole - emission * intrinsic[None, :]
        out[i] = (cos_beta - mu_t * mu_l) * np.trapezoid(
            np.exp(1j * np.outer(kt_n, chi)) * terms, eta, axis=1)
    return out


def harmonic_amplitude(field: np.ndarray, grid: Sky, ell_max: int) -> np.ndarray:
    r"""$A_\ell=[\sum_m|a_{\ell m}|^2/(2\ell+1)]^{1/2}$, $\ell=0\ldots\ell_{\max}$, by an FFT in $\phi$ and
    normalised associated Legendre functions by recurrence in $\theta$."""
    n_phi = grid.phi.size
    fm = np.fft.fft(field, axis=1) * (2.0 * math.pi / n_phi)          # (theta, m)
    x = grid.cos_theta
    s = np.sqrt(1.0 - x * x)
    power = np.zeros(int(ell_max) + 1)
    p_mm = np.full_like(x, math.sqrt(1.0 / (4.0 * math.pi)))
    for m in range(0, int(ell_max) + 1):
        if m > 0:
            p_mm = -math.sqrt((2.0 * m + 1.0) / (2.0 * m)) * s * p_mm
        cols = [fm[:, m]] + ([fm[:, -m]] if m > 0 else [])
        previous, current = np.zeros_like(x), p_mm
        for ell in range(m, int(ell_max) + 1):
            if ell > m:
                a = math.sqrt((4.0 * ell * ell - 1.0) / (ell * ell - m * m))
                b = math.sqrt(((ell - 1.0) ** 2 - m * m) / (4.0 * (ell - 1.0) ** 2 - 1.0))
                previous, current = current, a * (x * current - b * previous)
            for col in cols:
                power[ell] += abs(np.sum(grid.weight * current * col)) ** 2
    ell = np.arange(int(ell_max) + 1)
    return np.sqrt(power / (2.0 * ell + 1.0))
