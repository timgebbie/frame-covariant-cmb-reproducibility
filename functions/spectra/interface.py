r"""S24: the released spectrum as two calls, so $A_s$ and $n_s$ cost a quadrature.

    transfer(model, configuration=..., ells=..., k_max=...)  ->  Transfer   once per background
    spectrum(transfer, a_s=..., n_s=...)                      ->  Spectrum   per (A_s, n_s)

`spectrum` costs quadratures, milliseconds (0.64 ms at v1.0.0's scale, 27 ms
over the remapping's 147 temperature samples), and with the lensing potential one
remapping to `REMAPPING_TOP` besides, about two seconds.

**Why two calls (S24, option (a), accepted by the PI on 12 October).** $A_s$ and
$n_s$ enter nowhere in the solve. They appear only in $\mathcal P(k)$, inside
(186)'s last quadrature $C_\ell\propto\int dk\,k^2\mathcal P(k)|T_\ell(k)|^2$, so a
fit that holds the background fixed and moves the primordial parameters needs
the transfer once and the quadrature at every point. Measured at v1.0.0's scale:
23 s against 0.64 ms.

**What every result carries, and why.**

- *A certificate, always* (`Certificate`). T-3: an under-resolved grid returns a
  smooth, plausible spectrum of the wrong shape, and nothing downstream can
  tell. The grids' resolution, the damping left at the grid's edge and the two
  frames' agreement come with every transfer; the truncation sensitivity with
  every spectrum.
- *An envelope, enforced by raising.* The multipoles this release computes and
  compares (2 to 1000: F9 and criterion 5b), the $n_s$ range over which a stored
  transfer was measured sufficient (0.80 to 1.40), a positive finite $A_s$, the
  three backgrounds the release validates (`MODELS`), and a $k$ grid converged
  over the multipoles asked for. A fit proposes outside its box routinely, and
  a forward model that extrapolates quietly turns a prior violation into a
  likelihood feature.
- *The configuration, required at the call and carried in the result*
  (`Configuration` has no defaults; `RELEASED` is the released path). The
  run-time controls of the computation modules are recorded beside it, and the
  diagnostic ones that take the line of sight off the released three slots are
  refused: a control is not evidence (V14).
- *Provenance* (`Provenance`): the digest of the computation package, by the
  stamps' own definition (`functions.provenance`), the git commit where there is
  one, and the digest of the configuration.

**Lensing** (v1.6.0, Step 2). The lensing potential's spectrum scales with $A_s$
as the temperature's does, so the remapping acts after the primordial step and
is never folded into a transfer. Where the transfer carries the lensing
potential, `spectrum` returns three spectra: `unlensed`; `lensed`, the
temperature remapped by the deflection to all orders in its dispersion, the
production route; and `second_order_change`, Eq. (78)'s change, first order in
$C^\psi$. Only the second-order change is quadratic in $A_s$; the lensed
spectrum carries every higher power, which the difference of the two records
(gate (w3)). They are formed here, from one remapping, so they cannot be
recombined wrongly downstream.

**The remapping's inputs.** It reads the temperature and the lensing potential at
every multipole to `REMAPPING_TOP`, 2000, to return $\ell\le1000$: on the bundle's
own spectra, raising the top by half, to 3000, moves the lensed spectrum at
$\ell\le1000$ by $8.2\times10^{-5}$ of $C_\ell$ (gate (v), D52's record at v1.6.0,
against $5\times10^{-4}$), and each run's D52 measures it again. The transfer holds samples (`TEMPERATURE_SAMPLE`,
`LENSING_SAMPLE`); $D_\ell$ and $[L(L+1)]^2C^\psi_L$, both smooth, are splined to
every multipole. The interpolation is measured on the run, not assumed: with
every second sample dropped the change at the outputs must move by no more than
`INTERPOLATION_TOLERANCE` of $C_\ell$, over the $n_s$ envelope
(`Certificate.lensing_interpolation`, at `REFERENCE_A_S`, scaled to the $A_s$
asked for). The temperature above $\ell=1000$ is an
input to the remapping and nothing else: no spectrum is returned there.

**Compare at nine significant figures, never by hash.** The portable manifest
binds across platforms at nine significant figures; a cache key, regression
check or convergence test built on the bytes of these arrays fails on the other
machine.

**$A_s$ is Planck's**: the curvature amplitude at the pivot $0.05\,{\rm Mpc}^{-1}$,
as CAMB and CLASS take it. The transfer's potentials are normalised to $\Phi=1$ in
the matter era as $k\to0$, which is $\tfrac35$ of the curvature perturbation, and
its $k$ is in units of $H_0/c$, so (186)'s $\mathcal P(k)=Ak^{n_s-4}$ carries
$A=2\pi^2(\tfrac35)^2A_s\,k_p^{1-n_s}$ with $k_p=0.05\,{\rm Mpc}^{-1}\times
c/H_0$ (`primordial_amplitude`). Measured on a release-scale PLANCK transfer at
$A_s=2.1\times10^{-9}$: $C_\ell$ within $10^{-3}$ of CAMB's reference spectrum,
`reference/camb-tt-v1.2.0.csv`, at $\ell=2$ to 30, in $\delta T/T$.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import math
import os
import zipfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

from functions.background.flrw import (
    CDM_MODEL,
    LCDM_MODEL,
    LCDM_MODEL_PHOTONS,
    PLANCK_H,
    PLANCK_MODEL,
    PLANCK_MODEL_PHOTONS,
    PLANCK_N_S,
    PLANCK_OMEGA_B_H2,
    Background,
)
from functions.provenance import git_commit, package_digest
from functions.spectra import coefficients as _coefficients
from functions.spectra import decoupling as _decoupling
from functions.spectra import photon_exit as _photon_exit
from functions.spectra import radiation_era as _radiation_era
from functions.spectra import transition as _transition
from functions.spectra import two_frame as _two_frame
from functions.spectra.angular import cl_covariant_route
from functions.spectra.bessel_table import BesselTable
from functions.spectra.integral_solution import required_multipoles
from functions.spectra.lensing import remap
from functions.spectra.line_of_sight import kernel_set, three_slots
from functions.spectra.pipeline import primordial_power, required_k_points
from functions.spectra.transfer import shape_parameter


@dataclass(frozen=True)
class Model:
    """A background the release validates, and the two numbers the solve takes beside it."""

    background: Background
    omega_b_h2: float
    hubble_h: float


#: The backgrounds the release computes and validates, as F9 draws them. Option
#: (a) holds the background fixed, so this is the envelope's box for the solve.
MODELS: dict[str, Model] = {
    "CDM": Model(CDM_MODEL, 0.0224, 0.5),
    "LCDM": Model(LCDM_MODEL, 0.0224, 0.7),
    "PLANCK": Model(PLANCK_MODEL, PLANCK_OMEGA_B_H2, PLANCK_H),
}

#: v1.7.0's backgrounds, the photons alone: the predecessor's routes and the
#: controls (G-38's containment, the first of the two recorded steps). Named
#: apart so nothing that iterates `MODELS` meets them.
PHOTONS_ONLY: dict[str, Model] = {
    "LCDM_PHOTONS": Model(LCDM_MODEL_PHOTONS, 0.0224, 0.7),
    "PLANCK_PHOTONS": Model(PLANCK_MODEL_PHOTONS, PLANCK_OMEGA_B_H2, PLANCK_H),
}


def model_spec(model: str) -> Model:
    """A released background by name, or one of v1.7.0's photons-only controls."""
    if model in MODELS:
        return MODELS[model]
    if model in PHOTONS_ONLY:
        return PHOTONS_ONLY[model]
    raise KeyError(f"no background {model!r}: one of {sorted(MODELS) + sorted(PHOTONS_ONLY)}")


