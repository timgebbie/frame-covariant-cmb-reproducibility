r"""The tight-coupling transition, A-5: the photons carried through the end of tight coupling.

v1.5.0's third step, the supplement's `sec:a5-construction`, registered on
26 November 2026 before it was built. The released line of sight of v1.4.0
read the photons through three approximations that together are A-5: the
acoustic pair (152)--(153) ran to $6\eta_*$ and was held; the pair carried no
slip and no quadrupole, so it could not diffuse; and the diffusion it lacked
was applied afterwards as a factor. Here the photons are carried through the
transition by the hierarchy with Thomson scattering in it.

**The variables are (F.1)'s, as the supplement prints them.** The photons are
the covariant multipoles $\tau_\ell$ of (F.1) in the mode form of
`sec:a3-construction`, whose monopole is $\tau_0=-\delta T$; $\tau_1$ is the
photons' velocity and $v_b$ the baryons', in the frame the solve is written
in. The rows below are eq:a5-hierarchy term for term, with no change of phase.
(`radiation_era` carries the same rows multiplied by $(-1)^{\ell+1}$, a stated
map; this module does not.)

* **Collision.** Paper 1's collision term, Eq. (38), with $\bar f_1=1$ and the
  in-scattered quadrupole's $\bar f_2$, which eq:a5-bridge derives as
  $\tfrac1{10}$ for unpolarised Thomson scattering. It enters through one
  input, $f_2=1-\bar f_2$ (T-206): the quadrupole is scattered out at
  $f_2\kappa'$, and the coefficient of the damping, $\tfrac45f_2^{-1}$, is
  *Annals II*'s (169). `decoupling.F2_ANISOTROPIC` ($\bar f_2=\tfrac1{10}$) is
  the released value, `F2_POLARISED` ($\tfrac14$) the polarised sensitivity and
  `F2_TIGHT_COUPLING` ($\bar f_2=0$) the predecessor's.
* **The hierarchy**, eq:a5-hierarchy:

      tau_0' = -(k/3) tau_1 + Phi_H'
      tau_1' = k [tau_0 - (4/15) tau_2] - k Phi_A + kappa' (v_b - tau_1)
      tau_2' = k [tau_1 - (9/35) tau_3] - f_2 kappa' tau_2
      tau_l' = k [tau_{l-1} - w_l tau_{l+1}] - kappa' tau_l          (l >= 3)
      v_b'   = -H v_b - k Phi_A + (kappa'/R) (tau_1 - v_b)
      delta_b' = k v_b - 3 Phi_H'

  with $w_\ell=(\ell+1)^2/[(2\ell+1)(2\ell+3)]$, closed at $\ell_{\max}$ by
  the free-streaming truncation `radiation_era` uses, with
  $-\kappa'\tau_{\ell_{\max}}$ beside it. The rank-zero row carries no
  collision term (photon number), and the drag conserves momentum with
  $R=3\rho_b/4\rho_\gamma$, so the photons and baryons enter the momentum
  constraint with their own velocities and the energy constraint, which is
  never integrated, stays the check on the whole solve (gate *(m)*).
* **Tight coupling, to first order in $1/\kappa'$**, eq:a5-tight: the slip
  $\Delta=v_b-\tau_1=-R(k\tau_0+\mathcal H\tau_1)/[(1+R)\kappa']$ and the
  quadrupole $\tau_2=k\tau_1/(f_2\kappa')$. The pair's momentum row is the
  photon and baryon rows summed,
  $(1+R)\tau_1'=-R'\tau_1+k\tau_0-(1+R)k\Phi_A-\tfrac4{15}k\tau_2-R(\Delta'+\mathcal H\Delta)$,
  with $\Delta'$ the derivative of the first-order slip along the first-order
  solution itself (`slip_derivative="trajectory"`, the default). The
  registration takes $\Delta'$ along the zeroth-order pair (`"pair"`); the two
  differ at second order in $1/\kappa'$, and only the first keeps the pair's
  total momentum equal to the summed rows, so only it closes the energy
  constraint to gate *(m)*'s $10^{-9}$. The quadrupole enters the
  stress constraint, $k^2(\Phi_A+\Phi_H)=\tfrac85\mathcal H^2\Omega_\gamma\tau_2$,
  which before decoupling is eq:a5-stress (gate *(j)*).
* **The switch** to the hierarchy falls at the first of $k/\kappa'$ and
  $\mathcal H/\kappa'$ reaching `SWITCH`, from the first-order state: slip and
  quadrupole from eq:a5-tight, higher ranks zero. Where it falls above the
  recombination history's first point, $\kappa'$ is continued upward in Saha
  equilibrium (`RecombinationHistory.kappa_prime_at`).
* **The hierarchy is stiff where it starts**, with the slip relaxing at
  $\kappa'(1+R)/R$ against an acoustic rate of order $k$, so it is integrated
  by an implicit method with its Jacobian, which for this linear system is the
  system's own matrix.
* **The reading.** The photons are carried in the constraints until the
  visibility still to come, $1-W$, falls below `READ_END` (the caller's
  `a_read_end`), and only after that may they leave by step 2's criterion:
  their share of the momentum constraint, as a mean over a period, below
  `PHOTON_EXIT_FRACTION` (`photon_exit`). The baryons are released
  by the drag as the scattering rate falls, not at $\eta_*$.

The damping this hierarchy produces is the first-order rate eq:a5-damping,
$\Gamma=k^2[R^2/(1+R)+\tfrac45f_2^{-1}]/[6(1+R)\kappa']$, whose integral is
T-21's $k_D^{-2}$ at the loading $R(\eta)$; gate *(i)* scores the hierarchy
against it where tight coupling holds.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from functions.background.flrw import Background
from functions.spectra.acoustic import baryon_photon_ratio
from functions.spectra.decoupling import F2_ANISOTROPIC
from functions.spectra.photon_exit import integrate_to_exit
from functions.spectra.scalar_spline import ScalarSpline
from functions.spectra.radiation_era import (
    PHOTON_EXIT_FRACTION,
    STEP_TWO_ELL_MAX,
    SolvedMode,
    _free_streaming_weights,
    growing_mode,
)

__all__ = [
    "READ_END",
    "SLIP_DERIVATIVES",
    "SWITCH",
    "StartReadings",
    "comoving_curvature",
    "read_end_scale_factor",
    "solve_transition",
    "start_readings",
    "switch_scale_factor",
]

#: Tight coupling is left at the first of $k/\kappa'$ and $\mathcal H/\kappa'$
#: reaching this (`sec:a5-construction`).
SWITCH = 1e-2
#: The photons are read, and kept in the constraints, until the visibility
#: still to come, $1-W$, falls below this.
READ_END = 1e-4
#: Where the hierarchy's integrator changes from implicit to explicit: the
#: slip's relaxation rate $\kappa'(1+R)/R$ over $\max(k,\mathcal H)$. A choice
#: of method, not of physics; the rows are the same on both sides. Measured on
#: Planck: 100 is the fastest of 10, 30 and 100 (2.3 s at $k=1500$ against
#: 2.9 and 2.5), with $E_*$ the same to two figures.
STIFF_RATIO = 100.0
#: How the slip's derivative enters the pair's momentum row. `"pair"` is the
#: registration's, along the zeroth-order pair; `"trajectory"` differentiates
#: the first-order slip along the first-order solution itself, which is the one
#: choice that makes the pair's total momentum obey the summed rows exactly.
#: The two differ at second order in $1/\kappa'$.
SLIP_DERIVATIVES = ("pair", "trajectory")

#: $\kappa'(a)$ and $\mathrm d\kappa'/\mathrm d\ln a$, vectorised in $a$.
KappaPrime = Callable[[np.ndarray | float], tuple[np.ndarray, np.ndarray]]

# The hierarchy's state: the potential, the CDM, the baryons, then tau_0...
_PH, _DC, _VC, _DB, _VB, _T0 = 0, 1, 2, 3, 4, 5


def switch_scale_factor(k_com: float, background: Background,
                        kappa_prime_at: KappaPrime, a_start: float, a_stop: float,
                        threshold: float = SWITCH) -> float:
    r"""The first $a$ in $[a_{\rm start},a_{\rm stop}]$ with $\max(k,\mathcal H)/\kappa'$ at `threshold`.

    $\kappa'$ falls and $\mathcal H/\kappa'$ rises monotonically through the
    window, so the root is unique. `a_start` is returned when tight coupling
    has already ended there, and `a_stop` when it never ends before it.
    """
    k = float(k_com)

    def excess(ln_a: float) -> float:
        a = math.exp(ln_a)
        kp = float(np.asarray(kappa_prime_at(a)[0]))
        return max(k, float(background.conformal_hubble(a))) / kp - threshold

    lo, hi = math.log(a_start), math.log(a_stop)
    if excess(lo) >= 0.0:
        return float(a_start)
    if excess(hi) < 0.0:
        return float(a_stop)
    return math.exp(brentq(excess, lo, hi, xtol=1e-14, rtol=1e-14))


def read_end_scale_factor(opacity: np.ndarray, a_grid: np.ndarray,
                          threshold: float = READ_END) -> float:
    r"""Where $1-W$ falls to `threshold`, $W=e^{-\kappa}$; 1 if it never does.

    Between the two grid points that bracket the crossing, $\ln(1-W)$ is
    interpolated linearly in $\ln a$, so the read end does not move with the
    grid's spacing.
    """
    still_to_come = 1.0 - np.asarray(opacity, dtype=float)
    a_grid = np.asarray(a_grid, dtype=float)
    below = np.nonzero(still_to_come <= threshold)[0]
    if not below.size:
        return 1.0
    i = int(below[0])
    if i == 0 or still_to_come[i - 1] <= 0.0 or still_to_come[i] <= 0.0:
        return float(a_grid[i])
    y0, y1 = math.log(still_to_come[i - 1]), math.log(still_to_come[i])
    x0, x1 = math.log(a_grid[i - 1]), math.log(a_grid[i])
    t = (math.log(threshold) - y0) / (y1 - y0) if y1 != y0 else 1.0
    return math.exp(x0 + min(max(t, 0.0), 1.0) * (x1 - x0))


class _Mode:
    r"""One mode's rates: the background's closed forms, the species' weights and the rows.

    The weights are `radiation_era.solve_mode`'s (step 3 of A-3): $W_m$,
    $W_\gamma$, and $W_b=\tfrac43RW_\gamma$, which makes the drag's loading $R$
    and the constraints one momentum budget.
    """

    def __init__(self, k, background, omega_b_h2, f_2, gravity, ell_max, eta_of_a,
                 external=None, nu_ell_max=None, neutrinos="free"):
        self.k = k = float(k)
        self.h0 = float(background.h0)
        self.o_r, self.o_m = float(background.omega_r), float(background.omega_m)
        self.o_k, self.o_l = float(background.omega_k), float(background.omega_lambda)
        self.c_g = 1.5 * self.h0**2 * float(background.omega_gamma)
        self.r_per_a = float(baryon_photon_ratio(1.0, omega_b_h2=omega_b_h2))
        self.c_b = (4.0 / 3.0) * self.r_per_a * self.c_g
        self.c_c = 1.5 * self.h0**2 * self.o_m - self.c_b
        # k^2 (Phi_A + Phi_H) = (8/5) H^2 Omega_gamma tau_2, and (8/5) H^2
        # Omega_gamma = (16/15) W_gamma: so Phi_A + Phi_H = stress / a^2 * tau_2.
        self.stress = (16.0 / 15.0) * self.c_g / k**2
        if not 0.0 < float(f_2) <= 1.0:
            raise ValueError(f"f_2 = 1 - fbar_2 lies in (0, 1]; got {f_2!r}")
        self.f_2 = float(f_2)
        # Gravity: the constraints (g = 1), none (g = 0, gate (i)), or a
        # potential handed in, which the photons and baryons feel and do not
        # source (the released potential where Omega_r = 0, restated (g2)).
        self.external = external
        self.g = 1.0 if gravity and external is None else 0.0
        self.lm = lm = int(ell_max)
        if lm < 3:
            raise ValueError("ell_max must be at least 3")
        self.eta_of_a = eta_of_a
        self._eta = ScalarSpline(eta_of_a)
        self.n = n = _T0 + lm + 1
        w = _free_streaming_weights(lm)
        static = np.zeros((n, n))
        static[_DC, _VC] = k
        static[_DB, _VB] = k
        for ell in range(lm):
            static[_T0 + ell, _T0 + ell + 1] = -k * w[ell]
            if ell:
                static[_T0 + ell, _T0 + ell - 1] = k
        static[_T0 + lm, _T0 + lm - 1] = k * (2.0 * lm + 1.0) / lm
        self.static = static
        self.w = w
        self.w2 = float(w[2])
        # The neutrinos (v1.8.0): eq:transport-exact with kappa' = 0, in the photons'
        # variables, appended after each phase's rows. They act only through the
        # constraints, so without gravity, or without neutrinos, their rows are absent
        # and every array is v1.7.0's (G-38). "fluid" keeps their monopole and dipole
        # alone: the perfect fluid of the recorded first step, with no stress.
        self.c_n = 1.5 * self.h0**2 * float(background.omega_nu)
        if neutrinos not in ("free", "fluid"):
            raise ValueError("neutrinos is 'free' or 'fluid'")
        self.fluid = neutrinos == "fluid"
        self.ln = int(lm if nu_ell_max is None else nu_ell_max)
        if self.c_n > 0.0 and self.g:
            if not self.fluid and self.ln < 3:
                raise ValueError("the neutrinos' ell_max must be at least 3")
            self.nn = 2 if self.fluid else self.ln + 1
        else:
            self.nn = 0
        self.stress_n = 0.0 if self.fluid else (16.0 / 15.0) * self.c_n / k**2
        self.wn = _free_streaming_weights(self.ln)
        self.wn2 = float(self.wn[2])

    # ---- the neutrinos' rows, wherever they are appended --------------------

    def nu_rows(self, a, nu, d_phi_h, phi_a):
        r"""$\nu_\ell'$: the photons' rows without collisions, closed by the free-streaming truncation."""
        k = self.k
        dn = np.empty_like(nu)
        if self.fluid:
            dn[0] = -k / 3.0 * nu[1] + d_phi_h
            dn[1] = k * nu[0] - k * phi_a
            return dn
        ln = self.ln
        dn[:-1] = -k * self.wn[:-1, None] * nu[1:] if nu.ndim > 1 else -k * self.wn[:-1] * nu[1:]
        dn[1:-1] += k * nu[:-2]
        dn[0] = dn[0] + d_phi_h
        dn[1] = dn[1] - k * phi_a
        dn[-1] = k * (2.0 * ln + 1.0) / ln * nu[-2] - (ln + 1.0) / self.eta(a) * nu[-1]
        return dn

    def nu_stress_prime(self, a, nu, h):
        r"""$\tfrac{\rm d}{{\rm d}\eta}(\text{stress}_\nu\,\nu_2/a^2)$, the neutrinos' part of $\Phi_A'$."""
        if self.fluid:
            return 0.0
        k = self.k
        d_nu2 = k * (nu[1] - self.wn2 * nu[3])
        return self.stress_n / a**2 * (d_nu2 - 2.0 * h * nu[2])

    def hubble(self, a):
        if isinstance(a, float):
            return self.h0 * math.sqrt(self.o_r / (a * a) + self.o_m / a + self.o_k
                                       + self.o_l * a * a)
        a = np.asarray(a, dtype=float)
        return self.h0 * np.sqrt(self.o_r / a**2 + self.o_m / a + self.o_k + self.o_l * a**2)

    def hubble_prime(self, a):
        r"""$\mathcal H'=\mathcal H\,\mathrm d\mathcal H/\mathrm d\ln a$, in conformal time."""
        if not isinstance(a, float):
            a = np.asarray(a, dtype=float)
        return 0.5 * self.h0**2 * (-2.0 * self.o_r / (a * a) - self.o_m / a
                                   + 2.0 * self.o_l * a * a)

    def eta(self, a):
        r"""$\eta(a)$, the background's own spline, read at one point quickly."""
        return self._eta(a) if isinstance(a, float) else self.eta_of_a(a)

    # ---- the gravitational couplings, one definition ----------------------

    def potentials(self, a, phi_h, v_c, v_b, tau_1, tau_2, nu=None):
        r"""$\Phi_A$ from the stress constraint and $\Phi_H'$ from the momentum constraint.

        Or, with a potential handed in, that potential: $(\Phi_A,\Phi_H')$ at $a$.
        `nu` is the neutrinos' block where they are carried, eq:v180-stress.
        """
        if self.external is not None:
            return self.external(a)
        h = self.hubble(a)
        if nu is None:
            phi_a = self.g * (-phi_h + self.stress / a**2 * tau_2)
            d_phi_h = self.g * (h * phi_a + (self.c_c / a * v_c + self.c_b / a * v_b
                                             + 4.0 / 3.0 * self.c_g / a**2 * tau_1) / self.k)
            return phi_a, d_phi_h
        nu_2 = 0.0 if self.fluid else nu[2]
        phi_a = self.g * (-phi_h + self.stress / a**2 * tau_2 + self.stress_n / a**2 * nu_2)
        d_phi_h = self.g * (h * phi_a + (self.c_c / a * v_c + self.c_b / a * v_b
                                         + 4.0 / 3.0 * self.c_g / a**2 * tau_1
                                         + 4.0 / 3.0 * self.c_n / a**2 * nu[1]) / self.k)
        return phi_a, d_phi_h

    # ---- tight coupling, eq:a5-tight ---------------------------------------

    def tight(self, a, y, kp, dkp_dlna, slip_derivative):
        r"""The first-order pair: derivatives in conformal time, and the fields.

        `y` is $(\Phi_H,\delta_c,v_c,\tau_0,\tau_1,\delta_b)$, vectorised in `a`.
        """
        k = self.k
        if self.nn:
            phi_h, d_c, v_c, t0, t1, d_b = y[:6]
            nu = y[6:]
        else:
            phi_h, d_c, v_c, t0, t1, d_b = y
            nu = None
        h, dh = self.hubble(a), self.hubble_prime(a)
        r = self.r_per_a * a
        kpp = h * dkp_dlna
        t2 = k * t1 / (self.f_2 * kp)
        coef = r / ((1.0 + r) * kp)
        dcoef = h * r / ((1.0 + r) ** 2 * kp) - r * kpp / ((1.0 + r) * kp**2)
        slip = -coef * (k * t0 + h * t1)
        v_b = t1 + slip
        phi_a, d_phi_h = self.potentials(a, phi_h, v_c, v_b, t1, t2, nu)
        d_t0 = -k / 3.0 * t1 + d_phi_h
        # The summed rows, with Delta' still to be supplied.
        force = -h * r * t1 + k * t0 - (1.0 + r) * k * phi_a - 4.0 / 15.0 * k * t2
        explicit = -dcoef * (k * t0 + h * t1) - coef * (k * d_t0 + dh * t1)
        if slip_derivative == "pair":
            d_t1_pair = (-h * r * t1 + k * t0) / (1.0 + r) - k * phi_a
            d_slip = explicit - coef * h * d_t1_pair
            d_t1 = (force - r * (d_slip + h * slip)) / (1.0 + r)
        else:
            # Delta' = explicit - coef H tau_1', solved with the row for tau_1'.
            d_t1 = (force - r * (explicit + h * slip)) / (1.0 + r - r * coef * h)
            d_slip = explicit - coef * h * d_t1
        d_t2 = k / self.f_2 * (d_t1 / kp - t1 * kpp / kp**2)
        phi_a_prime = self.g * (-d_phi_h + self.stress / a**2 * (d_t2 - 2.0 * h * t2))
        deriv = (d_phi_h, k * v_c - 3.0 * d_phi_h, -h * v_c - k * phi_a, d_t0, d_t1,
                 k * v_b - 3.0 * d_phi_h)
        fields = dict(phi_a=phi_a, phi_h=phi_h, phi_a_prime=phi_a_prime,
                      phi_h_prime=d_phi_h, delta_c=d_c, v_c=v_c, delta_b=d_b, v_b=v_b,
                      v_b_prime=d_t1 + d_slip, tau_0=t0, tau_1=t1, tau_2=t2)
        if nu is not None:
            deriv = deriv + tuple(self.nu_rows(a, nu, d_phi_h, phi_a))
            fields["phi_a_prime"] = phi_a_prime + self.g * self.nu_stress_prime(a, nu, h)
            fields.update(self._nu_fields(nu))
        return deriv, fields

    def _nu_fields(self, nu):
        return dict(nu_0=nu[0], nu_1=nu[1], nu_2=(0.0 * nu[0] if self.fluid else nu[2]))

    # ---- the hierarchy, eq:a5-hierarchy -------------------------------------

    def matrix(self, a, kp):
        r"""The hierarchy's matrix $M(a)$, $y'=My$ in conformal time; linear, so also its Jacobian."""
        k, n = self.k, self.n
        h = float(self.hubble(a))
        r = self.r_per_a * a
        if self.nn:
            return self._matrix_nu(a, kp, h, r)
        m = self.static.copy()
        # Thomson: the drag both ways, the quadrupole at f_2, the rest in full.
        m[_T0 + 1, _VB] += kp
        m[_T0 + 1, _T0 + 1] -= kp
        m[_VB, _T0 + 1] += kp / r
        m[_VB, _VB] -= kp / r
        m[_T0 + 2, _T0 + 2] -= self.f_2 * kp
        diag = np.arange(_T0 + 3, n)
        m[diag, diag] -= kp
        m[n - 1, n - 1] -= (self.lm + 1.0) / self.eta(a)
        m[_VC, _VC] -= h
        m[_VB, _VB] -= h
        if self.g:
            # Phi_A = -Phi_H + stress tau_2 / a^2, Phi_H' = H Phi_A + momentum / k.
            phi_a = np.zeros(n)
            phi_a[_PH], phi_a[_T0 + 2] = -1.0, self.stress / a**2
            d_phi_h = h * phi_a
            d_phi_h[_VC] += self.c_c / a / k
            d_phi_h[_VB] += self.c_b / a / k
            d_phi_h[_T0 + 1] += 4.0 / 3.0 * self.c_g / a**2 / k
            m[_PH] += d_phi_h
            m[_DC] -= 3.0 * d_phi_h
            m[_DB] -= 3.0 * d_phi_h
            m[_T0] += d_phi_h
            m[_VC] -= k * phi_a
            m[_VB] -= k * phi_a
            m[_T0 + 1] -= k * phi_a
        return m

    def _matrix_nu(self, a, kp, h, r):
        r"""`matrix` with the neutrinos' block appended and in the constraints."""
        k, n, nn = self.k, self.n, self.nn
        size = n + nn
        m = np.zeros((size, size))
        m[:n, :n] = self.static
        m[_T0 + 1, _VB] += kp
        m[_T0 + 1, _T0 + 1] -= kp
        m[_VB, _T0 + 1] += kp / r
        m[_VB, _VB] -= kp / r
        m[_T0 + 2, _T0 + 2] -= self.f_2 * kp
        diag = np.arange(_T0 + 3, n)
        m[diag, diag] -= kp
        m[n - 1, n - 1] -= (self.lm + 1.0) / self.eta(a)
        m[_VC, _VC] -= h
        m[_VB, _VB] -= h
        if self.fluid:
            m[n, n + 1] = -k / 3.0
            m[n + 1, n] = k
        else:
            ln = self.ln
            for ell in range(ln):
                m[n + ell, n + ell + 1] = -k * self.wn[ell]
                if ell:
                    m[n + ell, n + ell - 1] = k
            m[n + ln, n + ln - 1] = k * (2.0 * ln + 1.0) / ln
            m[n + ln, n + ln] = -(ln + 1.0) / self.eta(a)
        if self.g:
            phi_a = np.zeros(size)
            phi_a[_PH], phi_a[_T0 + 2] = -1.0, self.stress / a**2
            if not self.fluid:
                phi_a[n + 2] = self.stress_n / a**2
            d_phi_h = h * phi_a
            d_phi_h[_VC] += self.c_c / a / k
            d_phi_h[_VB] += self.c_b / a / k
            d_phi_h[_T0 + 1] += 4.0 / 3.0 * self.c_g / a**2 / k
            d_phi_h[n + 1] += 4.0 / 3.0 * self.c_n / a**2 / k
            m[_PH] += d_phi_h
            m[_DC] -= 3.0 * d_phi_h
            m[_DB] -= 3.0 * d_phi_h
            m[_T0] += d_phi_h
            m[_VC] -= k * phi_a
            m[_VB] -= k * phi_a
            m[_T0 + 1] -= k * phi_a
            m[n] += d_phi_h
            m[n + 1] -= k * phi_a
        return m

    def hierarchy_rhs(self, a, y, kp):
        r"""$My$ without forming $M$: the same rows, for the explicit stretch and the stiff one."""
        k, lm = self.k, self.lm
        h = float(self.hubble(a))
        r = self.r_per_a * a
        nu = y[self.n:] if self.nn else None
        t = y[_T0:self.n] if self.nn else y[_T0:]
        phi_a, d_phi_h = self.potentials(a, y[_PH], y[_VC], y[_VB], t[1], t[2], nu)
        dt = np.empty_like(t)
        dt[:-1] = -k * self.w[:-1] * t[1:]
        dt[1:-1] += k * t[:-2]
        dt[0] += d_phi_h
        dt[1] += -k * phi_a + kp * (y[_VB] - t[1])
        dt[2] -= self.f_2 * kp * t[2]
        dt[3:] -= kp * t[3:]
        dt[-1] = (k * (2.0 * lm + 1.0) / lm * t[-2]
                  - ((lm + 1.0) / self.eta(a) + kp) * t[-1])
        out = np.empty_like(y)
        out[_PH] = d_phi_h
        out[_DC] = k * y[_VC] - 3.0 * d_phi_h
        out[_VC] = -h * y[_VC] - k * phi_a
        out[_DB] = k * y[_VB] - 3.0 * d_phi_h
        out[_VB] = -h * y[_VB] - k * phi_a + kp / r * (t[1] - y[_VB])
        if nu is None:
            out[_T0:] = dt
        else:
            out[_T0:self.n] = dt
            out[self.n:] = self.nu_rows(a, nu, d_phi_h, phi_a)
        return out

    def stiffness(self, a, kp):
        r"""The slip's relaxation rate, $\kappa'(1+R)/R$, over the dynamics' fastest, $\max(k,\mathcal H)$."""
        r = self.r_per_a * a
        return kp * (1.0 + r) / r / max(self.k, float(self.hubble(a)))

    def hierarchy_fields(self, a, y, kp):
        r"""The fields from a hierarchy state, vectorised in `a`."""
        k = self.k
        phi_h, d_c, v_c, d_b, v_b = y[_PH], y[_DC], y[_VC], y[_DB], y[_VB]
        t0, t1, t2, t3 = y[_T0], y[_T0 + 1], y[_T0 + 2], y[_T0 + 3]
        nu = y[self.n:] if self.nn else None
        h = self.hubble(a)
        phi_a, d_phi_h = self.potentials(a, phi_h, v_c, v_b, t1, t2, nu)
        d_t2 = k * (t1 - self.w2 * t3) - self.f_2 * kp * t2
        phi_a_prime = self.g * (-d_phi_h + self.stress / a**2 * (d_t2 - 2.0 * h * t2))
        r = self.r_per_a * a
        fields = dict(phi_a=phi_a, phi_h=phi_h, phi_a_prime=phi_a_prime,
                      phi_h_prime=d_phi_h, delta_c=d_c, v_c=v_c, delta_b=d_b, v_b=v_b,
                      v_b_prime=-h * v_b - k * phi_a + kp / r * (t1 - v_b),
                      tau_0=t0, tau_1=t1, tau_2=t2)
        if nu is not None:
            fields["phi_a_prime"] = phi_a_prime + self.g * self.nu_stress_prime(a, nu, h)
            fields.update(self._nu_fields(nu))
        return fields

    # ---- after the photons leave the constraints ---------------------------

    def matter(self, a, y, with_nu=False):
        r"""The CDM and the baryons as dust, $\Phi_A=-\Phi_H$; vectorised in `a`.

        `with_nu`: the neutrinos still in the constraints after the photons left,
        their block after the five rows, and their stress in $\Phi_A$.
        """
        k = self.k
        if with_nu:
            phi_h, d_c, v_c, d_b, v_b = y[:5]
            nu = y[5:]
        else:
            phi_h, d_c, v_c, d_b, v_b = y
            nu = None
        h = self.hubble(a)
        zero = 0.0 * phi_h
        phi_a, d_phi_h = self.potentials(a, phi_h, v_c, v_b, zero, zero, nu)
        deriv = (d_phi_h, k * v_c - 3.0 * d_phi_h, -h * v_c - k * phi_a,
                 k * v_b - 3.0 * d_phi_h, -h * v_b - k * phi_a)
        nan = np.full_like(np.asarray(phi_h, dtype=float), np.nan)
        fields = dict(phi_a=phi_a, phi_h=phi_h, phi_a_prime=-d_phi_h,
                      phi_h_prime=d_phi_h, delta_c=d_c, v_c=v_c, delta_b=d_b, v_b=v_b,
                      v_b_prime=deriv[4], tau_0=nan, tau_1=nan, tau_2=nan)
        if nu is not None:
            deriv = deriv + tuple(self.nu_rows(a, nu, d_phi_h, phi_a))
            fields["phi_a_prime"] = -d_phi_h + self.g * self.nu_stress_prime(a, nu, h)
            fields.update(self._nu_fields(nu))
        return deriv, fields

    def energy_residual(self, a, f):
        r"""$E=k^2\Phi_H-\sum_iW_i\Delta_i$ over the sum of its terms' magnitudes.

        The photons' density contrast is $4\delta T=-4\tau_0$ and their velocity
        $\tau_1$; after they leave the constraints they carry no term.
        """
        k = self.k
        a = np.asarray(a, dtype=float)
        h = self.hubble(a)
        w_c, w_b, w_g = self.c_c / a, self.c_b / a, self.c_g / a**2
        photon_d = -np.nan_to_num(f["tau_0"])
        photon_v = np.nan_to_num(f["tau_1"])
        terms = (k**2 * f["phi_h"], w_c * f["delta_c"], 3.0 * w_c * h * f["v_c"] / k,
                 w_b * f["delta_b"], 3.0 * w_b * h * f["v_b"] / k, 4.0 * w_g * photon_d,
                 4.0 * w_g * h * photon_v / k)
        energy = terms[0] - (terms[1] - terms[2] + terms[3] - terms[4] + terms[5] - terms[6])
        if self.nn and "nu_0" in f:
            w_n = self.c_n / a**2
            nu_terms = (4.0 * w_n * -np.nan_to_num(f["nu_0"]),
                        4.0 * w_n * h * np.nan_to_num(f["nu_1"]) / k)
            energy = energy - (nu_terms[0] - nu_terms[1])
            terms = terms + nu_terms
        return energy / np.maximum(sum(np.abs(x) for x in terms), 1e-300)


