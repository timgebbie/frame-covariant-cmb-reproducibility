r"""v1.6.0's Step 3: the CDM threading's second-order operator, relabelled at the receiver (gate (s)).

P1-T's Step 3 page (supplement v1.6.10, the readings of (s) registered before the build). The
same pair of first-order modes as Step 1 (`drift_control`), the same first-order input (the
temperature mode's integral solution at the time of the ray, in the Newtonian threading), and
the drift of the CDM threading built from its three parts, never as the Newtonian drift plus
their difference:

- **the shear**, $+(\sigma^C\mathbf e)_\perp\cdot\partial_{\mathbf e}\tau$ with
  $\sigma^C_{ab}=\partial_{\langle a}v_{b\rangle}$: the aberration rows of Eq. (61), all three, kept
  apart and summed (`shear_rows`); the redshift column is the remainder's;
- **the sections' conformal factor**, $-\nabla_\perp\Phi_C\cdot\partial_{\mathbf e}\tau$ with
  $\Phi_C=\Phi_H+\mathcal HV$, $V(k)=v_c/k$: Eq. (42)'s rows with $A\to-\nabla\Phi_C$;
- **the sections' tilt** against the chart, $-\mathbf v_\perp\cdot\nabla\tau$: no rows, a chart
  term, in direction space.

$\mathbf v$ is the lens mode's CDM velocity relative to the Newtonian frame, the solve's $v_c$
(`FrameShift.v`), and the observer is in the CDM frame. The receiver's relabelling is
$R_{\rm obs}=\mathbf v_\perp(\mathbf x_0)\cdot\partial_{\mathbf e}\tau^{(1)}_{\rm obs}$, from Eq. (64)'s
rows (Eq. (42) with $A\to v$) at $\eta_0$; the emitter's term
$E_{\rm emit}=\int W\,\mathbf v_\perp\cdot\partial_{\mathbf e}S|_{\rm intrinsic}$ is the relabelling at the
emission event of the source's own direction dependence. (s) compares
$\tau^C_{\rm drift}-R_{\rm obs}$ with $\tau^N_{\rm drift}-E_{\rm emit}$.

**Conventions** are `drift_control`'s: a lens-mode scalar is $X(\eta)e^{i\mathbf k_L\cdot\mathbf x}$, so
$\nabla X=ik_L\hat{\mathbf k}_LX$, the vectors are $\mathbf v=iv_c\hat{\mathbf k}_Le^{i\mathbf k_L\cdot\mathbf x}$ and
$\sigma=-k_Lv_c(\hat{\mathbf k}_L\hat{\mathbf k}_L-\tfrac13)e^{i\mathbf k_L\cdot\mathbf x}$: every lens-mode quantity
carries the one overall sign of that representation, and every term below is linear in it.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from functions.spectra import two_frame as _two_frame
from functions.spectra.drift_control import Pair, Sky, _beta, _geometry


@dataclass(frozen=True)
class LensMode:
    """The lens mode's potentials and its CDM velocity relative to the Newtonian frame."""

    k: float
    phi_a: np.ndarray
    phi_h: np.ndarray
    v: np.ndarray                # v_c, the solve's
    conformal_h: np.ndarray

    def phi_c(self, sections: str = "cdm") -> np.ndarray:
        r"""$\Phi_C=\Phi_H+\mathcal Hv_c/k$, the CDM sections' conformal factor from Gauss; with
        `"newtonian"`, $\Phi_H$ (a recorded control)."""
        if sections == "newtonian":
            return self.phi_h
        if sections != "cdm":
            raise ValueError("sections is 'cdm' or 'newtonian'")
        return self.phi_h + self.conformal_h * self.v / self.k


def lens_mode(k: float, env) -> LensMode:
    history = _two_frame.mode_history(k, env)
    shift = history.shift
    if not np.array_equal(np.asarray(shift.eta), np.asarray(env.eta)):
        raise ValueError("the frame shift is not on the environment's grid")
    return LensMode(k=float(k), phi_a=np.asarray(history.phi_a), phi_h=np.asarray(history.phi_h),
                    v=np.asarray(shift.v, dtype=float),
                    conformal_h=np.asarray(shift.conformal_H, dtype=float))


def cdm_equation(lens: LensMode, env) -> float:
    r"""Pre-check 1: $v_c'+\mathcal Hv_c+k\Phi_A$ with $v_c'$ by second-order central differences
    of the solve's $v_c$ on the ray's interior, $\eta>2\eta_*$ and the grid's last point left out
    (one-sided differences there are first-order and measure the stencil, not the solve), as a
    share of the largest $|k\Phi_A|$ there."""
    eta = np.asarray(env.eta, dtype=float)
    late = eta > 2.0 * float(env.eta_star)
    late[-1] = False
    residual = (np.gradient(lens.v, eta, edge_order=2) + lens.conformal_h * lens.v
                + lens.k * lens.phi_a)
    return float(np.max(np.abs(residual[late])) / np.max(np.abs(lens.k * lens.phi_a[late])))