@dataclass(frozen=True)
class Configuration:
    """The approximations a transfer is computed under. No field has a default."""

    f_2: float
    line_of_sight_weight: str
    acoustic_start: str
    potential: str
    transition: str
    #: The neutrinos' hierarchy (v1.8.0): "free", or "fluid" (the recorded first
    #: step), closed at `nu_ell_max`; unread on a background without them.
    neutrinos: str
    nu_ell_max: int


#: The released path, as F9 computes it.
RELEASED = Configuration(f_2=_decoupling.F2_DEFAULT, line_of_sight_weight="printed",
                         acoustic_start="radiation era", potential="solved",
                         transition="a5", neutrinos="free", nu_ell_max=32)

#: The multipoles this release computes and compares: F9's range, criterion 5b's.
ELL_RANGE = (2, 1000)
#: The remapping's inputs, the temperature's multipoles and the lensing
#: potential's, where a transfer carries lensing: what lensing to $\ell=1000$
#: reads, with room for gate (v) to raise the top by half.
LENSING_L_RANGE = (2, 3000)
#: The production remapping reads its inputs at every multipole to here.
REMAPPING_TOP = 2000
#: The samples a lensing transfer holds, splined to every multipole. On the
#: bundle's own spectra the measure, every second sample dropped, moves the change
#: at $\ell\le1000$ by $3.6\times10^{-5}$ of $C_\ell$ (D52's record at v1.6.0,
#: `Certificate.lensing_interpolation`), and every run measures it again.
_LOW = (2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 17, 20, 24, 28, 33)
TEMPERATURE_SAMPLE = np.array(_LOW + tuple(range(40, REMAPPING_TOP, 15)) + (REMAPPING_TOP,))
LENSING_SAMPLE = np.array(_LOW + tuple(range(40, REMAPPING_TOP, 25)) + (REMAPPING_TOP,))
#: The interpolation's measure allowed, as a fraction of $C_\ell$. The measure is
#: the change with every second sample dropped, which overstates the error of the
#: full sampling, since dropping half the samples is the coarser of the two.
INTERPOLATION_TOLERANCE = 2e-4
#: The $A_s$ the interpolation is measured at, Planck's near enough. The error is
#: the lensing's, whose share of $C_\ell$ is linear in $A_s$, so `spectrum` scales
#: the measure by $A_s$ over this before it compares.
REFERENCE_A_S = 2.1e-9
#: The lensing kernel weights the observer's end, $1/\chi$, where $x=k\chi$ is
#: small and the temperature's table, 12 points per period, is good to only
#: $10^{-3}$ for $j_2$; four times finer is good to $10^{-5}$ there.
LENSING_POINTS_PER_PERIOD = 48
#: Where a stored transfer was measured sufficient for the primordial step.
N_S_RANGE = (0.80, 1.40)
#: The k grid starts where F9's does and is linear to `k_max`, its spacing
#: derived (T-56): a logarithmic grid aliases the integrand however dense.
K_MIN = 0.05
#: Convergence in k is measured on the output: drop this top fraction of the
#: grid and the spectrum must move by no more than the tolerance (T-16).
TRUNCATION_DROP = 0.1
TRUNCATION_TOLERANCE = 1e-3
#: Modes between checkpoint writes.
CHECKPOINT_EVERY = 50
#: Planck's pivot for $A_s$ and $n_s$, in Mpc$^{-1}$.
PIVOT_MPC = 0.05
#: The matter era's $\Phi$ per unit curvature perturbation, $k\to0$: what the
#: transfer's normalisation, $\Phi=1$ there, is in units of $A_s$'s variable.
PHI_PER_CURVATURE = 3.0 / 5.0

