r"""(102) evaluated in two frames, and decomposed by **rank**.

This module exists because two consumers need the same thing --- the F5 figure
and the frame-invariance measurement --- and the second had it as a private
function in a script. A proof-of-concept used by two release-candidate artefacts
is a module with tests, not a helper someone imports across `scripts/`.

**The decomposition is by rank, not by the three-way split of \S7.1.1.** That
split --- primary, Doppler, integrated --- is a *Newtonian-frame* construction:
it descends from (110) and (111), which exist only after $\tilde\sigma_{ab}=0$
has removed the shear sector. Decomposing the CDM frame that way would be
reporting a Newtonian-frame answer about a frame that is not Newtonian. The rank
split $C_0,C_1,C_2$ is what (89) actually produces and is defined in any frame,
which is what makes it the covariant statement --- the PI's call, 2026-10-14.

What the two frames carry:

| | Newtonian | CDM |
|---|---|---|
| rank 0, $C_0$ | $0$ | $-\tfrac52a\mathcal B_2$ |
| rank 1, $C_1$ | the whole source | shifted by $-(v'-\kappa'v)/k$ |
| rank 2, $C_2$ | $0$ | $v/k$ |

**The transfer function is linear in the $C_A$ and $C_\ell$ is not.** That is
why `transfer_by_rank` returns three arrays that add, and why
`cl_cross` exists at all: the rank contributions to $C_\ell$ do **not** add, and
the cross terms are the difference. A figure that showed only the three
auto-spectra would be a figure whose parts do not sum to the whole it is drawn
beside.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from scipy.interpolate import CubicSpline

from functions.background.flrw import OMEGA_GAMMA_H2, Background
from functions.spectra.acoustic import (
    TIGHT_COUPLING_FACTOR as ACOUSTIC_TIGHT_COUPLING_FACTOR,
    acoustic_start_eta,
    adiabatic_growing_mode,
    common_start_eta,
    required_acoustic_points,
    sound_horizon_from_zero,
    baryon_photon_ratio, solve_acoustic,
)
from functions.spectra.angular import cl_covariant_route
from functions.spectra.bessel_table import BesselTable
from functions.spectra.coefficients import (
    CoefficientSet,
    background_fluid,
    cdm_set,
    gravitational_rank_one,
    newtonian_set,
    rank_one_source,
)
from functions.spectra.line_of_sight import Sources
from functions.spectra.decoupling import (
    F2_DEFAULT,
    RecombinationHistory,
    diffusion_scale,
)
from functions.spectra.frame_transform import FrameShift, cdm_frame_shift
from functions.spectra.integral_solution import integral_solution
from functions.spectra.pipeline import N_ETA_FLOOR, required_n_eta
from functions.spectra.potentials import (
    matter_domination_eta,
    potential_derivative,
    potentials,
)
from functions.spectra.radiation_era import SolvedMode, solve_mode
from functions.spectra.transition import READ_END, read_end_scale_factor, solve_transition
from functions.spectra.transition import start_readings as transition_start_readings
from functions.spectra.transfer import (
    ANNALS_II_GAMMA,
    transfer_function,
)

__all__ = [
    "ModeHistory",
    "SOLVED_PHI_I",
    "TwoFrameEnvironment",
    "build_environment",
    "cl_cross",
    "coefficient_sets",
    "mode_history",
    "solved_mode",
    "start_readings",
    "transfer_by_rank",
]

#: The tight-coupling window. **Re-exported, not defined here** --- finding
#: **T-58**: it was defined in three places with three values, and
#: `functions.spectra.acoustic` is now the one that has it.
TIGHT_COUPLING_FACTOR = ACOUSTIC_TIGHT_COUPLING_FACTOR


#: $c/H_0$ in Mpc for $h=1$. The bundle works in units of $c/H_0$, the fit of
#: (J.5) works in Mpc$^{-1}$, and this is the only place the two meet.
HUBBLE_RADIUS_MPC = 2997.92458

#: $\Phi_i$ for the solved potential: the primordial value, $\tfrac{10}9$ of the
#: matter-era $k\to0$ value the released potential is normalised to, so the
#: two potentials carry one amplitude and step 2 is scored against step 1 at it.
SOLVED_PHI_I = 10.0 / 9.0

#: The two readings of the photons through the end of tight coupling: the
#: predecessor's held pair, and A-5 (`TwoFrameEnvironment.transition`).
TRANSITIONS = ("held", "a5")

#: **A-5 taken apart, for the registered record (`sec:a5-construction`).**
#: Released empty, so nothing moves until a diagnostic sets a key, measures,
#: and restores it in a `finally`, as `BULK_SOURCE_CONTROLS` is used:
#:
#: - `"factor": False` removes the factor from the held pair, and nothing else;
#: - `"doppler": "photons"` has A-5's Doppler slot and Thomson term read the
#:   photons' dipole, as the pair did, where the released path reads the
#:   baryons' own velocity;
#: - `"quadrupole": False` drops A-5's fourth slot.
#:
#: Removing the factor, then carrying the hierarchy through the transition,
#: then reading the baryons' velocity, then adding the quadrupole slot, is the
#: registration's A-5 in four; each key raises where it cannot act.
A5_READING: dict[str, object] = {}


def _check_a5_reading(env: "TwoFrameEnvironment") -> None:
    """A key of `A5_READING` set on the path it does not read on raises."""
    keys = set(A5_READING)
    allowed = {"doppler", "quadrupole"} if env.transition == "a5" else {"factor"}
    if keys - allowed:
        raise ValueError(f"A5_READING {sorted(keys - allowed)} does not read on "
                         f"the {env.transition!r} path")
    if A5_READING.get("doppler", "baryons") not in ("baryons", "photons"):
        raise ValueError("A5_READING['doppler'] is 'baryons' or 'photons'")

@dataclass(frozen=True)
class TwoFrameEnvironment:
    r"""Everything both frames share, built once for a whole $k$ grid."""

    background: Background
    recombination: RecombinationHistory
    eta: np.ndarray
    eta_star: float
    a: np.ndarray
    conformal_hubble: np.ndarray
    conformal_hubble_prime: np.ndarray
    rho: np.ndarray
    pressure: np.ndarray
    phi_a: np.ndarray
    phi_h: np.ndarray
    phi_a_prime: np.ndarray
    phi_h_prime: np.ndarray
    r_baryon: np.ndarray
    r_baryon_prime: np.ndarray
    kappa_prime: np.ndarray
    kappa_second: np.ndarray
    visibility: np.ndarray
    #: $e^{-\kappa}$ on the same grid. Carried so that **A-2** is a choice a
    #: caller can make and measure rather than one baked in --- finding T-41.
    opacity: np.ndarray
    damping_k: float
    omega_b_h2: float
    #: The $k$ this environment's $\eta$ grid was sized for. **Finding T-34.**
    #: `required_n_eta` gives six samples per $j_\ell$ oscillation at this $k$
    #: and no more, so asking for a larger one aliases the line-of-sight
    #: integral --- which is T-3, and it returns a smooth, plausible, wrong
    #: answer rather than an error. `check_k` is what makes it an error.
    k_max: float = float("inf")
    #: Appendix J's shape parameter and the dimensionless $h$, carried so the
    #: transfer function can be evaluated per mode. Defaults are *Annals II*
    #: \S8.3.2's standard-CDM model, $\Gamma=0.48$ and $h=0.5$, because that is
    #: the model `CDM_MODEL` reconstructs. **Finding T-37.**
    transfer_gamma: float = ANNALS_II_GAMMA
    hubble_h: float = 0.5
    #: `False` restores the pre-T-37 behaviour --- $\Phi$ handed to every mode
    #: with no $k$ in it --- so the change is a measurement rather than a claim.
    #: It is not a physics switch to leave lying about: it exists to regenerate
    #: the v1.2.0-dev figures both ways and comes out once the PI has chosen.
    apply_transfer: bool = True
    #: **Approximation A-2, and the default is the one this project already
    #: chose on 2026-10-06 --- findings T-41 and T-42.**
    #:
    #: `provenance/SOURCE-APPROXIMATIONS-v1.md` records A-2 in full: weighting
    #: the integrated sources with $\mathcal V=\kappa'e^{-\kappa}$, as (178)
    #: prints it, gives $D_\ell\propto\ell^2$ --- *"there is no Sachs--Wolfe
    #: plateau at all"* --- while $e^{-\kappa}$, **as (98) prints it**, is flat
    #: to 30% over $2\le\ell\le20$. Both forms are the antecedent's, (98) is the
    #: earlier and less approximated, and **the bundle took (98)**.
    #:
    #: `pipeline` has carried that since the day it was found. **This path was
    #: written afterwards and passed $\mathcal V$**, reintroducing the defect by
    #: default --- finding **T-42**. Re-measured here: the rise from $\ell=2$ to
    #: 30 is **80.5x** with $\mathcal V$ and **8.17x** with $e^{-\kappa}$.
    #:
    #: `"opacity"` is therefore the default. `"printed"` reproduces (178)
    #: exactly and exists so the departure stays visible and measurable, which
    #: is what `source_doppler` and `source_integrated` already do.
    #:
    #: **Finding T-57, 2026-10-17. The paragraph above was written and the
    #: default below was not changed.** For eleven days this field read
    #: `"printed"` while its own documentation said `"opacity"` --- so every
    #: caller that did not name the weight took $\mathcal V$, and none of the
    #: eight named it. F2, F5, F7, F9, D6, D7, `compare_criterion_5b` and the
    #: benchmark all ran under the weighting A-2 says the bundle departs from.
    #: Measured on `PLANCK_MODEL` before the change: the rank-one (Doppler)
    #: sector is **100.5% of the transfer at every $2\le\ell\le100$**, against
    #: **0.1%** under $e^{-\kappa}$, and $D_2/D_{30}$ moves from 0.0082 to
    #: 0.0895 on the switch alone.
    #:
    #: **A docstring is not an executable decision.** T-41/T-42 were recorded,
    #: the reasoning was written out in full, and the one-line change was
    #: missed; nothing in the bundle could see the gap because no gate compared
    #: a default against the prose above it. `check_release_hygiene.py` now
    #: requires every released caller to name this argument, which is the
    #: enforcement A-1 asked for in words --- *"the caller states which"* ---
    #: and never had.
    #: **Finding T-69, 2026-10-19 --- flipped back to the antecedent.**
    #: A-2's basis is void. The measurement that justified departing from
    #: (102)'s printed $\mathcal V$ was taken **before T-66**, when
    #: $\kappa'\tilde v_B$ was too large by $k_{\rm com}$ --- and the object
    #: that destroyed the plateau is exactly
    #: $\mathcal V\kappa'\sim\kappa'^2e^{-\kappa}$, which T-66 divided by $k$.
    #: Re-measured on all three backgrounds, the $\mathcal V$ row no longer
    #: rises ($4.29\to1212$ became $0.371\to0.008$: the trend **reversed**),
    #: and on the one criterion that separates the two weights --- **does the
    #: spectrum have acoustic structure** --- $\mathcal V$ has interior maxima
    #: on **3 of 3** backgrounds and $e^{-\kappa}$ on **0 of 3**.
    #:
    #: This bundle's rule is reproduce the antecedent unless there is a
    #: measured reason to depart. The measured reason has evaporated, so the
    #: default returns to what (102) prints. **`"opacity"` is retained as the
    #: named control**, exactly as it was the default before.
    line_of_sight_weight: str = "printed"
    #: **Finding T-51, decision S40.** `"derived"` starts each mode where
    #: $k\,r_s(\eta)\le\varepsilon$; `"z_max"` starts every mode at the first
    #: point of the recombination grid, which is what this route did until
    #: 2026-10-16 and what discarded 51--64% of the sound horizon. **The defect
    #: had one instance per route** --- here, in `pipeline.run` and in
    #: `two_route` --- and all three began in the same place, which is why no
    #: comparison among them could see it. T-3's lesson, in triplicate.
    acoustic_start: str = "derived"
    #: **`"radiation era"`: one start for every mode** (sec:a3-construction),
    #: $\eta_i$ with $a_i\le10^{-3}a_{\rm eq}$ and $k_{\max}\eta_i\le10^{-2}$, on
    #: the adiabatic growing mode. 0 for the other two starts, which do not use it.
    eta_i: float = 0.0
    #: **`"solved"`: sec:a3-construction, steps 2 and 3.** Each mode's potential is
    #: integrated with the matter and the photons from `eta_i`
    #: (`radiation_era.solve_mode`), and that one $\Phi(k,\eta)$ drives the
    #: oscillator and fills the Sachs--Wolfe and integrated slots; (J.5) is not
    #: applied to it. Only on a background with radiation: where $\Omega_r=0$
    #: the released potential is kept, which is the restated (g2). Under
    #: `"solved"` the `phi_*` fields above stay the released potential, and a
    #: mode's own is `mode_history(k, env)`'s.
    potential: str = "released"
    #: **The photons through the end of tight coupling (v1.5.0, A-5).**
    #: `"held"` is the predecessor: the pair (152)--(153) to `eta_couple` and
    #: held, no slip and no quadrupole, and the diffusion applied as a factor
    #: at $R=0$. `"a5"` carries the photons through the transition by the
    #: hierarchy with Thomson scattering (`transition`), reads them until
    #: $1-W\le10^{-4}$, gives the Doppler slot the baryons' own velocity and
    #: the in-scattered quadrupole its slot, and applies no factor
    #: (`sec:a5-construction`). It needs the one start, `"radiation era"`.
    transition: str = "held"
    #: $f_2=1-\bar f_2$, the environment's one input for the quadrupole's
    #: collision term (T-206): the factor's coefficient $\tfrac45f_2^{-1}$ under
    #: `"held"`, and the hierarchy's and the fourth slot's under `"a5"`.
    f_2: float = F2_DEFAULT
    #: The neutrinos' hierarchy under `"a5"` (v1.8.0): `"free"`, or `"fluid"` with
    #: their rows from $\ell=2$ absent (the recorded first step), closed at
    #: `nu_ell_max` (G-43 raises it). Without neutrinos in the background, unread.
    neutrinos: str = "free"
    nu_ell_max: int = 32
    #: The tabulated $r_s(\eta)$ from the big bang, and the single reference
    #: $\Phi_A$ is normalised at. `None` only on an environment built before
    #: these existed, which nothing now does.
    eta_rs: np.ndarray | None = None
    r_s_table: np.ndarray | None = None
    md_reference: float = 0.0

    @property
    def weight(self) -> np.ndarray:
        """The line-of-sight weight this environment was built to carry."""
        if self.line_of_sight_weight == "opacity":
            return self.opacity
        if self.line_of_sight_weight == "printed":
            return self.visibility
        raise ValueError(
            f"line_of_sight_weight must be 'opacity' (e^-kappa, as (98) "
            f"prints it, and this project's choice since 2026-10-06) or "
            f"'printed' (V, as (178) prints it, which has no Sachs-Wolfe "
            f"plateau); got {self.line_of_sight_weight!r}. See approximation "
            f"A-2 and findings T-41 and T-42.")

    def transfer_at(self, k_com: float) -> float:
        r"""$T(k)$ of (J.5), corrected (**B-10**), at one comoving mode.

        **The unit conversion is the whole of this method and it is where a
        factor would hide.** `k_com` is in the bundle's units, where $h_0=1$ and
        lengths are in $c/H_0 = 2997.9/h$ Mpc, while (J.5)'s fit wants
        Mpc$^{-1}$:

        $$k[\mathrm{Mpc}^{-1}] = k_{com}\,h/2997.9 .$$

        At the top of the $k$ grid, $k_{com}=1900$ with $h=0.5$, that is
        $0.317\,\mathrm{Mpc}^{-1}$ and $T=0.045$ --- a factor of twenty-two in
        the potential and five hundred in power. Which is the point: without it
        every mode is driven by the same $\Phi$ and the acoustic peak *heights*
        carry no radiation-era suppression at all.
        """
        if not self.apply_transfer:
            return 1.0
        k_mpc = float(k_com) * self.hubble_h / HUBBLE_RADIUS_MPC
        return float(transfer_function(
            np.array([k_mpc]), gamma=self.transfer_gamma, h=self.hubble_h)[0])

    def check_k(self, k: float) -> None:
        r"""Raise if `k` is past what this environment's eta grid can resolve.

        `pipeline.run` has carried this guard since T-3. `build_environment` is
        a second entry point to the same physics and had none: it trusted its
        caller to pass the right $k_{\max}$, and in `figure_f7_frames.py` the
        caller passed the probe modes instead of the grid. The check belongs
        where both callers pass through, which is here.
        """
        if float(k) > self.k_max * (1.0 + 1e-9):
            samples = 6.0 * self.k_max / float(k)
            raise ValueError(
                f"this environment's eta grid was built for k_max={self.k_max:.1f} "
                f"and was asked for k={float(k):.1f}: {samples:.1f} samples per "
                f"j_l oscillation at that k, against the 6 required_n_eta "
                f"guarantees. Below 2 it is aliased and the spectrum comes back "
                f"smooth, plausible and wrong -- findings T-3 and T-34. Build the "
                f"environment with the k grid's maximum."
            )


def build_environment(
    k_max: float,
    *,
    omega_m: float = 1.0,
    omega_b_h2: float = 0.0224,
    n_eta: int | None = None,
    omega_lambda: float = 0.0,
    omega_r: float = 0.0,
    transfer_gamma: float = ANNALS_II_GAMMA,
    hubble_h: float = 0.5,
    apply_transfer: bool = True,
    f_2: float = F2_DEFAULT,
    line_of_sight_weight: str = "printed",
    acoustic_start: str = "derived",
    recombination_n_eta: int | None = None,
    potential: str = "released",
    transition: str = "held",
    nu_fraction: float = 0.0,
    neutrinos: str = "free",
    nu_ell_max: int = 32,
) -> TwoFrameEnvironment:
    r"""The $k$-independent half: background, recombination, potentials.

    $\mathcal H'$, $\rho$ and $p$ come from `background_fluid`, which derives all
    three from one expression so Appendix G cannot disagree with the
    $\Omega$'s. $R'=\mathcal HR$ is exact because $R\propto a$, so nothing here
    is splined except the potentials, whose derivative (179) needs anyway.
    """
    # **The neutrinos' share of omega_r (v1.8.0).** Zero is v1.7.0's photons alone. A
    # radiation density above the photons' at hubble_h with no share named is refused:
    # it would solve the neutrinos as photons, which no gate would see (G-38's guard).
    photons_only = OMEGA_GAMMA_H2 / float(hubble_h) ** 2
    if float(nu_fraction) == 0.0 and float(omega_r) > photons_only * (1.0 + 1e-9):
        raise ValueError(f"omega_r = {omega_r} is above the photons' {photons_only} at "
                         f"h = {hubble_h}: name the neutrinos' share, nu_fraction")
    if float(nu_fraction) != 0.0 and (str(potential) != "solved" or str(transition) != "a5"):
        raise ValueError("the neutrinos are carried on the released route alone, the solved "
                         "potential through A-5: the predecessors' routes are photons-only "
                         "(v1.8.0, the PI's decision of 29 December)")
    background = Background(omega_m=omega_m, omega_lambda=omega_lambda,
                            omega_r=omega_r, nu_fraction=float(nu_fraction))
    # T-108: the background's own h, named at the call site rather than left
    # to RecombinationHistory.build's 0.674. Under RECOMBINATION_H ==
    # "released" it is ignored and 0.674 is used, so nothing moves until
    # the control is flipped. S43's rule, applied to h rather than to a
    # weight --- the gate counts the one and not the other.
    # **`recombination_n_eta` is `None` on the released path --- P1T->P1B #13,
    # 2026-10-29.** `RecombinationHistory.build` grids at 4000 points over the
    # whole span, and `c12` derives that a uniform grid accumulating kappa from
    # kappa' by trapezoid lowers the visibility by $(h\kappa'(\eta_\ast))^2/12$.
    # **D39 refined the line-of-sight grid with this one held at 4000
    # throughout**, so a bias here sits in every row of that sweep equally,
    # including the Richardson limit T-164's 0.95\% is measured against --- and
    # a refinement cannot see an error frozen into a grid it does not refine.
    # D40 moves it. The default is `None` so nothing released changes until
    # something passes a number.
    recombination = RecombinationHistory.build(
        background, omega_b_h2=omega_b_h2, h=float(hubble_h),
        **({} if recombination_n_eta is None
           else {"n_eta": int(recombination_n_eta)}))
    eta_star = recombination.eta_star
    span = float(background.eta_0 - recombination.eta[0])
    # **The floor is applied here too --- finding T-58.** `required_n_eta` is
    # the rate the $j_\ell$ oscillation demands at $k_{\max}$; `N_ETA_FLOOR` is
    # what the *recombination* structure demands near $\eta_*$, which no
    # function in this bundle yet derives (S33). `two_route` has carried the
    # floor since T-45 and this path did not, so an environment built at a
    # modest $k_{\max}$ was under-resolved where the visibility lives rather
    # than where the Bessel function oscillates. Measured against `two_route`'s
    # (177)--(179) column at $k=10$: **2.4e-01 without the floor, 5.9e-03 with
    # it** --- a factor of forty, from a grid that looked derived.
    n = max(N_ETA_FLOOR, required_n_eta(k_max, span)) if n_eta is None else n_eta
    eta = np.linspace(recombination.eta[0], background.eta_0, n)

    # **T-51/S40.** r_s from the big bang, and the one reference Phi_A is
    # normalised at, so that every mode shares a Phi_A(0,k) however early it
    # starts. Equality for a background with radiation; for Omega_r = 0 there
    # is no equality and the r_s table's own floor serves.
    eta_rs, r_s_table = sound_horizon_from_zero(
        background, float(eta_star), omega_b_h2=omega_b_h2)
    md_reference = float(recombination.eta[0])
    derived = str(acoustic_start) in ("derived", "radiation era")
    if str(acoustic_start) not in ("derived", "z_max", "radiation era"):
        raise ValueError("acoustic_start is 'radiation era' (A-3's one start), "
                         "'derived' (S40) or 'z_max' (the control)")
    eta_i = (common_start_eta(background, float(k_max))
             if str(acoustic_start) == "radiation era" else 0.0)
    if str(potential) not in ("released", "solved"):
        raise ValueError("potential is 'released' (D/a with (J.5)) or 'solved' "
                         "(sec:a3-construction)")
    if str(potential) == "solved" and str(acoustic_start) != "radiation era":
        raise ValueError("the solved potential starts every mode at the one "
                         "eta_i: it needs acoustic_start='radiation era'")
    if str(transition) not in TRANSITIONS:
        raise ValueError(f"transition is one of {TRANSITIONS}")
    if str(transition) == "a5" and str(acoustic_start) != "radiation era":
        raise ValueError("A-5 carries every mode from the one eta_i: it needs "
                         "acoustic_start='radiation era'")

    phi_a, phi_h = (potentials(background, eta, constant_below=md_reference)
                    if derived else potentials(background, eta))
    a = background.a_of_eta(eta)
    cH = background.conformal_hubble(a)
    rho, pressure, cH_prime = background_fluid(
        a, omega_m=omega_m, omega_lambda=omega_lambda, omega_r=omega_r)
    r = baryon_photon_ratio(a, omega_b_h2=omega_b_h2)

    # T-191: kappa', W and V from one kappa on this grid.
    kappa_prime, opacity, visibility = recombination.weights_on(eta)
    k_d = diffusion_scale(recombination, r_of_eta=np.zeros_like(recombination.eta),
                          f_2=f_2)

    return TwoFrameEnvironment(
        background=background, recombination=recombination, eta=eta,
        eta_star=eta_star, a=a, conformal_hubble=cH,
        conformal_hubble_prime=cH_prime, rho=rho, pressure=pressure,
        phi_a=phi_a, phi_h=phi_h,
        phi_a_prime=potential_derivative(eta, phi_a),
        phi_h_prime=potential_derivative(eta, phi_h),
        r_baryon=r, r_baryon_prime=cH * r,
        kappa_prime=kappa_prime,
        kappa_second=np.gradient(kappa_prime, eta, edge_order=2),
        visibility=visibility,
        opacity=opacity,
        line_of_sight_weight=str(line_of_sight_weight),
        acoustic_start=str(acoustic_start), eta_i=float(eta_i),
        potential=str(potential), eta_rs=eta_rs,
        r_s_table=r_s_table, md_reference=float(md_reference),
        k_max=float(k_max), transfer_gamma=float(transfer_gamma),
        hubble_h=float(hubble_h), apply_transfer=bool(apply_transfer),
        damping_k=float(k_d(eta_star)), omega_b_h2=omega_b_h2,
        transition=str(transition), f_2=float(f_2),
        neutrinos=str(neutrinos), nu_ell_max=int(nu_ell_max),
    )


@dataclass(frozen=True)
class ModeHistory:
    r"""One mode on the line-of-sight grid: what **both** frames are built from.

    The potentials and their derivatives, the photon pair the slots read, and
    the shift to the CDM frame. `solved` is the solve when the potential
    was solved for this mode, and `None` on the released path.
    """

    phi_a: np.ndarray
    phi_h: np.ndarray
    phi_a_prime: np.ndarray
    phi_h_prime: np.ndarray
    delta_t: np.ndarray
    tau_1: np.ndarray
    shift: FrameShift
    solved: SolvedMode | None = None
    #: Under A-5: the baryons' own velocity and its derivative, for the
    #: Doppler slot and the Thomson term, and the photons' quadrupole $\tau_2$
    #: for the fourth slot. `None` on the predecessor's path, where the
    #: baryons move with the pair ($v_b=\tau_1$) and there is no quadrupole.
    v_b: np.ndarray | None = None
    v_b_prime: np.ndarray | None = None
    photon_quadrupole: np.ndarray | None = None


def solves_potential(env: TwoFrameEnvironment) -> bool:
    r"""Whether `env`'s modes carry the solved potential: `"solved"` and $\Omega_r>0$.

    Where $\Omega_r=0$ the released potential is kept --- the restated (g2) ---
    so the wiring cannot move those backgrounds.
    """
    return env.potential == "solved" and float(env.background.omega_r) > 0.0


def mode_history(k_com: float, env: TwoFrameEnvironment,
                 **solve_options) -> ModeHistory:
    r"""One mode's potentials, photon pair and CDM velocity on `env.eta`.

    **The one place a mode's dynamics are computed**, so the two frames, the
    spectrum and every diagnostic that reads a mode's $\Phi$ read the same one.
    Before this existed the potential a diagnostic read was `env.phi_a` times
    $T(k)$, a copy of what `coefficient_sets` built --- right while there was
    one potential, and silently the wrong one once a mode's potential is solved.

    `solve_options` reach `radiation_era.solve_mode` --- a control such as
    `anisotropic_stress=False` is measured through this one definition rather
    than through a copy of it --- and are refused where nothing is solved.

    Every caller reaches the $\eta$ grid through here, so this is where the grid
    is checked against the $k$ it is being used at --- finding **T-34**.
    """
    env.check_k(k_com)
    eta, eta_star, bg = env.eta, env.eta_star, env.background
    k = float(k_com)
    if solve_options and not solves_potential(env):
        raise ValueError(f"{sorted(solve_options)} configure the solved potential, "
                         "and this environment carries the released one")
    eta_couple = min(float(bg.eta_0), TIGHT_COUPLING_FACTOR * eta_star)
    # Imported at call time: `pipeline` imports this module.
    from functions.spectra.pipeline import (
        TAU_CONTINUATION, _continue_by_free_streaming)

    _check_a5_reading(env)
    if env.transition == "a5":
        return _transition_history(k, env, **solve_options)
    if solves_potential(env):
        # **sec:a3-construction.** The potential, the CDM, the baryons and the
        # photons are one integration from eta_i; the pair the slots read is
        # that integration's to eta_* and continues beside the hierarchy to
        # eta_couple, as at step 1. No (J.5): the solve carries its own transfer.
        mode = solve_mode(k, bg, eta, eta_i=env.eta_i, eta_star=float(eta_star),
                          eta_couple=eta_couple, phi_i=SOLVED_PHI_I,
                          omega_b_h2=env.omega_b_h2, **solve_options)
        delta_t, tau_1 = mode.delta_t, mode.tau_1
        if TAU_CONTINUATION == "free_stream":
            delta_t, tau_1 = _continue_by_free_streaming(
                k, eta, eta_couple, delta_t, tau_1)
        # The CDM frame is the CDM's own velocity from the same solve, with
        # v' from its defining condition, never from a spline of v.
        shift = FrameShift(
            eta=eta, v=mode.v_c,
            v_prime=-env.conformal_hubble * mode.v_c - k * mode.phi_a,
            k_com=k, conformal_H=env.conformal_hubble, target="cdm")
        return ModeHistory(
            phi_a=mode.phi_a, phi_h=mode.phi_h, phi_a_prime=mode.phi_a_prime,
            phi_h_prime=mode.phi_h_prime, delta_t=delta_t, tau_1=tau_1,
            shift=shift, solved=mode)

    # **T(k) enters here, before the acoustic integration --- finding T-37.**
    # Not afterwards, and not folded into the primordial power: Phi *drives* the
    # oscillation, so a suppression applied to the output would damp the
    # amplitude while leaving the driving un-suppressed. T is independent of
    # eta, so scaling Phi and Phi' by the same number is exact rather than an
    # approximation to a time-dependent transfer.
    t_k = env.transfer_at(k_com)
    phi_a, phi_h = env.phi_a * t_k, env.phi_h * t_k
    phi_a_prime, phi_h_prime = env.phi_a_prime * t_k, env.phi_h_prime * t_k

    inside = eta <= eta_couple

    if env.acoustic_start in ("derived", "radiation era"):
        # **T-51/S40: the start is k's, not z_max's, and so is the grid.**
        # T(k) still multiplies Phi *before* the integration (finding T-37) ---
        # it is independent of eta, so scaling the mode's own potentials by the
        # same number is exact. Under "radiation era" every mode starts at the
        # one eta_i, on the adiabatic growing mode (sec:a3-construction), so no
        # mode starts after its potential has begun to decay (T-192).
        one_start = env.acoustic_start == "radiation era"
        start = (env.eta_i if one_start
                 else acoustic_start_eta(float(k_com), env.eta_rs, env.r_s_table))
        mode_eta = np.linspace(
            start, eta_couple, required_acoustic_points(float(k_com), eta_couple - start))
        mode_a, mode_h = potentials(bg, mode_eta, constant_below=env.md_reference)
        initial = (adiabatic_growing_mode(
            float(k_com), start, float(mode_a[0] * t_k),
            radiation_era=float(bg.omega_r) > 0.0) if one_start else None)
        acoustic = solve_acoustic(
            float(k_com), mode_eta, background=bg,
            phi_a=mode_a * t_k, phi_h=mode_h * t_k,
            omega_b_h2=env.omega_b_h2, expansion_coupling=False, initial=initial)
        # `np.interp` holds the end value past `eta_couple`, which **is** the
        # freeze the tight-coupling window calls for.
        delta_t = np.interp(eta, mode_eta, acoustic.delta_T)
        tau_1 = np.interp(eta, mode_eta, acoustic.tau_1)
        # **The continuation past the window is ONE definition, in
        # `pipeline`.** It was two: this block and `pipeline`'s were the same
        # four lines written twice, and on 2026-10-25 the control for T-145
        # was added to one of them --- so the two-frame path, which is what
        # every instrument this week uses, silently kept freezing while the
        # knob read `free_stream`. That is T-125's shape a third time, and a
        # second copy of a physics choice is how it keeps happening.
        if TAU_CONTINUATION == "free_stream":
            delta_t, tau_1 = _continue_by_free_streaming(
                float(k_com), eta, eta_couple, delta_t, tau_1)
    else:
        acoustic = solve_acoustic(
            float(k_com), eta[inside], background=bg,
            phi_a=phi_a[inside], phi_h=phi_h[inside],
            omega_b_h2=env.omega_b_h2, expansion_coupling=False)

        def freeze(values: np.ndarray) -> np.ndarray:
            out = np.empty_like(eta)
            out[inside], out[~inside] = values, values[-1]
            return out

        delta_t, tau_1 = freeze(acoustic.delta_T), freeze(acoustic.tau_1)
    return ModeHistory(
        phi_a=phi_a, phi_h=phi_h, phi_a_prime=phi_a_prime, phi_h_prime=phi_h_prime,
        delta_t=delta_t, tau_1=tau_1,
        shift=cdm_frame_shift(eta, phi_a, float(k_com), background=bg))


def start_readings(k: float, env: TwoFrameEnvironment, eta_i: float | None = None):
    r"""The released route's start for one mode, read at `eta_i` (G-40a, G-40c).

    The solve's own start (`transition.start_readings`) with the environment's
    recombination, baryons and closure, so it is the start `mode_history` integrates from.
    """
    if not solves_potential(env) or env.transition != "a5":
        raise ValueError("the start's readings are the released route's (A-5, the solved potential)")
    kappa_prime_at, _ = _kappa_prime_at(env, READ_END)
    return transition_start_readings(
        k, env.background, eta_i=float(env.eta_i if eta_i is None else eta_i),
        kappa_prime_at=kappa_prime_at, phi_i=SOLVED_PHI_I, omega_b_h2=env.omega_b_h2,
        f_2=env.f_2, nu_ell_max=env.nu_ell_max, neutrinos=env.neutrinos)


def _kappa_prime_at(env: TwoFrameEnvironment, read_end: float = READ_END):
    r"""The environment's $\kappa'(a)$, built once per recombination history, and the read end.

    The read end is where $1-W$ first falls to `read_end` on the history's own
    grid, interpolated in $\ln(1-W)$ against $\ln a$ between the two points
    that bracket it, so it is a property of the history and not of a grid.
    """
    held = _KAPPA_PRIME_AT.get(id(env.recombination))
    if held is None or held[0] is not env.recombination:
        held = (env.recombination, env.recombination.kappa_prime_at())
        if len(_KAPPA_PRIME_AT) > 8:
            _KAPPA_PRIME_AT.clear()
        _KAPPA_PRIME_AT[id(env.recombination)] = held
    return held[1], read_end_scale_factor(
        env.recombination.opacity,
        np.asarray(env.background.a_of_eta(env.recombination.eta)), read_end)


_KAPPA_PRIME_AT: dict = {}


def _transition_arguments(env: TwoFrameEnvironment, options: dict) -> tuple[dict, float]:
    """The transition solve's arguments from the environment, and the read end.

    One construction for `_transition_history` and `solved_mode`, so a mode read off the
    environment's grid is the same solve. `options` reach the solve; two are the
    environment's: `read_end` ((l) moves it: 1e-4 registered, 1e-5 its convergence) and
    `eta_i` (G-39 starts the same mode earlier; the grid is unchanged).
    """
    options = dict(options)
    kappa_prime_at, a_read_end = _kappa_prime_at(env, options.pop("read_end", READ_END))
    common = dict(eta_i=float(options.pop("eta_i", env.eta_i)), eta_star=float(env.eta_star),
                  kappa_prime_at=kappa_prime_at, a_read_end=a_read_end,
                  omega_b_h2=env.omega_b_h2, f_2=env.f_2, **options)
    if solves_potential(env):
        common.update(phi_i=SOLVED_PHI_I, neutrinos=env.neutrinos, nu_ell_max=env.nu_ell_max)
    elif common["eta_i"] != float(env.eta_i):
        raise ValueError("an earlier start is the solved potential's (G-39): the handed "
                         "potential's photons start where its history does")
    return common, a_read_end


def solved_mode(k: float, env: TwoFrameEnvironment, eta: np.ndarray, **options):
    r"""The released route's solve for one mode, read on `eta` instead of the environment's grid.

    The environment's grid begins after equality; the start's gates read the mode in the
    radiation era (G-40b at $3a_i$, G-41 at $30a_{\rm eq}$), so they read it here, from the
    one construction `mode_history` integrates.
    """
    if not solves_potential(env) or env.transition != "a5":
        raise ValueError("a mode off the grid is the released route's (A-5, the solved potential)")
    common, _ = _transition_arguments(env, options)
    return solve_transition(k, env.background, np.asarray(eta, dtype=float), **common)


def _transition_history(k: float, env: TwoFrameEnvironment, **options) -> ModeHistory:
    r"""**A-5** (`sec:a5-construction`): one mode with the photons carried through the transition.

    On a background with radiation the potential is solved with the matter
    and the photons, as under `"held"`, now with the photons' slip and
    quadrupole in the constraints. Where $\Omega_r=0$, or where the released
    potential is asked for, it is kept bit for bit, the restated (g2), and
    handed to the photons and baryons, which feel it and do not source it; the
    photons start on the predecessor's adiabatic mode. Either way the slots read the photons
    until $1-W\le10^{-4}$ (`transition.READ_END`) and nothing after: the
    hierarchy is not held, and past the read end the photons supply no source.
    """
    eta, bg = env.eta, env.background
    common, a_read_end = _transition_arguments(env, options)
    if solves_potential(env):
        mode = solve_transition(k, bg, eta, **common)
        phi_a, phi_h = mode.phi_a, mode.phi_h
        phi_a_prime, phi_h_prime = mode.phi_a_prime, mode.phi_h_prime
        shift = FrameShift(
            eta=eta, v=mode.v_c,
            v_prime=-env.conformal_hubble * mode.v_c - k * mode.phi_a,
            k_com=k, conformal_H=env.conformal_hubble, target="cdm")
    else:
        # The released potential, as the predecessor's path builds it: T(k)
        # before the integration (T-37), constant below the history (T-51).
        t_k = env.transfer_at(k)
        phi_a, phi_h = env.phi_a * t_k, env.phi_h * t_k
        phi_a_prime, phi_h_prime = env.phi_a_prime * t_k, env.phi_h_prime * t_k
        handed = _released_potential(bg, env, t_k)
        # The photons start where the predecessor's pair does: on the
        # radiation-era adiabatic mode wherever the background has radiation,
        # so that A-5 changes the photons' passage through the transition and
        # nothing before it (finding T-213).
        start = adiabatic_growing_mode(k, env.eta_i, float(handed(env.eta_i, "eta")[0]),
                                       radiation_era=float(bg.omega_r) > 0.0)
        mode = solve_transition(k, bg, eta, potential=handed,
                                initial=(-start[0], start[1]), **common)
        shift = cdm_frame_shift(eta, phi_a, k, background=bg)
    read = np.asarray(env.a, dtype=float) <= a_read_end * (1.0 + 1e-14)

    def until_read_end(values):
        return np.where(read, np.nan_to_num(values), 0.0)

    photons_in_doppler = A5_READING.get("doppler", "baryons") == "photons"
    return ModeHistory(
        phi_a=phi_a, phi_h=phi_h, phi_a_prime=phi_a_prime, phi_h_prime=phi_h_prime,
        delta_t=until_read_end(mode.delta_t), tau_1=until_read_end(mode.tau_1),
        shift=shift, solved=mode,
        # The record's second step reads the photons' dipole where the pair
        # did; the coefficients then take (152)'s tau_1' for the Thomson
        # term's derivative, which the three slots do not read.
        v_b=None if photons_in_doppler else mode.v_b,
        v_b_prime=None if photons_in_doppler else mode.v_b_prime,
        photon_quadrupole=(None if A5_READING.get("quadrupole", True) is False
                           else until_read_end(mode.photon_quadrupole)))


def _released_potential(bg, env: TwoFrameEnvironment, t_k: float):
    r"""The released $(\Phi_A,\Phi_H')$ times $T(k)$ as a function of $a$, from $\eta_i$ to $\eta_0$.

    `potentials` with `constant_below` at the history's start, exactly as the
    predecessor's pair is driven, splined in $\eta$ on a grid from the start.
    """
    grid = np.concatenate((np.geomspace(env.eta_i, float(env.recombination.eta[0]), 400)[:-1],
                           np.linspace(float(env.recombination.eta[0]), float(bg.eta_0), 4000)))
    phi_a, phi_h = potentials(bg, grid, constant_below=env.md_reference)
    spline_a = CubicSpline(grid, phi_a * t_k)
    slope_h = CubicSpline(grid, phi_h * t_k).derivative()

    def handed(x, variable="a"):
        at_eta = x if variable == "eta" else bg.eta_of_a(x)
        if isinstance(at_eta, float) or np.ndim(at_eta) == 0:
            e = float(at_eta)
            return float(spline_a(e)), float(slope_h(e))
        return spline_a(at_eta), slope_h(at_eta)

    return handed


def diffusion_factor(k_com: float, env: TwoFrameEnvironment) -> float:
    r"""The factor on the two scattering slots: $e^{-(k/k_D)^2}$ under `"held"`, 1 under A-5.

    Under A-5 the hierarchy diffuses the photons itself, and a factor on top
    would count the diffusion twice (`sec:a5-construction`); the factor
    survives only in the predecessor and in criterion 5b's routes.
    """
    _check_a5_reading(env)
    if env.transition == "a5":
        return 1.0
    if A5_READING.get("factor", True) is False:
        return 1.0
    return float(np.exp(-((float(k_com) / env.damping_k) ** 2)))


def coefficient_sets(
    k_com: float, env: TwoFrameEnvironment, *, source: str,
    history: ModeHistory | None = None,
) -> tuple[CoefficientSet, CoefficientSet]:
    r"""`(newtonian, cdm)` at one $k$, from one `mode_history`.

    **`source` is named at every call**, because the two choices are two
    different physical statements and neither may be picked up by default:
    `"paper 1"` is Paper 1's eq:B, which the frame-invariant line of sight is
    built from; `"as built"` is the antecedent's matching, which (102) and
    every instrument that measures (102) are built on. It is applied where
    the sets are built, and the sets carry it from there.

    **Both frames are built from one integration**, which is the point: the
    frames differ by the frame, not by the dynamics, so a difference between
    them that came from two separate integrations would be a difference between
    two integrations. A caller that already holds the mode's `history` passes
    it, and the mode is not integrated twice.
    """
    h = mode_history(k_com, env) if history is None else history
    eta = env.eta
    shared = dict(
        delta_t=h.delta_t, phi_a=h.phi_a, phi_a_prime=h.phi_a_prime,
        phi_h_prime=h.phi_h_prime, tau_1=h.tau_1, kappa_prime=env.kappa_prime,
        kappa_double_prime=env.kappa_second, conformal_hubble=env.conformal_hubble,
        r_baryon=env.r_baryon, r_baryon_prime=env.r_baryon_prime,
        v_b=h.v_b, v_b_prime=h.v_b_prime)

    with rank_one_source(source):
        newtonian = newtonian_set(eta, float(k_com), **shared)
        cdm = cdm_set(
            eta, float(k_com), phi_h=h.phi_h,
            conformal_hubble_prime=env.conformal_hubble_prime, scale_factor=env.a,
            rho=env.rho, pressure=env.pressure, v=h.shift.v, v_prime=h.shift.v_prime,
            eta_star=env.eta_star, **shared)
    if h.photon_quadrupole is not None:
        # The in-scattered quadrupole, fbar_2 tau_2: one array, both frames.
        quadrupole = (1.0 - env.f_2) * np.asarray(h.photon_quadrupole, dtype=float)
        newtonian = replace(newtonian, quadrupole=quadrupole)
        cdm = replace(cdm, quadrupole=quadrupole)
    return newtonian, cdm


#: Which coefficients each rank keeps. Everything else is zeroed, so the three
#: evaluations are the *same* call to (102) with a mask, not three formulas.
_RANK_KEEPS = {0: ("c0",), 1: ("c1",), 2: ("c2",)}


#: **The B-slot repair --- finding T-88. `False` is the released behaviour.**
#:
#: With this on, `transfer_by_rank` gives $C_1$'s gravitational half the weight
#: $W=e^{-\kappa}$, gives its Thomson half $g=\mathcal V$ **carrying
#: $\hat v_B + C_2$ together** (T-82's boost-invariant pair, which the first
#: attempt separated and which is why that attempt failed), and supplies the
#: $+k\int W M j_\ell'$ bulk slot (102) has no counterpart for.
#:
#: **T-88 IS WITHDRAWN AND SO IS ITS RESULT.** This docstring read, until
#: 2026-10-21, that the flag *"closes the frame gap by up to four orders at
#: $\ell\ge50$ for $k\lesssim60$"*. **That number is void**: `slot_weight_split`
#: applied $\mathcal V\,C_1^{\rm thom}$ where (102) applies $W\,C_1^{\rm thom}$,
#: and since $W\kappa'=\mathcal V$ is an *identity* that is a spurious factor of
#: $\kappa'$, measured at **320--682** (**T-93**). The peak shift T-92 reported
#: with it went too. The withdrawal was recorded in the supplement within hours
#: and **not here**, so a reader of this module alone got the pre-withdrawal
#: reading for a day --- finding **T-103**'s class, and **S46**'s reason for
#: requiring that a withdrawal reach the public artefacts in the same commit.
#:
#: **It stays a control and not a default**, now for a structural reason rather
#: than a measured one: **T-101** shows every one of this file's controls
#: redistributes weights while leaving $\kappa'$ inside $C_1$ and leaving the
#: differentiation of $C_1$ in place, so none can be clean by `c7`'s grade.
#: The target assembly is the $W$-form --- decision **S48** --- which has no
#: coefficients to carry $\kappa'$ at all. Weight defaults still follow
#: **S43**: a default that encodes an approximation is named at every call site.
B_SLOT_REPAIR: bool = False

#: **The bulk-source lattice, reachable from the spectrum --- W1, 2026-10-23.**
#:
#: `integral_solution` carries seven boolean controls. `transfer_by_rank` could
#: reach **one** combination of them --- `B_SLOT_REPAIR`'s --- so every other
#: point of that lattice had been scored on fixtures and on coefficients and
#: **never on $C_\ell$**, which is the only place **M16** permits a verdict.
#: That is also why the lattice was previously scored against the frame gap:
#: it was the only spectrum-level number available, and it is **M14**-blind to
#: any defect the two frames share.
#:
#: Released as an **empty dict**, merged last into the call, so the released
#: path is unchanged and `make_manifests --check` sees no movement. A
#: diagnostic sets it, measures, and restores it in a `finally`.
#:
#: The keys are `integral_solution`'s own parameter names; anything else is a
#: `TypeError` there rather than a silent no-op, which is the right failure.
BULK_SOURCE_CONTROLS: dict[str, bool] = {}


def bulk_source_primitives(k_com, env, coefficients, history=None) -> dict:
    r"""The four arrays `integral_solution`'s bulk-source controls require.

    **Extracted 2026-10-25, finding T-131.** Every one of the seven controls
    raises without these, and they were built inline in `transfer_by_rank`
    alone. A diagnostic that calls `integral_solution` **directly** --- D30,
    F10 and D32 all do, because they need `eta_slices`, which the spectrum
    path does not carry --- therefore set `BULK_SOURCE_CONTROLS`, saw it
    ignored, and measured the released configuration under another name.

    D32 did exactly that and would have reported P1-T's discriminator
    **refuted** on three no-op columns. It was caught because the quadrature
    gate came back *bit-identical* across configurations that should have
    moved it, which is the only signature a silent no-op leaves. **That is
    T-125 a second time**, in a different place, which is why the repair is
    one definition both callers share rather than a second copy of the block.

    $-C_1=(\delta T+\Phi_A)+\kappa'\hat v_B$ with $\hat v_B=v_B/k$, and `v_b`
    is the **un-reduced** $v_B$ (T-66). The derivative is taken from (107),
    $-C_1'=(\kappa'\hat v_B)'+(a\mathcal B_1)'/k$, and **never** by
    differentiating a stored amplitude --- finding T-23.
    """
    # Under the solved potential the ISW content is the mode's own $\Phi'$, read
    # from its history; `env.phi_*` is the released potential (T-125's class
    # otherwise: a control reading the potential the spectrum does not use).
    _solved = None
    if solves_potential(env):
        _solved = mode_history(k_com, env) if history is None else history
    kp = np.asarray(env.kappa_prime, dtype=float)
    v_b = np.asarray(coefficients.v_b, dtype=float)
    a_b1_prime = np.asarray(coefficients.a_b1_prime, dtype=float)
    return dict(
        opacity=env.opacity,
        c1_thomson=-(kp * v_b / float(k_com)),
        c1_thomson_prime=np.asarray(coefficients.c1_prime, dtype=float)
        + a_b1_prime / float(k_com),
        c1_thomson_kappa=kp,
        # **The ISW content of $C_1'$, supplied for the first time.**
        # `c1_prime_isw` has had **no supplier anywhere in the tree** since it
        # was added, so `w_half_is_isw_only` has been moving an array of
        # zeros -- the T-125 class, in a control that reads as live.
        #
        # Sign verified against the driving knob rather than asserted:
        # differencing `c1_prime` at `PHI_PRIME_DRIVING_LAMBDA` 1 and 0 on
        # LambdaCDM gives $-(\Phi_A'-\Phi_H')$ to 2.8%, which is the same ~3%
        # quadrature residual the frame-closure test shows, not a sign
        # ambiguity. On Einstein-de Sitter both sides are identically zero
        # (Appendix G), so EdS cannot settle the sign and LambdaCDM was used.
        #
        # **Scale, so no caller mistakes this for a large handle:** this term
        # is $8.9\times10^{-5}$ of $C_1'$. T-121 measured the same fact from
        # the other side --- $\kappa''\tilde v_B$ is 99.8% of $|C_1'|$ --- so
        # a control that moves only this moves one part in eleven thousand.
        #
        # $T(k)$ is applied here as `coefficient_sets` applies it to every
        # potential it builds from (T-37); without it this array is the
        # $k\to0$ potential at every $k$ while the rest of $C_1'$ is not.
        c1_prime_isw=(
            -(np.asarray(_solved.phi_a_prime) - np.asarray(_solved.phi_h_prime))
            if _solved is not None else
            -env.transfer_at(k_com)
            * (np.asarray(env.phi_a_prime, dtype=float)
               - np.asarray(env.phi_h_prime, dtype=float))),
    )


def covariant_coefficient_sets(
    k_com: float, env: TwoFrameEnvironment
) -> tuple[CoefficientSet, CoefficientSet]:
    r"""`(newtonian, cdm)` with Paper 1's source signs.

    The coefficients the frame-invariant line of sight is built from: the
    rank-one gravitational source against the Thomson term as Paper 1's eq:B
    carries it, and $a\mathcal B_0$ in $C_0$ with it. The covariant figures and
    diagnostics call this, so their source is stated once, in its name.
    """
    return coefficient_sets(k_com, env, source="paper 1")


def line_of_sight_inputs(
    k_com: float, coefficients: CoefficientSet, env: TwoFrameEnvironment,
) -> tuple[Sources, float]:
    r"""One frame's `line_of_sight.Sources`, and the diffusion factor at $k$.

    Everything is the set's own: $C_1^{\rm grav}$ and its derivative are
    $p_1a\mathcal B_1/k$ and $p_1(a\mathcal B_1)'/k$ with the derivative from
    (106), never splined (T-23); $C_2$ and its derivatives are the frame's
    closed forms. So the frame test of an assembly built from these is a test
    of the coefficients, and nothing here can make it pass.
    """
    c = coefficients.coefficients
    c1_grav, c1_grav_prime = gravitational_rank_one(coefficients)
    zero = np.zeros_like(env.eta)
    sources = Sources(
        eta=np.asarray(env.eta, dtype=float),
        opacity=np.asarray(env.opacity, dtype=float),
        visibility=np.asarray(env.visibility, dtype=float),
        c0=np.asarray(c.c0, dtype=float),
        c1_grav=c1_grav, c1_grav_prime=c1_grav_prime,
        v_hat_b=np.asarray(coefficients.v_b, dtype=float) / float(k_com),
        c2=np.asarray(c.c2, dtype=float),
        c2_prime=(zero if coefficients.c2_prime is None
                  else np.asarray(coefficients.c2_prime, dtype=float)),
        c2_second=np.asarray(coefficients.c2_second, dtype=float),
        quadrupole=(None if coefficients.quadrupole is None
                    else np.asarray(coefficients.quadrupole, dtype=float)))
    return sources, diffusion_factor(k_com, env)


def transfer_by_rank(
    ells: np.ndarray,
    k_com: float,
    coefficients: CoefficientSet,
    env: TwoFrameEnvironment,
    table: BesselTable,
) -> dict[int, np.ndarray]:
    r"""(102)'s transfer split into its rank-0, rank-1 and rank-2 parts.

    The three **add to the total exactly**, because (102) is linear in the
    $C_A$: the boundary scalar carries $C_2'(\eta_*)-C_1(\eta_*)$, the boundary
    shear carries $C_2(\eta_*)$ and the integrand carries $C_0-C_1'+C_2''$, and
    every one of those is a sum of terms each belonging to one rank. `tests/`
    asserts the sum rather than trusting the reading.

    Returned under keys `0`, `1`, `2` and `-1` for the total.
    """
    diffusion = diffusion_factor(k_com, env)
    # **`eta_floor` is stated here, not defaulted --- finding T-58.**
    # `integral_solution`'s default is (102)'s printed lower limit $\eta_*$,
    # and its docstring says the argument exists *"so the pipeline's
    # long-standing choice of integrating from the start of the recombination
    # history can be measured against the printed one rather than inherited"*.
    # `pipeline.run` and `two_route` both supply it; **this path did not, and
    # so inherited the printed limit by omission** --- T-57's class exactly, a
    # second instance, in the same file, found the same day.
    #
    # The recombination start is the physical limit: the visibility is peaked
    # *at* $\eta_*$ and half its support lies below, so a lower limit of
    # $\eta_*$ discards half the peak. Measured against `two_route`'s
    # (177)--(179) column with the window already matched, the omission alone
    # cost **2.2e-01 at k=1** --- the modes that build the Sachs-Wolfe
    # plateau --- and 8.1e-01 at k=10.
    # `visibility` is supplied beside `weight` because **T-72**'s rank-two
    # by-parts terms carry $\mathcal V$ regardless of which weight the caller
    # chose for the main bracket: they come from differentiating
    # $W=e^{-\kappa}$, not from A-2's choice.
    common = dict(table=table, weight=env.weight, diffusion=diffusion,
                  damping_total=diffusion, eta_star=env.eta_star,
                  eta_floor=float(env.eta[0]),
                  visibility=env.visibility,
                  eta_0=float(env.background.eta_0))
    if B_SLOT_REPAIR or BULK_SOURCE_CONTROLS:
        common.update(bulk_source_primitives(k_com, env, coefficients))
        if B_SLOT_REPAIR:
            common.update(slot_weight_split=True, jprime_bulk_slot=True,
                          thomson_carries_shear=True, boundary_weight_w=False)
    # **The lattice hook --- W1, 2026-10-23.** `integral_solution` carries
    # seven boolean controls and `transfer_by_rank` could reach exactly one
    # combination of them, the one `B_SLOT_REPAIR` names. So the lattice
    # D14 walks on fixtures could not be walked on the *spectrum*, which is
    # the only place **M16** lets a verdict be read. This passes a caller's
    # selection through, and it is **empty in the released path**, so nothing
    # moves until a diagnostic sets it. The primitives above are supplied
    # whenever it is non-empty, because the controls raise without them.
    common.update(BULK_SOURCE_CONTROLS)
    zero = np.zeros_like(env.eta)

    out: dict[int, np.ndarray] = {}
    for rank, keeps in _RANK_KEEPS.items():
        masked = replace(
            coefficients.coefficients,
            **{name: (getattr(coefficients.coefficients, name) if name in keeps
                      else zero) for name in ("c0", "c1", "c2")})
        out[rank] = integral_solution(
            ells, coefficients=masked,
            c1_prime=coefficients.c1_prime if rank == 1 else zero,
            c2_second=coefficients.c2_second if rank == 2 else zero,
            c2_prime_star=coefficients.c2_prime_star if rank == 2 else 0.0,
            c2_prime=coefficients.c2_prime if rank == 2 else None,
            **common).total
    out[-1] = integral_solution(
        ells, coefficients=coefficients.coefficients,
        c1_prime=coefficients.c1_prime, c2_second=coefficients.c2_second,
        c2_prime_star=coefficients.c2_prime_star,
        c2_prime=coefficients.c2_prime, **common).total
    return out


def cl_cross(
    ell: int, k_com: np.ndarray, transfer_a: np.ndarray, transfer_b: np.ndarray,
    power: np.ndarray,
) -> float:
    r"""$C_\ell^{AB}$, the cross-spectrum of two transfer functions.

    Formed by polarisation --- $\tfrac12[C_\ell(A+B)-C_\ell(A)-C_\ell(B)]$ ---
    so that it uses `cl_covariant_route` and nothing else. Writing the bilinear
    form out again here would be a second place for (188)'s $\Delta_\ell/(4\pi)$
    to be misread, and it has been misread once already.
    """
    a, b = np.asarray(transfer_a, dtype=float), np.asarray(transfer_b, dtype=float)
    return 0.5 * (cl_covariant_route(int(ell), k_com, a + b, power)
                  - cl_covariant_route(int(ell), k_com, a, power)
                  - cl_covariant_route(int(ell), k_com, b, power))
