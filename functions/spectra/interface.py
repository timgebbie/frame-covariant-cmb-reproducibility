r"""S24: the released spectrum as two calls, so $A_s$ and $n_s$ cost a quadrature.

    transfer(model, configuration=..., ells=..., k_max=...)  ->  Transfer   once per background
    spectrum(transfer, a_s=..., n_s=...)                      ->  Spectrum   under a millisecond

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

**The quartic.** v1.6.0 adds lensing, computed from the hierarchy. Lensing makes
the observed $C_\ell$ quadratic in $A_s$, because the lensing potential's spectrum
scales with $A_s$ as the temperature's does, so it acts after the primordial
step and is never folded into a transfer. `spectrum` returns the quadratic
$C_\ell^{(2)}$, the quartic $C_\ell^{(4)}$ and their sum, formed here so the two
cannot be recombined wrongly downstream. Until v1.6.0 computes it, `quartic` is
`None` and `total` is the quadratic alone.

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

from functions.background.flrw import (
    CDM_MODEL,
    LCDM_MODEL,
    PLANCK_H,
    PLANCK_MODEL,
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


@dataclass(frozen=True)
class Configuration:
    """The approximations a transfer is computed under. No field has a default."""

    f_2: float
    line_of_sight_weight: str
    acoustic_start: str
    potential: str
    transition: str


#: The released path, as F9 computes it.
RELEASED = Configuration(f_2=_decoupling.F2_DEFAULT, line_of_sight_weight="printed",
                         acoustic_start="radiation era", potential="solved",
                         transition="a5")

#: The multipoles this release computes and compares: F9's range, criterion 5b's.
ELL_RANGE = (2, 1000)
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
    #: $\exp[-(k_{\max}/k_D)^2]$, the diffusion weight left where the grid stops.
    damping_at_k_max: float
    #: $\max|T^{\rm N}-T^{\rm CDM}|/\max|T^{\rm N}|$: both frames from one solve,
    #: which for $\ell\ge2$ agree, so this is the assembly's own falsifier.
    frame_difference: float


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


@dataclass(frozen=True, eq=False)
class Spectrum:
    """$C_\\ell$ at one $(A_s, n_s)$, with the transfer's certificate and provenance."""

    ell: np.ndarray
    quadratic: np.ndarray
    quartic: np.ndarray | None
    total: np.ndarray
    a_s: float
    n_s: float
    #: The worst relative change over `ell` with the top `TRUNCATION_DROP` of
    #: the k grid removed.
    truncation_sensitivity: float
    certificate: Certificate
    provenance: Provenance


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
             checkpoint: str | os.PathLike | None = None) -> Transfer:
    r"""$T_\ell(k)$ on a linear grid to `k_max`, both frames, the Newtonian kept.

    `checkpoint`, if given, is a file the modes are saved to every
    `CHECKPOINT_EVERY` and resumed from when the code and the configuration
    match. It is written beside itself and moved into place, and read with the
    file closed before any write: Windows refuses to replace an open file
    (T-220).
    """
    if model not in MODELS:
        raise ValueError(f"{model!r} is not a background this release validates: "
                         f"{sorted(MODELS)}")
    if not isinstance(configuration, Configuration):
        raise TypeError("configuration must be a Configuration; RELEASED is the "
                        "released path")
    spec = MODELS[model]
    ell = _ells(ells)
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

    background = spec.background
    env = _two_frame.build_environment(
        k_max, omega_m=background.omega_m, omega_lambda=background.omega_lambda,
        omega_r=background.omega_r, omega_b_h2=spec.omega_b_h2,
        transfer_gamma=shape_parameter(background.omega_m, spec.hubble_h),
        hubble_h=spec.hubble_h, f_2=configuration.f_2,
        line_of_sight_weight=configuration.line_of_sight_weight,
        acoustic_start=configuration.acoustic_start,
        potential=configuration.potential, transition=configuration.transition)
    eta_0 = float(env.background.eta_0)
    r_theta = eta_0 - float(env.eta_star)
    k = np.linspace(K_MIN, k_max, required_k_points(k_max, r_theta))

    provenance = Provenance(
        code=package_digest(), commit=git_commit(),
        configuration=_digest(_record(model, configuration, ell, k_max, k.size,
                                      recorded)),
        controls=dict(recorded))

    needed = required_multipoles(ell)
    table = BesselTable.build(ell_max=int(needed.max()), ells=needed,
                              x_max=float(k[-1] * (eta_0 - env.eta[0])) + 20.0)
    newtonian = np.zeros((ell.size, k.size))
    cdm = np.zeros_like(newtonian)
    key = provenance.code + provenance.configuration
    start = _resume(checkpoint, key, newtonian, cdm)
    for j in range(start, k.size):
        kj = float(k[j])
        kernels = kernel_set(ell, kj, eta=env.eta, eta_0=eta_0, table=table)
        for block, coefficients in zip((newtonian, cdm),
                                       _two_frame.covariant_coefficient_sets(kj, env)):
            sources, damping = _two_frame.line_of_sight_inputs(kj, coefficients, env)
            block[:, j] = three_slots(kernels, sources).transfer(damping)
        if checkpoint is not None and ((j + 1) % CHECKPOINT_EVERY == 0
                                       or j + 1 == k.size):
            _save(checkpoint, key, newtonian, cdm, j + 1)

    certificate = Certificate(
        ell_min=int(ell[0]), ell_max=int(ell[-1]),
        k_min=float(k[0]), k_max=float(k[-1]), n_k=int(k.size),
        k_samples_per_period=float((np.pi / r_theta) / (k[1] - k[0])),
        eta_samples_per_period=float((np.pi / k_max) / np.max(np.diff(env.eta))),
        damping_at_k_max=float(np.exp(-(k_max / env.damping_k) ** 2)),
        frame_difference=float(np.max(np.abs(newtonian - cdm))
                               / max(float(np.max(np.abs(newtonian))), 1e-300)),
    )
    return Transfer(model=model, configuration=configuration, ell=_frozen(ell),
                    k=_frozen(k), values=_frozen(newtonian),
                    certificate=certificate, provenance=provenance)