#: Run-time controls of the computation modules. Each moves the numbers, so each
#: is recorded with every transfer and enters its configuration digest.
_RECORDED = (
    (_coefficients, ("MONOPOLE_ROW", "RANK_ONE_SOURCE", "DIPOLE_NORMALISATION",
                     "A_B1_PRIME_EXPANSION_TERMS", "PHI_PRIME_DRIVING_LAMBDA",
                     "KAPPA_SECOND_LAMBDA")),
    (_decoupling, ("Y_P", "RECOMBINATION_H")),
    (_transition, ("SWITCH", "READ_END", "STIFF_RATIO")),
    (_radiation_era, ("STEP_TWO_ELL_MAX",)),
    (_photon_exit, ("PHOTON_EXIT_FRACTION", "EXIT_TOLERANCE", "SAMPLES_PER_PERIOD")),
)
#: Diagnostic controls, refused away from their released values: each takes the
#: line of sight off the released three slots.
_REFUSED = (("B_SLOT_REPAIR", False), ("BULK_SOURCE_CONTROLS", {}), ("A5_READING", {}))


@dataclass(frozen=True)
class Certificate:
    """What the grids resolved, measured on the run itself (T-3, T-56)."""

    ell_min: int
    ell_max: int
    k_min: float
    k_max: float
    n_k: int
    #: Samples per period $\pi/r_\theta$ of $j_\ell(kr_\theta)^2$ along $k$ (T-56).
    k_samples_per_period: float
    #: Samples per period $\pi/k_{\max}$ of $j_\ell(k(\eta_0-\eta))$ along $\eta$ (T-3).
    eta_samples_per_period: float
    #: $\exp[-(k_{\max}/k_D)^2]$: the envelope's estimate of the diffusion damping
    #: the hierarchy has done by the grid's top, so of how little the modes past it
    #: would add. An estimate for the certificate; this code applies it nowhere.
    damping_at_k_max: float
    #: $\max|T^{\rm N}-T^{\rm CDM}|/\max|T^{\rm N}|$: both frames from one solve,
    #: which for $\ell\ge2$ agree, so this is the assembly's own falsifier.
    frame_difference: float
    #: The remapping's sensitivity to its inputs' sampling: with every second
    #: sample of both dropped, the worst change at the outputs, as a fraction of
    #: $C_\ell$, over the $n_s$ envelope at `REFERENCE_A_S`. `None` where the
    #: transfer carries no lensing inputs to `REMAPPING_TOP`.
    lensing_interpolation: float | None = None
    #: $\max_k|E(\eta_*)|$: the energy constraint, never integrated, at last scattering
    #: on every mode, as a fraction of its terms (gate (m), G-42). `None` where no
    #: mode reports one.
    energy_constraint: float | None = None


@dataclass(frozen=True)
class Provenance:
    """What produced a result: the code, the commit, the configuration."""

    code: str
    commit: str | None
    configuration: str
    controls: dict