def _legendre(mu: np.ndarray, top: int):
    x = np.asarray(mu, dtype=float)
    values = np.polynomial.legendre.legvander(x, top)
    first = np.zeros_like(values)
    second = np.zeros_like(values)
    for j in range(1, top + 1):
        unit = np.eye(top + 1)[j]
        first[:, j] = np.polynomial.legendre.legval(x, np.polynomial.legendre.legder(unit))
        if j >= 2:
            second[:, j] = np.polynomial.legendre.legval(x, np.polynomial.legendre.legder(unit, 2))
    return values, first, second


def shear_rows(t: np.ndarray, mu: np.ndarray) -> dict[str, np.ndarray]:
    r"""Eq. (61)'s aberration rows on the amplitudes `t` (the field $F=\sum t_n\beta_nP_n(\mu_T)$),
    contracted with $\mathbf e^{A_\ell}$, for $\sigma=\hat{\mathbf k}_L\hat{\mathbf k}_L-\tfrac13$.

    From source rank $n$, with $P(\mathbf r)=t_nk_T^{\langle A_n\rangle}r_{A_n}$, $X=(\sigma\mathbf r)\cdot\nabla P$,
    $Y=\sigma_{bc}\partial^b\partial^cP$ and $Z=\sigma_{rr}P$:

    - row one, $(\ell+3)c_2\,\sigma_{bc}\tau^{bcA_\ell}$ at $\ell=n-2$, is $(\ell+3)c_2\,Y/[n(n-1)]$;
    - row two, $\frac{3\ell}{2\ell+3}\sigma_b{}^{\langle a_\ell}\tau^{A_{\ell-1}\rangle b}$ at $\ell=n$, is
      $\frac{3}{2n+3}[X-Y/(2n-1)]$, $X$'s rank-$n$ part;
    - row three, $-(\ell-2)\sigma^{\langle a_\ell a_{\ell-1}}\tau^{A_{\ell-2}\rangle}$ at $\ell=n+2$, is
      $-n[Z-2X/(2n+3)+Y/((2n+3)(2n+1))]$, $Z$'s rank-$(n+2)$ part;

    with $c_2=(\ell+1)(\ell+2)/[(2\ell+3)(2\ell+5)]$; the harmonic parts by $\nabla^2Z=4X$,
    $\nabla^2X=2Y$, $\nabla^2Y=0$. On the sphere $X$, $Y$ and $Z$ are combinations of
    $\sigma_{ee}$, $\sigma(\mathbf e,\mathbf k_\perp)$ and $\sigma(\mathbf k_\perp,\mathbf k_\perp)$, with
    $\mathbf k_\perp=\hat{\mathbf k}_T-\mu_T\mathbf e$; each row is returned on those three, `"ee"`, `"ek"`
    and `"kk"`, each of shape `(mu, eta)`, and the three rows summed. Summed, they are
    $(\sigma\mathbf e)_\perp\cdot\partial_{\mathbf e}F$: `"ee"` and `"kk"` vanish and `"ek"` is
    $\partial_\mu F$, which `tests/test_frame_control.py` and D51 check.
    """
    top = t.shape[0] - 1
    n = np.arange(top + 1, dtype=float)
    beta = _beta(np.arange(top + 1))
    values, first, second = _legendre(mu, top)
    mu_col = np.asarray(mu, dtype=float)[:, None]
    x = {"ee": n * values, "ek": first, "kk": np.zeros_like(values)}
    y = {"ee": n * (n - 2.0) * values + mu_col * first, "ek": 2.0 * (n - 1.0) * first,
         "kk": second}
    z = {"ee": values, "ek": np.zeros_like(values), "kk": np.zeros_like(values)}
    one = np.where(n >= 2.0, (n + 1.0) / ((2.0 * n - 1.0) * (2.0 * n + 1.0)), 0.0)
    two = 3.0 / (2.0 * n + 3.0)
    three = -n
    out = {}
    for part in ("ee", "ek", "kk"):
        row_one = one * y[part]
        row_two = two * (x[part] - y[part] / (2.0 * n - 1.0))
        row_three = three * (z[part] - 2.0 * x[part] / (2.0 * n + 3.0)
                             + y[part] / ((2.0 * n + 3.0) * (2.0 * n + 1.0)))
        out[part] = sum((row * beta[None, :]) @ t for row in (row_one, row_two, row_three))
    return out