def spectrum(transfer: Transfer, *, a_s: float, n_s: float) -> Spectrum:
    r"""$C_\ell$ in $(\delta T/T)^2$ from a stored transfer at Planck's $(A_s, n_s)$, by (188).

    Raises outside the envelope, and where dropping the top `TRUNCATION_DROP`
    of the $k$ grid moves any $C_\ell$ by more than `TRUNCATION_TOLERANCE`.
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
        a_s, n_s, MODELS[transfer.model].hubble_h))
    quadratic = _quadrature(ell, k, values, power)
    cut = _quadrature(ell, k[:keep], values[:, :keep], power[:keep])
    change = np.abs(cut - quadratic) / np.maximum(np.abs(quadratic), 1e-300)
    worst = float(np.max(change))
    if worst > TRUNCATION_TOLERANCE:
        raise ValueError(
            f"the k grid has not converged at l = {ell[change > TRUNCATION_TOLERANCE].tolist()}: "
            f"dropping its top {TRUNCATION_DROP:.0%} moves C_l by up to {worst:.1e}, "
            f"above {TRUNCATION_TOLERANCE:.0e}; compute the transfer to a larger k_max")
    quadratic = _frozen(quadratic)
    return Spectrum(ell=ell, quadratic=quadratic, quartic=None, total=quadratic,
                    a_s=a_s, n_s=n_s, truncation_sensitivity=worst,
                    certificate=transfer.certificate, provenance=transfer.provenance)


def _ells(ells) -> np.ndarray:
    ell = np.asarray(ells)
    if ell.ndim != 1 or ell.size == 0 or not np.issubdtype(ell.dtype, np.integer):
        raise ValueError("ells must be a non-empty one-dimensional array of integers")
    ell = np.unique(ell).astype(int)
    if ell[0] < ELL_RANGE[0] or ell[-1] > ELL_RANGE[1]:
        raise ValueError(f"multipoles {ELL_RANGE[0]} to {ELL_RANGE[1]} are this "
                         f"release's envelope, not {int(ell[0])} to {int(ell[-1])}")
    return ell


def _record(model: str, configuration: Configuration, ell: np.ndarray,
            k_max: float, n_k: int, recorded: dict) -> dict:
    """Everything a transfer's numbers depend on beyond the code itself."""
    spec = MODELS[model]
    return {
        "model": model,
        "background": {name: getattr(spec.background, name, None)
                       for name in ("omega_m", "omega_lambda", "omega_r", "h0")},
        "omega_b_h2": spec.omega_b_h2, "hubble_h": spec.hubble_h,
        "configuration": dataclasses.asdict(configuration),
        "ell": [int(l) for l in ell], "k": [K_MIN, float(k_max), int(n_k)],
        "controls": recorded,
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


def _resume(checkpoint, key: str, newtonian: np.ndarray, cdm: np.ndarray) -> int:
    """Fill both blocks from a matching checkpoint; return the first mode to compute."""
    if checkpoint is None or not Path(checkpoint).exists():
        return 0
    try:
        with np.load(Path(checkpoint)) as held:
            if str(held["key"]) != key or held["newtonian"].shape != newtonian.shape:
                return 0
            newtonian[...] = held["newtonian"]
            cdm[...] = held["cdm"]
            return int(held["done"])
    except (OSError, ValueError, KeyError, zipfile.BadZipFile):
        return 0          # an unreadable checkpoint is a recompute, not an error


def _save(checkpoint, key: str, newtonian: np.ndarray, cdm: np.ndarray,
          done: int) -> None:
    path = Path(checkpoint)
    partial = path.with_name(path.name + ".partial.npz")
    np.savez(partial, newtonian=newtonian, cdm=cdm, done=done, key=np.array(key))
    os.replace(partial, path)