@dataclass(frozen=True, eq=False)
class Transfer:
    """$T_\\ell(k)$ for one background under one configuration. Arrays are read-only.

    `values` is the Newtonian frame's; the CDM frame's agrees with it to
    `certificate.frame_difference`.
    """

    model: str
    configuration: Configuration
    ell: np.ndarray
    k: np.ndarray
    values: np.ndarray
    certificate: Certificate
    provenance: Provenance
    #: The lensing potential's transfer $T^\psi_L(k)$ at `lensing_ell`, from the
    #: same modes' $\Phi_A-\Phi_H$, where `transfer` was asked for it.
    lensing_ell: np.ndarray | None = None
    lensing: np.ndarray | None = None
    #: Where `transfer` was asked for them, the two halves of `lensing` at the same
    #: samples: from $\Phi_A$ alone and from $-\Phi_H$ alone, which sum to it.
    lensing_halves: tuple[np.ndarray, np.ndarray] | None = None
    #: The CDM frame's $T_\ell(k)$, which `certificate.frame_difference` measures
    #: against `values`: (s)'s production clause reads the lensed spectrum in both.
    values_cdm: np.ndarray | None = None
    #: Where the halves were asked for, each mode's $\Phi_A$ and $\Phi_H$ today, `(2, n_k)`:
    #: on Einstein--de Sitter, where they are constant, gate (z2) reads the lensing
    #: transfer against $\Phi_A$ times its geometric integral (v1.7.0).
    potentials_today: np.ndarray | None = None


@dataclass(frozen=True, eq=False)
class Spectrum:
    """$C_\\ell$ at one $(A_s, n_s)$, with the transfer's certificate and provenance.

    `ell` is the transfer's multipoles within `ELL_RANGE`; the samples above it
    are the remapping's inputs and are not returned. `lensed` and
    `second_order_change` are `None` for a transfer without the lensing potential.
    """

    ell: np.ndarray
    unlensed: np.ndarray
    lensed: np.ndarray | None
    second_order_change: np.ndarray | None
    a_s: float
    n_s: float
    #: The worst relative change over every computed multipole, the remapping's
    #: inputs included, with the top `TRUNCATION_DROP` of the k grid removed.
    truncation_sensitivity: float
    certificate: Certificate
    provenance: Provenance
    #: $C^\psi_L$ at the transfer's lensing samples and the same $(A_s, n_s)$,
    #: and its truncation sensitivity.
    lensing_ell: np.ndarray | None = None
    lensing_potential: np.ndarray | None = None
    lensing_truncation_sensitivity: float | None = None


def controls() -> dict[str, object]:
    """The recorded run-time controls as they stand, by qualified name."""
    return {f"{module.__name__}.{name}": getattr(module, name)
            for module, names in _RECORDED for name in names}


def primordial_amplitude(a_s: float, n_s: float, hubble_h: float) -> float:
    r"""(186)'s $A$ in $\mathcal P(k)=Ak^{n_s-4}$, from Planck's $A_s$ at the pivot.

    $A=2\pi^2\,(\tfrac35)^2A_s\,k_p^{1-n_s}$, with $k_p$ the pivot in the transfer's
    units, $H_0/c$: $0.05\,{\rm Mpc}^{-1}\times 2997.92458/h\,$Mpc.
    """
    k_pivot = PIVOT_MPC * _two_frame.HUBBLE_RADIUS_MPC / float(hubble_h)
    return 2.0 * math.pi**2 * PHI_PER_CURVATURE**2 * float(a_s) \
        * k_pivot ** (1.0 - float(n_s))


def transfer(model: str, *, configuration: Configuration, ells, k_max: float,
             lensing_ells=None, halves: bool = False,
             checkpoint: str | os.PathLike | None = None, chunks=None) -> Transfer:
    r"""$T_\ell(k)$ on a linear grid to `k_max`, both frames, the Newtonian kept.

    `lensing_ells`, if given, asks also for the lensing potential's transfer,
    Paper 1's (87) with both halves, from each mode's own potentials:
    $T^\psi_L(k)=-\int d\eta\,\frac{\chi_*-\chi}{\chi_*\chi}(\Phi_A-\Phi_H)\,j_L(k\chi)$,
    $\chi=\eta_0-\eta$, between the observer and last scattering. Each mode is
    solved once, so the temperature and the lensing are the same mode's. With
    it, `ells` may run to `LENSING_L_RANGE`: the samples above `ELL_RANGE` are
    the remapping's inputs (`TEMPERATURE_SAMPLE`, `LENSING_SAMPLE`), and where
    both reach `REMAPPING_TOP` the interpolation's effect is measured into the
    certificate.

    `checkpoint`, if given, is a file the modes are saved to every
    `CHECKPOINT_EVERY` and resumed from when the code and the configuration
    match. It is written beside itself and moved into place, and read with the
    file closed before any write: Windows refuses to replace an open file
    (T-220).

    `chunks`, if given, are `transfer_chunk`s of this same computation, which
    together cover every mode: the transfer is assembled from them instead of
    computed, so a long transfer runs on several workers.
    """
    plan = _plan(model, configuration, ells, k_max, lensing_ells, halves)
    blocks = _blocks(plan)
    if chunks is not None:
        computed = np.zeros(plan.k.size, dtype=bool)
        for part in chunks:
            if not isinstance(part, Chunk) or part.key != plan.key:
                raise ValueError("a chunk of a different computation: code, configuration "
                                 "or grid differ")
            if np.any(computed & part.computed):
                raise ValueError("chunks overlap")
            for name, block in blocks.items():
                block[:, part.computed] = part.blocks[name][:, part.computed]
            computed |= part.computed
        if not np.all(computed):
            raise ValueError(f"the chunks leave {int(np.sum(~computed))} modes uncomputed")
    else:
        start = _resume(checkpoint, plan.key, blocks)
        for j in range(start, plan.k.size):
            _mode(plan, j, blocks)
            if checkpoint is not None and ((j + 1) % CHECKPOINT_EVERY == 0
                                           or j + 1 == plan.k.size):
                _save(checkpoint, plan.key, blocks, j + 1)
    return _certified(plan, blocks)