def solve_transition(
    k_com: float,
    background: Background,
    eta: np.ndarray,
    *,
    eta_i: float,
    eta_star: float,
    kappa_prime_at: KappaPrime,
    a_read_end: float,
    phi_i: float = 1.0,
    omega_b_h2: float = 0.0224,
    f_2: float = F2_ANISOTROPIC,
    ell_max: int = STEP_TWO_ELL_MAX,
    switch: float = SWITCH,
    exit_fraction: float = PHOTON_EXIT_FRACTION,
    slip_derivative: str = "trajectory",
    gravity: bool = True,
    potential: Callable[[np.ndarray | float], tuple] | None = None,
    initial: tuple[float, float] | None = None,
    rtol: float = 1e-11,
    rtol_stiff: float | None = None,
    atol: float = 1e-15,
    nu_ell_max: int | None = None,
    neutrinos: str = "free",
    nu_exit_fraction: float | None = None,
    rtol_tight: float | None = None,
) -> SolvedMode:
    r"""One mode through the transition, from $\eta_i$ to $\eta_0$, on `eta`.

    `delta_t` is $\delta T=-\tau_0$, `tau_1` and `photon_dipole` are $\tau_1$
    and `photon_quadrupole` is $\tau_2$, all the photons' own and NaN once
    they have left the constraints; `v_b` is the baryons' own velocity.
    `eta_switch` is where tight coupling was left.

    **Three kinds of gravity.** By default the potentials are solved with
    the matter and the photons, as `radiation_era` solves them, and the
    photons and baryons source them through the transition. `potential`
    hands in $(\Phi_A,\Phi_H')$ as a function of $a$ instead, which the
    photons and baryons feel and do not source: the released potential on a
    background without radiation, where (g2) keeps it bit for bit and the
    spectrum moves by A-5 alone. `gravity=False` sets both to zero, gate
    *(i)*'s configuration. In the last two `initial` is the photons'
    $(\tau_0,\tau_1)$ at $\eta_i$, nothing leaves a constraint, and the
    photons are dropped at the read end.
    """
    k = float(k_com)
    eta = np.asarray(eta, dtype=float)
    eta_0 = float(background.eta_0)
    if not 0.0 < eta_i < eta_star < eta_0:
        raise ValueError("need 0 < eta_i < eta_star < eta_0")
    constrained = gravity and potential is None
    if constrained and float(background.omega_r) <= 0.0:
        raise ValueError("the solved potential needs radiation: hand in the "
                         "released one where Omega_r = 0")
    if not constrained and initial is None:
        raise ValueError("without the solved potential, the photons' initial "
                         "(tau_0, tau_1) is needed")
    if slip_derivative not in SLIP_DERIVATIVES:
        raise ValueError(f"slip_derivative is one of {SLIP_DERIVATIVES}")
    eta_of_a, a_of = background.eta_of_a, background.a_of_eta
    mode = _Mode(k, background, omega_b_h2, f_2, gravity, ell_max, eta_of_a,
                 external=potential, nu_ell_max=nu_ell_max, neutrinos=neutrinos)
    nu_fraction = exit_fraction if nu_exit_fraction is None else float(nu_exit_fraction)
    a_i, a_star = float(a_of(eta_i)), float(a_of(eta_star))
    a_read_end = min(max(float(a_read_end), a_star), 1.0)

    kp_at = _as_kp(kappa_prime_at)

    def tight_rhs(x, y):
        a = math.exp(x)
        kp, dkp = kp_at(a)
        deriv, _ = mode.tight(a, y, kp, dkp, slip_derivative)
        return np.array(deriv, dtype=float) / mode.hubble(a)

    def hier_rhs(x, y):
        a = math.exp(x)
        return mode.hierarchy_rhs(a, y, kp_at(a)[0]) / mode.hubble(a)

    def hier_jac(x, y):
        a = math.exp(x)
        return mode.matrix(a, kp_at(a)[0]) / mode.hubble(a)

    def matter_rhs(x, y):
        a = math.exp(x)
        return np.array(mode.matter(a, y)[0], dtype=float) / mode.hubble(a)

    def matter_nu_rhs(x, y):
        a = math.exp(x)
        return np.array(mode.matter(a, y, with_nu=True)[0], dtype=float) / mode.hubble(a)

    def nu_share(x, ys):
        """The neutrinos' share of the momentum constraint after the photons left."""
        a = np.exp(x)
        f = mode.matter(a, ys, with_nu=True)[1]
        w_n = mode.c_n / a**2
        neutrinos = 4.0 / 3.0 * w_n * np.sqrt(ys[6] ** 2 + 3.0 * ys[5] ** 2) / k
        total = (np.abs(np.asarray(mode.hubble(a), dtype=float) * f["phi_a"])
                 + np.abs(mode.c_c / a * ys[_VC] / k) + np.abs(mode.c_b / a * ys[_VB] / k)
                 + 4.0 / 3.0 * w_n * np.abs(ys[6]) / k)
        return neutrinos / total

    def share(x, ys):
        """The photons' share of the momentum constraint, vectorised in x = ln a."""
        a = np.exp(x)
        f = mode.hierarchy_fields(a, ys, np.asarray(kp_at(a)[0], dtype=float))
        w_g = mode.c_g / a**2
        photons = 4.0 / 3.0 * w_g * np.sqrt(ys[_T0 + 1] ** 2 + 3.0 * ys[_T0] ** 2) / k
        total = (np.abs(np.asarray(mode.hubble(a), dtype=float) * f["phi_a"])
                 + np.abs(mode.c_c / a * ys[_VC] / k) + np.abs(mode.c_b / a * ys[_VB] / k)
                 + 4.0 / 3.0 * w_g * np.abs(ys[_T0 + 1]) / k)
        if mode.nn:
            total = total + 4.0 / 3.0 * mode.c_n / a**2 * np.abs(ys[mode.n + 1]) / k
        return photons / total

    scale = (abs(float(phi_i)) if constrained
             else max(abs(float(initial[0])), abs(float(initial[1])), 1e-300))

    # **The neutrinos' tight stretch at a hundredth of rtol.** The momentum-constraint
    # system amplifies any energy-constraint violation by a_eq/a over the radiation era
    # (T-194's mode); the neutrinos' quadrupole is integrated there, and its error feeds
    # Phi_A through the stress constraint. At rtol it leaves the energy constraint at
    # 1.4e-8 at eta_* on Planck's k = 30, against 3.2e-10 for the photons alone; at
    # rtol/100 it is below the photons' (G-42).
    tight_tol = (rtol if not mode.nn else rtol * 1e-2) if rtol_tight is None else float(rtol_tight)

    def run(rhs, a0, a1, y0, method, jac=None, tol=None):
        options = dict(jac=jac) if jac is not None else {}
        if tol is None:
            tol = rtol if jac is None or rtol_stiff is None else rtol_stiff
        sol = solve_ivp(rhs, (math.log(a0), math.log(a1)), y0, method=method,
                        rtol=tol, atol=atol * scale, dense_output=True,
                        **options)
        if not sol.success:
            raise RuntimeError(f"the transition failed at k={k}: {sol.message}")
        return sol

    # Tight coupling from the one start, on the growing mode (gravity) or on
    # the photons' given state (gate (i)).
    if constrained and mode.nn:
        y = _start_with_neutrinos(mode, background, k, eta_i, phi_i, kp_at, slip_derivative)
    elif constrained:
        g = growing_mode(k, background, eta_i, phi_i)
        y = np.array([g[0], g[1], g[2], -g[3], g[4], g[5]], dtype=float)
    else:
        # The baryons adiabatic with the photons: delta_b = 3 dT = -3 tau_0.
        t0, t1 = float(initial[0]), float(initial[1])
        y = np.array([0.0, 0.0, 0.0, t0, t1, -3.0 * t0 if gravity else 0.0])
    a_end = (1.0 if gravity
             else min(1.0, float(a_of(min(float(eta[-1]), eta_0)))))
    a_switch = switch_scale_factor(k, background, kappa_prime_at, a_i,
                                   min(a_star, a_end), switch)
    pieces = []
    if a_switch > a_i:
        sol = run(tight_rhs, a_i, a_switch, y, "DOP853", tol=tight_tol)
        pieces.append(("tight", a_i, a_switch, sol))
        y = sol.y[:, -1]
    # The hand-over: the first-order slip and quadrupole, the higher ranks zero.
    kp_s, dkp_s = kp_at(a_switch)
    _, f = mode.tight(a_switch, y, float(kp_s), float(dkp_s), slip_derivative)
    state = np.zeros(mode.n + mode.nn)
    state[[_PH, _DC, _VC, _DB, _VB]] = (y[0], y[1], y[2], y[5], float(f["v_b"]))
    state[_T0:_T0 + 3] = (y[3], y[4], float(f["tau_2"]))
    if mode.nn:
        state[mode.n:] = y[6:]
    # Implicit while the slip relaxes far faster than anything it drives, then
    # explicit: the same rows, and only the integrator changes.
    a_explicit = _stiff_until(mode, kp_at, a_switch, min(a_read_end, a_end))
    a, a_exit = a_switch, 1.0
    for a_stop, stiff in ((a_explicit, True), (min(a_read_end, a_end), False)):
        if a >= a_stop:
            continue
        if stiff:
            sol = run(hier_rhs, a, a_stop, state, "Radau", jac=hier_jac)
        else:
            sol = run(hier_rhs, a, a_stop, state, "DOP853")
        pieces.append(("hierarchy", a, a_stop, sol))
        state, a = sol.y[:, -1], a_stop
    if constrained and a < a_end:
        # Past the read end the photons are in the constraints alone, and leave
        # them where their share's mean over a period falls below the fraction.
        runs, x_exit = integrate_to_exit(
            [(hier_rhs, math.log(a_end))], math.log(a), state, share=share,
            eta_of_x=lambda x: float(background.eta_of_a(math.exp(x))),
            x_of_eta=lambda e: np.log(np.minimum(np.asarray(a_of(e), dtype=float), 1.0)),
            k=k, fraction=exit_fraction, rtol=rtol, atol=atol * scale)
        for _, _, x1, sol in runs:
            pieces.append(("hierarchy", a, a_end if x_exit is None else math.exp(x1), sol))
            state = sol.y[:, -1]
        if x_exit is None:
            a = a_end
        else:
            a = a_exit = math.exp(x_exit)
    a_exit_nu = float("nan")
    if mode.nn:
        # The neutrinos stay in the constraints after the photons, and leave by the
        # photons' rule on their own share, their window opening where the photons
        # left (sec:v180-construction).
        a_exit_nu = 1.0
        if a < a_end:
            y_mn = np.concatenate((state[:_T0], state[mode.n:]))
            runs, x_nu = integrate_to_exit(
                [(matter_nu_rhs, math.log(a_end))], math.log(a), y_mn, share=nu_share,
                eta_of_x=lambda x: float(background.eta_of_a(math.exp(x))),
                x_of_eta=lambda e: np.log(np.minimum(np.asarray(a_of(e), dtype=float), 1.0)),
                k=k, fraction=nu_fraction, rtol=rtol, atol=atol * scale)
            for _, _, x1, sol in runs:
                pieces.append(("matter_nu", a, a_end if x_nu is None else math.exp(x1), sol))
                y_mn = sol.y[:, -1]
            state = np.concatenate((y_mn[:_T0], np.zeros(mode.n - _T0)))
            if x_nu is None:
                a = a_end
            else:
                a = a_exit_nu = math.exp(x_nu)
    if a < a_end:
        if not constrained:
            a_exit = a        # the photons are dropped where they stop being read
        sol = run(matter_rhs, a, a_end, state[:_T0], "DOP853")
        pieces.append(("matter", a, a_end, sol))
    return _assemble(mode, background, eta, pieces, kp_at, slip_derivative,
                     a_star=a_star, a_exit=a_exit, a_switch=a_switch,
                     constrained=constrained, a_exit_nu=a_exit_nu)