def _projections(mu_t: float, mu_l: np.ndarray, cos_beta: float):
    perp = cos_beta - mu_t * mu_l
    return {"ee": mu_l * mu_l - 1.0 / 3.0, "ek": mu_l * perp,
            "kk": perp * perp - (1.0 - mu_t * mu_t) / 3.0}, perp


def cdm_second_order_sky(pair: Pair, grid: Sky, env, *, lens: LensMode, rows, shear, field,
                         tilt: bool = True, sections: str = "cdm",
                         parts: tuple[str, ...] = ("sections", "shear", "tilt")) -> np.ndarray:
    r"""$\tau^{(2)}_C(\mathbf n)$: the CDM threading's drift from its three parts, integrated along each
    ray with $W$. `rows` are Eq. (42)'s (`drift_control.drift_rows`), `shear` Eq. (61)'s
    (`shear_rows`), `field` the first-order $F$, all at the grid's $\mu_T=-\cos\theta$.

    `parts` keeps any of the three: `"sections"`, the sections' conformal factor; `"shear"`, the
    shear's aberration; `"tilt"`, the sections' tilt. Each alone is the threading's attribution of
    that part of the deflection (v1.7.0's record of each threading's attribution); only their sum, relabelled, is the one sky.
    `tilt=False` drops the tilt, as `parts` without it does."""
    unknown = set(parts) - {"sections", "shear", "tilt"}
    if unknown:
        raise ValueError(f"no part {sorted(unknown)} in the CDM threading's drift")
    eta = np.asarray(env.eta, dtype=float)
    weight = np.asarray(env.opacity, dtype=float)
    chi = float(env.background.eta_0) - eta
    a_rows, b_rows = rows
    conformal = 1j * pair.k_l * (-lens.phi_c(sections)) * weight      # Eq. (42), A -> -grad Phi_C
    strain = -pair.k_l * lens.v * weight                              # sigma's amplitude
    chart = pair.k_t * lens.v * weight                                # -v_perp . grad tau
    out = np.zeros((grid.cos_theta.size, grid.phi.size), complex)
    for i, ct in enumerate(grid.cos_theta):
        mu_t, mu_l, cos_beta, kt_n, kl_n = _geometry(pair, float(ct), grid.phi)
        geometry, perp = _projections(mu_t, mu_l, cos_beta)
        phase = np.exp(1j * np.outer(kt_n + kl_n, chi))
        drift = np.zeros((grid.phi.size, eta.size), complex)
        if "sections" in parts:
            drift = drift + ((mu_l[:, None] * a_rows[i][None, :] + perp[:, None] * b_rows[i][None, :])
                             * conformal[None, :])
        if "shear" in parts:
            drift = drift + sum(geometry[p][:, None] * shear[p][i][None, :]
                                for p in ("ee", "ek", "kk")) * strain[None, :]
        if tilt and "tilt" in parts:
            drift = drift + perp[:, None] * field[i][None, :] * chart[None, :]
        out[i] = np.trapezoid(phase * drift, eta, axis=1)
    return out


def relabelling(pair: Pair, grid: Sky, env, *, lens: LensMode, rows) -> np.ndarray:
    r"""$R_{\rm obs}$: Eq. (64)'s rows (Eq. (42) with $A\to v$) on the observed field, at the
    observer, $\eta_0$; `rows` at the grid's $\mu_T$ and every $\eta$, the last read."""
    a_rows, b_rows = rows
    out = np.zeros((grid.cos_theta.size, grid.phi.size), complex)
    v_0 = 1j * lens.v[-1]
    for i, ct in enumerate(grid.cos_theta):
        mu_t, mu_l, cos_beta, _, _ = _geometry(pair, float(ct), grid.phi)
        out[i] = (mu_l * a_rows[i][-1] + (cos_beta - mu_t * mu_l) * b_rows[i][-1]) * v_0
    return out


def emission(pair: Pair, grid: Sky, env, *, lens: LensMode, bracket) -> np.ndarray:
    r"""$E_{\rm emit}$: the relabelling by $\mathbf v$ at the emission event of the source's own
    direction dependence, the Doppler slot and A-5's quadrupole."""
    _, a1, a2 = bracket
    eta = np.asarray(env.eta, dtype=float)
    chi = float(env.background.eta_0) - eta
    ik = 1j * pair.k_t
    velocity = 1j * lens.v
    out = np.zeros((grid.cos_theta.size, grid.phi.size), complex)
    for i, ct in enumerate(grid.cos_theta):
        mu_t, mu_l, cos_beta, kt_n, kl_n = _geometry(pair, float(ct), grid.phi)
        intrinsic = (a1 * ik + 2.0 * a2 * ik * ik * mu_t) * velocity
        out[i] = (cos_beta - mu_t * mu_l) * np.trapezoid(
            np.exp(1j * np.outer(kt_n + kl_n, chi)) * intrinsic[None, :], eta, axis=1)
    return out