@dataclass(frozen=True, eq=False)
class Chunk:
    """Some modes of one transfer's computation, for `transfer(chunks=...)`."""

    key: str
    blocks: dict
    computed: np.ndarray


def transfer_chunk(model: str, *, configuration: Configuration, ells, k_max: float,
                   lensing_ells=None, halves: bool = False, chunk: int,
                   chunks: int) -> Chunk:
    """Every `chunks`-th mode from `chunk` of the computation `transfer` makes with the same
    arguments; `transfer(..., chunks=[...])` assembles them."""
    if not (0 <= int(chunk) < int(chunks)):
        raise ValueError("chunk must be in range(chunks)")
    plan = _plan(model, configuration, ells, k_max, lensing_ells, halves)
    blocks = _blocks(plan)
    computed = np.zeros(plan.k.size, dtype=bool)
    for j in range(int(chunk), plan.k.size, int(chunks)):
        _mode(plan, j, blocks)
        computed[j] = True
    return Chunk(key=plan.key, blocks=blocks, computed=computed)


@dataclass(frozen=True, eq=False)
class _Plan:
    model: str
    configuration: Configuration
    spec: Model
    ell: np.ndarray
    lens: np.ndarray | None
    k_max: float
    env: object
    k: np.ndarray
    provenance: Provenance
    key: str
    table: object
    lens_table: object
    weight: np.ndarray | None
    halves: bool


def _plan(model, configuration, ells, k_max, lensing_ells, halves=False) -> _Plan:
    if halves and lensing_ells is None:
        raise ValueError("the lensing potential's halves need lensing_ells")
    if model not in MODELS and model not in PHOTONS_ONLY:
        raise ValueError(f"{model!r} is not a background this release validates: "
                         f"{sorted(MODELS)}, or v1.7.0's photons-only {sorted(PHOTONS_ONLY)}")
    if not isinstance(configuration, Configuration):
        raise TypeError("configuration must be a Configuration; RELEASED is the "
                        "released path")
    spec = model_spec(model)
    ell = _ells(ells, ELL_RANGE if lensing_ells is None else LENSING_L_RANGE)
    lens = None if lensing_ells is None else _ells(lensing_ells, LENSING_L_RANGE)
    k_max = float(k_max)
    if not (math.isfinite(k_max) and k_max > K_MIN):
        raise ValueError(f"k_max must be finite and above {K_MIN}")
    for name, released in _REFUSED:
        value = getattr(_two_frame, name)
        if value != released:
            raise RuntimeError(f"two_frame.{name} is {value!r}, not its released "
                               f"{released!r}: a diagnostic control is not a "
                               "configuration")
    recorded = controls()
    env = environment(model, configuration, k_max)
    eta_0 = float(env.background.eta_0)
    k = mode_grid(env, k_max)
    provenance = Provenance(
        code=package_digest(), commit=git_commit(),
        configuration=_digest(_record(model, configuration, ell, k_max, k.size,
                                      recorded, lens)),
        controls=dict(recorded))
    needed = required_multipoles(ell)
    x_max = float(k[-1] * (eta_0 - env.eta[0])) + 20.0
    table = BesselTable.build(ell_max=int(needed.max()), ells=needed, x_max=x_max)
    lens_table = weight = None
    if lens is not None:
        lens_table = BesselTable.build(ell_max=int(lens.max()), ells=lens, x_max=x_max,
                                       points_per_period=LENSING_POINTS_PER_PERIOD)
        weight = lensing_weight(eta_0 - env.eta, eta_0 - float(env.eta_star))
    return _Plan(model=model, configuration=configuration, spec=spec, ell=ell, lens=lens,
                 k_max=k_max, env=env, k=k, provenance=provenance,
                 key=provenance.code + provenance.configuration + ("+halves" if halves else ""),
                 table=table, lens_table=lens_table, weight=weight, halves=bool(halves))