def _start_with_neutrinos(mode, background, k, eta_i, phi_i, kp_at, slip_derivative):
    r"""The growing mode with the neutrinos, exactly on both constraints (sec:v180-construction).

    At unit $\Phi_A$: the neutrinos' quadrupole $\nu_2=-\tfrac14(k\eta_i)^2$ (the photons'
    variables, $s^\nu_2=-\nu_2$), $\Phi_H$ from the stress constraint, the common velocity
    from the momentum constraint at $\Phi_H'=0$ and the common $\delta T$ from the energy
    constraint, so the start lies on both, as `radiation_era.growing_mode` places it, and
    what the leading order leaves out is a decaying admixture (G-39). The state is then
    scaled so that the comoving curvature, read from the solver's own fields,
    $\mathcal R=\Phi_H+\tfrac23(\Phi_H'/\mathcal H-\Phi_A)/(1+w)$, is $-\tfrac32\Phi_i$:
    $-\tfrac53$ at the released $\Phi_i=\tfrac{10}9$, so $A_s$ keeps its meaning (G-40c)
    and $\Phi_A$ starts at $\tfrac{10}9/(1+\tfrac4{15}f_\nu)$.
    """
    a = float(background.a_of_eta(eta_i))
    h = float(mode.hubble(a))
    w_m = (mode.c_c + mode.c_b) / a
    w_r = (mode.c_g + mode.c_n) / a**2
    nu_2 = 0.0 if mode.fluid else -0.25 * (k * eta_i) ** 2
    phi_h = -1.0 + mode.stress_n / a**2 * nu_2
    v = -k * h / (w_m + 4.0 / 3.0 * w_r)
    d_t = h * v / k + k**2 * phi_h / (3.0 * w_m + 4.0 * w_r)
    nu = np.zeros(mode.nn)
    nu[0], nu[1] = -d_t, v
    if not mode.fluid:
        nu[2] = nu_2
    y = np.concatenate((np.array([phi_h, 3.0 * d_t, v, -d_t, v, 3.0 * d_t]), nu))
    kp, dkp = kp_at(a)
    _, f = mode.tight(a, y, float(kp), float(dkp), slip_derivative)
    curvature = float(comoving_curvature(background, a, f["phi_a"], f["phi_h"], f["phi_h_prime"]))
    return y * (-1.5 * float(phi_i) / curvature)