def _blocks(plan: _Plan) -> dict:
    blocks = {"newtonian": np.zeros((plan.ell.size, plan.k.size))}
    blocks["cdm"] = np.zeros_like(blocks["newtonian"])
    blocks["constraints"] = np.full((1, plan.k.size), np.nan)
    if plan.lens is not None:
        blocks["lensing"] = np.zeros((plan.lens.size, plan.k.size))
    if plan.halves:
        blocks["lensing_a"] = np.zeros_like(blocks["lensing"])
        blocks["lensing_h"] = np.zeros_like(blocks["lensing"])
        blocks["potentials"] = np.zeros((2, plan.k.size))
    return blocks


def _mode(plan: _Plan, j: int, blocks: dict) -> None:
    env = plan.env
    eta_0 = float(env.background.eta_0)
    kj = float(plan.k[j])
    kernels = kernel_set(plan.ell, kj, eta=env.eta, eta_0=eta_0, table=plan.table)
    # One solve per mode, shared by the temperature in both frames and the
    # lensing potential, so the two are the same mode's.
    history = _two_frame.mode_history(kj, env)
    for name, coefficients in zip(("newtonian", "cdm"), _two_frame.coefficient_sets(
            kj, env, source="paper 1", history=history)):
        sources, damping = _two_frame.line_of_sight_inputs(kj, coefficients, env)
        blocks[name][:, j] = three_slots(kernels, sources).transfer(damping)
    blocks["constraints"][0, j] = float(getattr(history.solved, "energy_residual_star", np.nan))
    if plan.lens is not None:
        chi = eta_0 - env.eta
        weyl = (history.phi_a - history.phi_h) * plan.weight
        half_a = history.phi_a * plan.weight
        for i, big_l in enumerate(plan.lens):
            bessel = plan.lens_table(int(big_l), kj * chi)
            blocks["lensing"][i, j] = -np.trapezoid(weyl * bessel, env.eta)
            if plan.halves:
                blocks["lensing_a"][i, j] = -np.trapezoid(half_a * bessel, env.eta)
                blocks["lensing_h"][i, j] = blocks["lensing"][i, j] - blocks["lensing_a"][i, j]
        if plan.halves:
            blocks["potentials"][:, j] = (history.phi_a[-1], history.phi_h[-1])


def _certified(plan: _Plan, blocks: dict) -> Transfer:
    env, k, ell, lens = plan.env, plan.k, plan.ell, plan.lens
    r_theta = float(env.background.eta_0) - float(env.eta_star)
    newtonian, cdm = blocks["newtonian"], blocks["cdm"]
    certificate = Certificate(
        ell_min=int(ell[0]), ell_max=int(ell[-1]),
        k_min=float(k[0]), k_max=float(k[-1]), n_k=int(k.size),
        k_samples_per_period=float((np.pi / r_theta) / (k[1] - k[0])),
        eta_samples_per_period=float((np.pi / plan.k_max) / np.max(np.diff(env.eta))),
        damping_at_k_max=float(np.exp(-(plan.k_max / env.damping_k) ** 2)),
        frame_difference=float(np.max(np.abs(newtonian - cdm))
                               / max(float(np.max(np.abs(newtonian))), 1e-300)),
        lensing_interpolation=(
            _interpolation_error(ell, newtonian, k, lens, blocks["lensing"],
                                 plan.spec.hubble_h)
            if lens is not None and _reaches(ell) and _reaches(lens) else None),
        energy_constraint=(float(np.nanmax(np.abs(blocks["constraints"])))
                           if np.any(np.isfinite(blocks["constraints"])) else None),
    )
    return Transfer(model=plan.model, configuration=plan.configuration, ell=_frozen(ell),
                    k=_frozen(k), values=_frozen(newtonian),
                    certificate=certificate, provenance=plan.provenance,
                    lensing_ell=None if lens is None else _frozen(lens),
                    lensing=None if lens is None else _frozen(blocks["lensing"]),
                    lensing_halves=(_frozen(blocks["lensing_a"]), _frozen(blocks["lensing_h"]))
                    if plan.halves else None, values_cdm=_frozen(cdm),
                    potentials_today=_frozen(blocks["potentials"]) if plan.halves else None)


def spectrum(transfer: Transfer, *, a_s: float, n_s: float) -> Spectrum:
    r"""$C_\ell$ in $(\delta T/T)^2$ from a stored transfer at Planck's $(A_s, n_s)$, by (188),
    and, where the transfer carries the lensing potential, the lensed spectrum.

    Raises outside the envelope; where dropping the top `TRUNCATION_DROP` of the
    $k$ grid moves any computed $C_\ell$ by more than `TRUNCATION_TOLERANCE`; and,
    for a lensing transfer, where its samples stop short of `REMAPPING_TOP` or the
    interpolation it was measured to need exceeds `INTERPOLATION_TOLERANCE`.
    """
    a_s, n_s = float(a_s), float(n_s)
    if not (math.isfinite(a_s) and a_s > 0.0):
        raise ValueError(f"A_s must be positive and finite, not {a_s}")
    if not (N_S_RANGE[0] <= n_s <= N_S_RANGE[1]):
        raise ValueError(f"n_s = {n_s} is outside {N_S_RANGE}, where a stored "
                         "transfer was measured sufficient")
    k, values, ell = transfer.k, transfer.values, transfer.ell
    keep = int(round(k.size * (1.0 - TRUNCATION_DROP)))
    if keep < 8:
        raise ValueError("too few k modes to measure convergence on")
    power = primordial_power(k, n_s=n_s, amplitude=primordial_amplitude(
        a_s, n_s, model_spec(transfer.model).hubble_h))
    computed = _quadrature(ell, k, values, power)
    cut = _quadrature(ell, k[:keep], values[:, :keep], power[:keep])
    change = np.abs(cut - computed) / np.maximum(np.abs(computed), 1e-300)
    worst = float(np.max(change))
    if worst > TRUNCATION_TOLERANCE:
        raise ValueError(
            f"the k grid has not converged at l = {ell[change > TRUNCATION_TOLERANCE].tolist()}: "
            f"dropping its top {TRUNCATION_DROP:.0%} moves C_l by up to {worst:.1e}, "
            f"above {TRUNCATION_TOLERANCE:.0e}; compute the transfer to a larger k_max")
    out = ell <= ELL_RANGE[1]
    lensing = sensitivity = lensed = second = None
    if transfer.lensing is not None:
        lensing = _quadrature(transfer.lensing_ell, k, transfer.lensing, power)
        lens_cut = _quadrature(transfer.lensing_ell, k[:keep], transfer.lensing[:, :keep],
                               power[:keep])
        sensitivity = float(np.max(np.abs(lens_cut - lensing)
                                   / np.maximum(np.abs(lensing), 1e-300)))
        measured = transfer.certificate.lensing_interpolation
        if measured is None:
            raise ValueError(
                f"the remapping reads the temperature and the lensing potential at every "
                f"multipole to {REMAPPING_TOP}; this transfer's samples stop at l = "
                f"{int(ell[-1])} and L = {int(transfer.lensing_ell[-1])}")
        interpolation = measured * a_s / REFERENCE_A_S
        if interpolation > INTERPOLATION_TOLERANCE:
            raise ValueError(
                f"the remapping's inputs are sampled too sparsely: with every second sample "
                f"dropped its change moves by {interpolation:.1e} of C_l at this A_s, above "
                f"{INTERPOLATION_TOLERANCE:.0e}; sample as TEMPERATURE_SAMPLE and "
                "LENSING_SAMPLE do, or denser")
        full, full_2 = remap(*_remapping_inputs(ell, computed, transfer.lensing_ell, lensing))
        lensed = _frozen(computed[out] + full[ell[out]])
        second = _frozen(full_2[ell[out]])
        lensing = _frozen(lensing)
    return Spectrum(ell=_frozen(ell[out]), unlensed=_frozen(computed[out]), lensed=lensed,
                    second_order_change=second, a_s=a_s, n_s=n_s,
                    truncation_sensitivity=worst, certificate=transfer.certificate,
                    provenance=transfer.provenance, lensing_ell=transfer.lensing_ell,
                    lensing_potential=lensing, lensing_truncation_sensitivity=sensitivity)


def environment(model: str, configuration: Configuration, k_max: float):
    """The two-frame environment a transfer of `model` under `configuration` is computed in."""
    spec = model_spec(model)
    background = spec.background
    return _two_frame.build_environment(
        k_max, omega_m=background.omega_m, omega_lambda=background.omega_lambda,
        omega_r=background.omega_r, nu_fraction=background.nu_fraction,
        omega_b_h2=spec.omega_b_h2,
        transfer_gamma=shape_parameter(background.omega_m, spec.hubble_h),
        hubble_h=spec.hubble_h, f_2=configuration.f_2,
        line_of_sight_weight=configuration.line_of_sight_weight,
        acoustic_start=configuration.acoustic_start,
        potential=configuration.potential, transition=configuration.transition,
        neutrinos=configuration.neutrinos, nu_ell_max=configuration.nu_ell_max)


def mode_grid(env, k_max: float) -> np.ndarray:
    """The linear grid of modes to `k_max`, dense enough for the acoustic period at last
    scattering."""
    r_theta = float(env.background.eta_0) - float(env.eta_star)
    k = np.linspace(K_MIN, float(k_max), required_k_points(float(k_max), r_theta))
    return k


def _ells(ells, bounds: tuple[int, int] = ELL_RANGE) -> np.ndarray:
    ell = np.asarray(ells)
    if ell.ndim != 1 or ell.size == 0 or not np.issubdtype(ell.dtype, np.integer):
        raise ValueError("ells must be a non-empty one-dimensional array of integers")
    ell = np.unique(ell).astype(int)
    if ell[0] < bounds[0] or ell[-1] > bounds[1]:
        raise ValueError(f"multipoles {bounds[0]} to {bounds[1]} are this "
                         f"release's envelope, not {int(ell[0])} to {int(ell[-1])}")
    return ell