def _as_kp(kappa_prime_at: KappaPrime):
    r"""$\kappa'(a)$ and its derivative as floats for a float, as arrays for an array."""
    def kp_at(a):
        kp, dkp = kappa_prime_at(a)
        if isinstance(a, float):
            return float(kp), float(dkp)
        return np.asarray(kp, dtype=float), np.asarray(dkp, dtype=float)
    return kp_at


def comoving_curvature(background: Background, a, phi_a, phi_h, phi_h_prime):
    r"""The comoving curvature $\mathcal R=\Phi_H+\tfrac23(\Phi_H'/\mathcal H-\Phi_A)/(1+w)$.

    $w$ is the whole background's, the neutrinos and $\Lambda$ in it: the quantity
    the start is normalised by (G-40c) and that G-41 carries through equality.
    """
    a = np.asarray(a, dtype=float)
    o_r, o_m, o_l = background.omega_r / a**4, background.omega_m / a**3, background.omega_lambda
    one_plus_w = (4.0 / 3.0 * o_r + o_m) / (o_r + o_m + o_l)
    hubble = np.asarray(background.conformal_hubble(a), dtype=float)
    return phi_h + 2.0 / 3.0 * (phi_h_prime / hubble - phi_a) / one_plus_w


@dataclass(frozen=True)
class StartReadings:
    r"""One mode's start, read from the solver's own fields at $\eta_i$ (G-40a, G-40c)."""

    k_com: float
    eta_i: float
    a_i: float
    phi_a: float
    phi_h: float
    #: $(\Phi_A+\Phi_H)/\Phi_A$, against $-\tfrac25f_\nu$ outside the horizon.
    stress: float
    curvature: float
    nu_2: float


def start_readings(k_com: float, background: Background, *, eta_i: float,
                   kappa_prime_at: KappaPrime, phi_i: float = 1.0, omega_b_h2: float = 0.0224,
                   f_2: float = F2_ANISOTROPIC, ell_max: int = STEP_TWO_ELL_MAX,
                   slip_derivative: str = "trajectory", nu_ell_max: int | None = None,
                   neutrinos: str = "free") -> StartReadings:
    r"""The start `solve_transition` makes, read without integrating.

    The same `_Mode`, the same `_start_with_neutrinos` and the same `tight` fields as the
    solve, so a reading here is the solve's start and not a second construction of it.
    """
    if not background.nu_fraction:
        raise ValueError("the start's readings are the neutrinos' (sec:v180-test); "
                         "this background carries none")
    mode = _Mode(k_com, background, omega_b_h2, f_2, True, ell_max, background.eta_of_a,
                 external=None, nu_ell_max=nu_ell_max, neutrinos=neutrinos)
    kp_at = _as_kp(kappa_prime_at)
    y = _start_with_neutrinos(mode, background, k_com, eta_i, phi_i, kp_at, slip_derivative)
    a = float(background.a_of_eta(eta_i))
    kp, dkp = kp_at(a)
    _, f = mode.tight(a, y, float(kp), float(dkp), slip_derivative)
    phi_a, phi_h = float(f["phi_a"]), float(f["phi_h"])
    return StartReadings(
        k_com=float(k_com), eta_i=float(eta_i), a_i=a, phi_a=phi_a, phi_h=phi_h,
        stress=(phi_a + phi_h) / phi_a,
        curvature=float(comoving_curvature(background, a, phi_a, phi_h, f["phi_h_prime"])),
        nu_2=float(y[y.size - mode.nn + 2]) if mode.nn > 2 else 0.0)