def _record(model: str, configuration: Configuration, ell: np.ndarray,
            k_max: float, n_k: int, recorded: dict, lens=None) -> dict:
    """Everything a transfer's numbers depend on beyond the code itself."""
    spec = model_spec(model)
    return {
        "model": model,
        "background": {name: getattr(spec.background, name, None)
                       for name in ("omega_m", "omega_lambda", "omega_r", "h0")},
        "omega_b_h2": spec.omega_b_h2, "hubble_h": spec.hubble_h,
        "configuration": dataclasses.asdict(configuration),
        "ell": [int(l) for l in ell], "k": [K_MIN, float(k_max), int(n_k)],
        "controls": recorded,
        "lensing_ell": None if lens is None else [int(l) for l in lens],
    }


def _quadrature(ell, k, values, power) -> np.ndarray:
    return np.array([cl_covariant_route(int(l), k, values[i], power)
                     for i, l in enumerate(ell)])


def _digest(record: dict) -> str:
    text = json.dumps(record, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _frozen(array) -> np.ndarray:
    out = np.array(array, copy=True)
    out.setflags(write=False)
    return out


def _resume(checkpoint, key: str, blocks: dict) -> int:
    """Fill every block from a matching checkpoint; return the first mode to compute."""
    if checkpoint is None or not Path(checkpoint).exists():
        return 0
    try:
        with np.load(Path(checkpoint)) as held:
            if str(held["key"]) != key or any(
                    name not in held.files or held[name].shape != block.shape
                    for name, block in blocks.items()):
                return 0
            for name, block in blocks.items():
                block[...] = held[name]
            return int(held["done"])
    except (OSError, ValueError, KeyError, zipfile.BadZipFile):
        return 0          # an unreadable checkpoint is a recompute, not an error


def _save(checkpoint, key: str, blocks: dict, done: int) -> None:
    path = Path(checkpoint)
    partial = path.with_name(path.name + ".partial.npz")
    np.savez(partial, done=done, key=np.array(key), **blocks)
    os.replace(partial, path)


def _reaches(sample: np.ndarray) -> bool:
    """Whether samples cover the remapping's inputs, from 2 to `REMAPPING_TOP`."""
    return int(sample[0]) == LENSING_L_RANGE[0] and int(sample[-1]) >= REMAPPING_TOP


def _remapping_inputs(ell, cl, lens_ell, cl_psi, *, every: int = 1,
                      top: int = REMAPPING_TOP) -> tuple[np.ndarray, np.ndarray]:
    r"""The temperature's and the lensing potential's spectra at every multipole to
    `top`, splined in $D_\ell$ and in $[L(L+1)]^2C^\psi_L$ through every `every`-th
    sample, the first and the last always kept; zero below 2."""
    return (_every_multipole(ell, cl, 1, every, top),
            _every_multipole(lens_ell, cl_psi, 2, every, top))


def _every_multipole(sample, values, power: int, every: int, top: int) -> np.ndarray:
    sample = np.asarray(sample, dtype=float)
    values = np.asarray(values, dtype=float)
    keep = np.zeros(sample.size, dtype=bool)
    keep[::every] = True
    keep[-1] = True
    weight = (sample[keep] * (sample[keep] + 1.0)) ** power
    multipole = np.arange(2, top + 1, dtype=float)
    out = np.zeros(top + 1)
    out[2:] = (CubicSpline(sample[keep], values[keep] * weight)(multipole)
               / (multipole * (multipole + 1.0)) ** power)
    return out


def _interpolation_error(ell, values, k, lens_ell, lensing, hubble_h: float) -> float:
    """With every second sample of both inputs dropped, the worst change in the
    remapping at the outputs, as a fraction of $C_\\ell$, over the $n_s$ envelope."""
    out = ell <= ELL_RANGE[1]
    worst = 0.0
    for n_s in (N_S_RANGE[0], PLANCK_N_S, N_S_RANGE[1]):
        power = primordial_power(k, n_s=n_s, amplitude=primordial_amplitude(
            REFERENCE_A_S, n_s, hubble_h))
        cl = _quadrature(ell, k, values, power)
        cl_psi = _quadrature(lens_ell, k, lensing, power)
        full = remap(*_remapping_inputs(ell, cl, lens_ell, cl_psi))[0]
        half = remap(*_remapping_inputs(ell, cl, lens_ell, cl_psi, every=2))[0]
        worst = max(worst, float(np.max(np.abs(full[ell[out]] - half[ell[out]])
                                        / np.abs(cl[out]))))
    return worst


def lensing_weight(chi: np.ndarray, chi_star: float) -> np.ndarray:
    r"""$(\chi_*-\chi)/(\chi_*\chi)$ between the observer and last scattering, zero
    beyond it and at the observer, where $j_L(k\chi)/\chi\to0$ for $L\ge2$."""
    weight = np.zeros_like(chi)
    inside = (chi > 0.0) & (chi <= chi_star)
    weight[inside] = (chi_star - chi[inside]) / (chi_star * chi[inside])
    return weight