def _stiff_until(mode, kp_at, a_start, a_stop, ratio=None):
    r"""The first $a$ at which the hierarchy's stiffness falls to `STIFF_RATIO`."""
    ratio = STIFF_RATIO if ratio is None else ratio

    def excess(ln_a):
        a = math.exp(ln_a)
        return mode.stiffness(a, float(kp_at(a)[0])) - ratio

    lo, hi = math.log(a_start), math.log(a_stop)
    if excess(lo) <= 0.0:
        return float(a_start)
    if excess(hi) > 0.0:
        return float(a_stop)
    return math.exp(brentq(excess, lo, hi, xtol=1e-12, rtol=1e-12))


def _fields(mode, phase, a, state, kp_at, slip_derivative):
    kp, dkp = kp_at(a)
    if phase == "tight":
        return mode.tight(a, state, kp, dkp, slip_derivative)[1]
    if phase == "hierarchy":
        return mode.hierarchy_fields(a, state, kp)
    if phase == "matter_nu":
        return mode.matter(a, state, with_nu=True)[1]
    return mode.matter(a, state)[1]


def _assemble(mode, background, eta, pieces, kp_at, slip_derivative, *,
              a_star, a_exit, a_switch, constrained, a_exit_nu=float("nan")) -> SolvedMode:
    n = eta.size
    names = ("phi_a", "phi_h", "phi_a_prime", "phi_h_prime", "delta_c", "v_c",
             "delta_b", "v_b", "v_b_prime", "tau_0", "tau_1", "tau_2")
    out = {name: np.full(n, np.nan) for name in names}
    # Read in a through the background's own a(eta); a point on a boundary
    # takes the later phase, and the last point the last.
    a_grid = np.minimum(np.asarray(background.a_of_eta(eta), dtype=float), 1.0)
    filled = np.zeros(n, dtype=bool)
    last = len(pieces) - 1
    for i, (phase, a0, a1, sol) in enumerate(pieces):
        inside = ((a_grid >= a0 * (1 - 1e-14)) & ((a_grid < a1) | (i == last)) & ~filled)
        if not inside.any():
            continue
        a = np.clip(a_grid[inside], a0, a1)
        f = _fields(mode, phase, a, sol.sol(np.log(a)), kp_at, slip_derivative)
        for name in names:
            out[name][inside] = np.broadcast_to(f[name], a.shape)
        filled |= inside

    def at(a_wanted):
        for phase, a0, a1, sol in reversed(pieces):
            if a0 * (1 - 1e-14) <= a_wanted <= a1 * (1 + 1e-14):
                a = np.array([min(max(a_wanted, a0), a1)])
                return _fields(mode, phase, a, sol.sol(np.log(a)), kp_at, slip_derivative)
        return None

    f_star = at(a_star)
    f_exit = at(a_exit) if a_exit < 1.0 else None
    with np.errstate(divide="ignore", invalid="ignore"):
        stress = (out["phi_a"] + out["phi_h"]) / out["phi_a"]
    after = (a_grid > a_star) & np.isfinite(stress)

    def first(f, name):
        return float(np.asarray(f[name]).ravel()[0]) if f is not None else float("nan")

    return SolvedMode(
        k_com=mode.k, eta=eta,
        phi_a=out["phi_a"], phi_h=out["phi_h"], phi_a_prime=out["phi_a_prime"],
        phi_h_prime=out["phi_h_prime"], delta_c=out["delta_c"], v_c=out["v_c"],
        delta_b=out["delta_b"], v_b=out["v_b"],
        delta_t=-out["tau_0"], tau_1=out["tau_1"],
        photon_dipole=out["tau_1"], photon_quadrupole=out["tau_2"],
        phi_a_star=first(f_star, "phi_a"),
        delta_t_star=-first(f_star, "tau_0"),
        eta_exit=(float(background.eta_of_a(a_exit)) if a_exit < 1.0
                  else float(background.eta_0)),
        energy_residual_star=(float(mode.energy_residual(a_star, f_star)[0])
                              if f_star is not None and constrained else float("nan")),
        energy_residual_exit=(float(mode.energy_residual(a_exit, f_exit)[0])
                              if f_exit is not None and constrained else float("nan")),
        stress_exit=((first(f_exit, "phi_a") + first(f_exit, "phi_h")) / first(f_exit, "phi_a")
                     if f_exit is not None else 0.0),
        stress_max=float(np.max(np.abs(stress[after]))) if after.any() else 0.0,
        eta_switch=float(background.eta_of_a(a_switch)),
        v_b_prime=out["v_b_prime"],
        eta_exit_nu=(float("nan") if not np.isfinite(a_exit_nu)
                     else float(background.eta_of_a(a_exit_nu)) if a_exit_nu < 1.0
                     else float(background.eta_0)),
    )
