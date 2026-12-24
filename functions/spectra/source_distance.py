r"""The source-distance record: each part of the sky lensed by its own kernel (v1.6.0, Step 2).

The production remaps the whole unlensed sky by the recombination kernel's $\psi_*$. A source at
$\chi_s<\chi_*$, the integrated Sachs--Wolfe term laid down after last scattering, is lensed by its
own (P1-T's Step 1 page, section 3)
$$\psi_s=-\int_0^{\chi_s}d\chi\,\frac{\chi_s-\chi}{\chi_s\chi}(\Phi_A-\Phi_H).$$
Registered as recorded and not gated, expected below $10^{-3}$ of $C_\ell$.

**The split.** The sky is divided by where the line of sight lays it down:

- the recombination shell, from the start of the grid to where all but `RECOMBINATION_TAIL` of the
  visibility is behind, lensed at $\chi_*$ exactly as the production lenses it;
- `n` late shells, equal in $\chi$ from there to the observer, each lensed at its middle: the
  early and late integrated Sachs--Wolfe terms, and the residual scattering after recombination.

The shells are the line of sight's own accumulation (`three_slots`' `eta_slices`), in the
Newtonian threading where the endpoint slot is empty, so they sum back to the released transfer
to rounding; `ShellTransfers.closure` is that sum's worst miss. A shell's kernel at its middle is
the split's one approximation, and the record is computed at two levels, `LEVELS`, the second
twice as fine, so the approximation is measured rather than assumed.

**The record.** Each pair of shells changes by Eq. (78) generalised to cross spectra
(`lensing.cross_second_order_change`): the sources' cross spectrum, the deflections' cross spectrum,
and each source's own deflection variance at zero lag. The record is that sum less the
production's single remapping of the same sky. The recombination shell's own pair is lensed
identically by both and cancels exactly, so only pairs with a late shell are computed, and the
production's share of them is one remapping of the sky less the recombination shell's own part.
The temperature and the deflection are taken as uncorrelated, as in the production.

**The primary part (v1.7.0: the primary source-distance bias).** The recombination shell is itself laid down over the visibility's
width, and each part of it is lensed by its own kernel too (Paper 1 v1.2.5, Appendix H). The shell
is split at the visibility's quantiles, its accumulated opacity $W$ at $i/n$ of its value at the
shell's edge, into `PARTS` levels, the finest level's edges on the grid and the coarser levels'
parts unions of the finest; each part is lensed where $W$ reaches the middle of its own edges, so
at the middle of what it contains. `primary_record` is the parts' cross spectra, each pair lensed
by its own deflections,
less the production's single remapping of the whole shell at $\chi_*$, as a share of $C_\ell$; the
late shells are D50's secondary part and are left out of it.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.interpolate import CubicSpline

from functions.background.flrw import PLANCK_A_S, PLANCK_N_S
from functions.provenance import package_digest
from functions.spectra import interface as _interface
from functions.spectra import two_frame as _two_frame
from functions.spectra.bessel_table import BesselTable
from functions.spectra.integral_solution import required_multipoles
from functions.spectra.lensing import (cross_second_order_change, deflection_variance,
                                       second_order_change)
from functions.spectra.line_of_sight import kernel_set, three_slots
from functions.spectra.pipeline import primordial_power

#: The share of the visibility left beyond the recombination shell's edge. On PLANCK's grid the
#: edge falls at $\eta=0.118$, $\chi=3.08$, within 1.5% of $\chi_*$; the residual scattering
#: beyond it is laid down nearer, and is lensed with the late shells at its own distance.
RECOMBINATION_TAIL = 1e-2
#: The late shells at three levels, each twice as fine: the record at each measures the split.
LEVELS = (4, 8, 16)
#: The recombination shell split at the visibility's quantiles into 2, 4 and 8 (v1.7.0's primary
#: source-distance bias).
PARTS = (2, 4, 8)
#: The record's multipoles, as registered.
RECORD_ELL = (2, 1000)


@dataclass(frozen=True)
class Split:
    """Where the shells end, and where each is lensed."""

    #: $\eta$ at the far side of the recombination shell, then of each finest late shell; the last
    #: is the grid's end.
    edges: np.ndarray
    chi_recombination: float      # the recombination shell's edge, as a distance
    chi_star: float               # the production's lensing distance
    levels: tuple[int, ...]
    #: $\eta$ at the finest parts' interior edges inside the recombination shell, grid points.
    part_edges: np.ndarray = None
    #: Each part's lensing distance, by level: where $W$ reaches the middle of its own edges.
    part_distances: dict = None
    parts: tuple[int, ...] = PARTS
    #: Each part's share of $W$ at the shell's edge, by level: $1/n$ to the grid's resolution.
    part_shares: dict = None

    @property
    def finest(self) -> int:
        return max(self.levels)

    def distances(self, level: int) -> np.ndarray:
        """The lensing distance of each shell at `level`: $\\chi_*$, then each late shell's middle."""
        if level not in self.levels:
            raise ValueError(f"level {level} is not one of {self.levels}")
        middles = self.chi_recombination * (1.0 - (np.arange(level) + 0.5) / level)
        return np.concatenate([[self.chi_star], middles])


def split(env, *, levels=LEVELS, tail: float = RECOMBINATION_TAIL) -> Split:
    """The split on `env`'s grid: the recombination shell's edge where $1-W$ falls to `tail`."""
    levels = tuple(int(n) for n in levels)
    finest = max(levels)
    if any(n < 1 or finest % n for n in levels):
        raise ValueError("every level must divide the finest")
    eta = np.asarray(env.eta, dtype=float)
    behind = np.nonzero(np.asarray(env.opacity, dtype=float) >= 1.0 - float(tail))[0]
    if behind.size == 0:
        raise ValueError("the visibility never falls to the tail on this grid")
    eta_0 = float(env.background.eta_0)
    eta_r = float(eta[behind[0]])
    chi_r = eta_0 - eta_r
    late = eta_0 - chi_r * (1.0 - np.arange(1, finest + 1) / finest)
    late[-1] = eta[-1]
    part_edges, part_distances, part_shares = _parts(
        eta, np.asarray(env.opacity, dtype=float), int(behind[0]), eta_0, PARTS)
    return Split(edges=np.concatenate([[eta_r], late]), chi_recombination=chi_r,
                 chi_star=eta_0 - float(env.eta_star), levels=levels, part_edges=part_edges,
                 part_distances=part_distances, parts=PARTS, part_shares=part_shares)


def _parts(eta, opacity, edge: int, eta_0: float, parts) -> tuple[np.ndarray, dict, dict]:
    r"""The recombination shell's parts. The finest level's interior edges are on the grid, the
    first point where $W$ reaches $W_r\,i/n$; each coarser level's parts are unions of the finest.
    Each part is lensed at the middle of what it contains: where $W$ reaches the middle of its
    own edges' values, by linear interpolation in $W$. Returns the edges, each level's distances,
    and each level's parts' shares of $W_r$, which the record prints against $1/n$."""
    finest = max(parts)
    if any(finest % n for n in parts):
        raise ValueError("every part level must divide the finest")
    w = opacity[:edge + 1]
    top = float(w[-1])
    cuts = np.searchsorted(w, top * np.arange(1, finest) / finest)
    if np.any(np.diff(cuts) <= 0) or cuts[0] <= 0:
        raise ValueError("the grid does not resolve the visibility's quantiles")
    bounds = np.concatenate([[0], cuts, [edge]])

    def at(target: float) -> float:
        i = int(np.searchsorted(w, target))
        lo, hi = w[i - 1], w[i]
        return float(eta[i - 1] + (eta[i] - eta[i - 1]) * (target - lo) / (hi - lo))

    distances, shares = {}, {}
    for n in parts:
        group = finest // n
        ends = bounds[::group]
        lows, highs = w[ends[:-1]], w[ends[1:]]
        distances[n] = np.array([eta_0 - at(0.5 * (lo + hi)) for lo, hi in zip(lows, highs)])
        shares[n] = (highs - lows) / top
    return eta[cuts], distances, shares


@dataclass(frozen=True)
class ShellTransfers:
    model: str
    ell: np.ndarray
    k: np.ndarray
    lensing_ell: np.ndarray
    split: Split
    #: `(1 + finest, n_ell, n_k)`: the recombination shell, then each finest late shell.
    temperature: np.ndarray
    #: The lensing distances computed: $\chi_*$ first, then every level's middles.
    lensing_chi: np.ndarray
    #: `(n_chi, n_L, n_k)`: $T^{\psi_s}_L(k)$ at each distance.
    lensing: np.ndarray
    #: Which modes were computed (a chunk computes some).
    computed: np.ndarray
    #: The worst miss of the shells' sum against the released transfer, over the computed modes,
    #: as a share of the largest transfer.
    closure: float
    code: str
    #: `(finest part, n_ell, n_k)`: the recombination shell's parts (A); their sum is row 0's.
    recombination_parts: np.ndarray = None

    def truncated(self, drop: float) -> "ShellTransfers":
        """The same computation with the top `drop` of the modes left out: the record's
        sensitivity to `k_max`."""
        keep = int(round(self.k.size * (1.0 - float(drop))))
        return ShellTransfers(
            model=self.model, ell=self.ell, k=self.k[:keep], lensing_ell=self.lensing_ell,
            split=self.split, temperature=self.temperature[:, :, :keep],
            lensing_chi=self.lensing_chi, lensing=self.lensing[:, :, :keep],
            computed=self.computed[:keep], closure=self.closure, code=self.code,
            recombination_parts=(None if self.recombination_parts is None
                                 else self.recombination_parts[:, :, :keep]))

    def merged(self, other: "ShellTransfers") -> "ShellTransfers":
        """Two chunks of one computation as one."""
        if (self.code != other.code or not np.array_equal(self.k, other.k)
                or np.any(self.computed & other.computed)):
            raise ValueError("chunks of different computations, or overlapping")
        return ShellTransfers(
            model=self.model, ell=self.ell, k=self.k, lensing_ell=self.lensing_ell,
            split=self.split, temperature=self.temperature + other.temperature,
            lensing_chi=self.lensing_chi, lensing=self.lensing + other.lensing,
            computed=self.computed | other.computed,
            closure=max(self.closure, other.closure), code=self.code,
            recombination_parts=(None if self.recombination_parts is None
                                 else self.recombination_parts + other.recombination_parts))


def _distances(sp: Split) -> np.ndarray:
    r"""$\chi_*$, every level's late middles, then every part level's distances (A)."""
    parts = [] if sp.part_distances is None else [sp.part_distances[n] for n in sp.parts]
    return np.concatenate([[sp.chi_star]] + [sp.distances(n)[1:] for n in sp.levels] + parts)


def shell_transfers(model: str, *, ells, lensing_ells, k_max: float,
                    configuration=None, levels=LEVELS, modes=None) -> ShellTransfers:
    """Each shell's temperature transfer and each distance's lensing transfer, mode by mode,
    one solve per mode shared by both, as the interface computes them. `modes` indexes the grid's
    modes to compute (a chunk); the rest are left zero."""
    configuration = _interface.RELEASED if configuration is None else configuration
    ell = np.unique(np.asarray(ells, dtype=int))
    lens = np.unique(np.asarray(lensing_ells, dtype=int))
    env = _interface.environment(model, configuration, k_max)
    k = _interface.mode_grid(env, k_max)
    sp = split(env, levels=levels)
    chis = _distances(sp)
    eta = np.asarray(env.eta, dtype=float)
    eta_0 = float(env.background.eta_0)
    chi = eta_0 - eta
    weights = np.array([_interface.lensing_weight(chi, c) for c in chis])
    needed = required_multipoles(ell)
    x_max = float(k[-1] * (eta_0 - eta[0])) + 20.0
    table = BesselTable.build(ell_max=int(needed.max()), ells=needed, x_max=x_max)
    lens_table = BesselTable.build(ell_max=int(lens.max()), ells=lens, x_max=x_max,
                                   points_per_period=_interface.LENSING_POINTS_PER_PERIOD)
    todo = np.arange(k.size) if modes is None else np.asarray(modes, dtype=int)
    temperature = np.zeros((1 + sp.finest, ell.size, k.size))
    n_parts = sp.part_edges.size + 1
    parts = np.zeros((n_parts, ell.size, k.size))
    slices = np.concatenate([sp.part_edges, sp.edges])
    lensing = np.zeros((chis.size, lens.size, k.size))
    computed = np.zeros(k.size, dtype=bool)
    miss = scale = 0.0
    for j in todo:
        kj = float(k[j])
        kernels = kernel_set(ell, kj, eta=eta, eta_0=eta_0, table=table)
        history = _two_frame.mode_history(kj, env)
        newtonian = _two_frame.coefficient_sets(kj, env, source="paper 1", history=history)[0]
        sources, damping = _two_frame.line_of_sight_inputs(kj, newtonian, env)
        slots = three_slots(kernels, sources, eta_slices=slices)
        laid = slots.partial_transfer(damping)
        steps = np.diff(np.concatenate([np.zeros((ell.size, 1)), laid], axis=1), axis=1).T
        parts[:, :, j] = steps[:n_parts]
        temperature[0, :, j] = laid[:, n_parts - 1]            # the whole recombination shell
        temperature[1:, :, j] = steps[n_parts:]
        total = slots.transfer(damping)
        miss = max(miss, float(np.max(np.abs(temperature[:, :, j].sum(axis=0) - total))))
        scale = max(scale, float(np.max(np.abs(total))))
        weyl = history.phi_a - history.phi_h
        for i, big_l in enumerate(lens):
            bessel = lens_table(int(big_l), kj * chi)
            lensing[:, i, j] = -np.trapezoid(weyl[None, :] * weights * bessel[None, :], eta,
                                             axis=1)
        computed[j] = True
    return ShellTransfers(model=model, ell=ell, k=k, lensing_ell=lens, split=sp,
                          temperature=temperature, lensing_chi=chis, lensing=lensing,
                          computed=computed, closure=miss / scale if scale else 0.0,
                          code=package_digest(), recombination_parts=parts)


@dataclass(frozen=True)
class Record:
    level: int
    ell: np.ndarray                 # RECORD_ELL, to the temperature's last sample
    cl: np.ndarray                  # the unlensed spectrum, the shells' sum
    record: np.ndarray              # (each shell by its own kernel - the production) / C_l
    with_recombination: np.ndarray  # the record's part from the recombination shell with a late one
    late_only: np.ndarray           # the record's part from two late shells
    partition: float                # |sum of the shells' cross spectra - C_l| / C_l, worst
    late_share: np.ndarray          # the late shells' own spectrum, summed, / C_l


def _cross(ell, k, a, b, power) -> np.ndarray:
    """$C^{ab}_\\ell$ from two transfers, by the released quadrature: $\\tfrac14[C(a+b)-C(a-b)]$."""
    return 0.25 * (_interface._quadrature(ell, k, a + b, power)
                   - _interface._quadrature(ell, k, a - b, power))


def _every(sample, values, power: int, top: int, lmax: int) -> np.ndarray:
    """At every multipole to `top`, splined in $[\\ell(\\ell+1)]^{power}C_\\ell$; zero above."""
    sample = np.asarray(sample, dtype=float)
    weight = (sample * (sample + 1.0)) ** power
    out = np.zeros(lmax + 1)
    multipole = np.arange(2, top + 1, dtype=float)
    out[2:top + 1] = (CubicSpline(sample, np.asarray(values) * weight)(multipole)
                      / (multipole * (multipole + 1.0)) ** power)
    return out


def record(st: ShellTransfers, *, level: int, a_s: float = PLANCK_A_S,
           n_s: float = PLANCK_N_S, source_top: int | None = None) -> Record:
    """The record at `level` from computed shell transfers. `source_top`, if given, sets every
    pair with a late shell to zero above that multipole, to measure where the late shells'
    spectra stop mattering."""
    if not np.all(st.computed):
        raise ValueError("not every mode was computed")
    sp = st.split
    group = sp.finest // level
    late = st.temperature[1:].reshape(level, group, st.ell.size, st.k.size).sum(axis=1)
    shells = np.concatenate([st.temperature[:1], late])
    chis = sp.distances(level)
    rows = [int(np.argmin(np.abs(st.lensing_chi - c))) for c in chis]
    lenses = st.lensing[rows]
    power = primordial_power(st.k, n_s=n_s, amplitude=_interface.primordial_amplitude(
        a_s, n_s, _interface.MODELS[st.model].hubble_h))
    lmax = int(st.lensing_ell[-1])
    top = int(st.ell[-1])
    cut = top if source_top is None else min(top, int(source_top))
    n = 1 + level

    psi = {}
    for s in range(n):
        for t in range(s, n):
            psi[s, t] = _every(st.lensing_ell, _cross(st.lensing_ell, st.k, lenses[s], lenses[t],
                                                      power), 2, lmax, lmax)
    variance = [deflection_variance(psi[s, s]) for s in range(n)]
    total = _interface._quadrature(st.ell, st.k, shells.sum(axis=0), power)

    summed = np.zeros_like(total)
    with_rec = np.zeros(lmax + 1)
    late_only = np.zeros(lmax + 1)
    late_own = np.zeros_like(total)
    rest = {True: np.zeros(lmax + 1), False: np.zeros(lmax + 1)}   # the production's share
    for s in range(n):
        for t in range(s, n):
            many = 1.0 if s == t else 2.0
            cl_st = _cross(st.ell, st.k, shells[s], shells[t], power)
            summed += many * cl_st
            if s == t and s > 0:
                late_own += cl_st
            if s == 0 and t == 0:
                continue
            cl = _every(st.ell, cl_st, 1, cut, lmax)
            rest[s == 0] += many * cl
            own = cross_second_order_change(cl, psi[s, t], 0.5 * (variance[s] + variance[t]))
            (with_rec if s == 0 else late_only)[:] += many * own
    with_rec = with_rec - second_order_change(rest[True], psi[0, 0])
    late_only = late_only - second_order_change(rest[False], psi[0, 0])
    out = (st.ell >= RECORD_ELL[0]) & (st.ell <= RECORD_ELL[1])
    ell = np.arange(RECORD_ELL[0], min(RECORD_ELL[1], top) + 1)
    cl_every = _every(st.ell, total, 1, top, lmax)[ell]
    return Record(level=level, ell=ell, cl=cl_every,
                  record=(with_rec + late_only)[ell] / cl_every,
                  with_recombination=with_rec[ell] / cl_every,
                  late_only=late_only[ell] / cl_every,
                  partition=float(np.max(np.abs(summed[out] - total[out]) / np.abs(total[out]))),
                  late_share=_every(st.ell, late_own, 1, top, lmax)[ell] / cl_every)


@dataclass(frozen=True)
class PrimaryRecord:
    parts: int
    ell: np.ndarray
    record: np.ndarray        # (each part by its own kernel - the whole shell at chi_*) / C_l
    partition: float          # |the parts' sum - the recombination shell| / its largest, worst


def accumulated_chi2(ell: np.ndarray, share: np.ndarray) -> float:
    r"""$\Delta\chi^2=\sum_\ell\tfrac12(2\ell+1)(\Delta C_\ell/C_\ell)^2$ with $f_{\rm sky}=1$: the
    noise over a range for a smooth term, as v1.7.0's registration reads it when scored, whose
    square root bounds the shift it can give any one parameter in standard deviations."""
    ell = np.asarray(ell, dtype=float)
    return float(np.sum(0.5 * (2.0 * ell + 1.0) * np.asarray(share, dtype=float) ** 2))


def primary_record(st: ShellTransfers, *, parts: int, a_s: float = PLANCK_A_S,
                   n_s: float = PLANCK_N_S) -> PrimaryRecord:
    r"""The primary source-distance bias at `parts` (v1.7.0): the recombination shell's parts,
    each pair lensed by its own deflections, less the shell's own single remapping at $\chi_*$,
    as a share of the whole sky's $C_\ell$."""
    if not np.all(st.computed) or st.recombination_parts is None:
        raise ValueError("not every mode was computed, or the parts were not")
    sp = st.split
    finest = st.recombination_parts.shape[0]
    if parts not in sp.parts or finest % parts:
        raise ValueError(f"{parts} is not one of {sp.parts}")
    pieces = st.recombination_parts.reshape(parts, finest // parts, st.ell.size, st.k.size).sum(axis=1)
    rows = [int(np.argmin(np.abs(st.lensing_chi - c))) for c in sp.part_distances[parts]]
    lenses = st.lensing[rows]
    power = primordial_power(st.k, n_s=n_s, amplitude=_interface.primordial_amplitude(
        a_s, n_s, _interface.MODELS[st.model].hubble_h))
    lmax = int(st.lensing_ell[-1])
    top = int(st.ell[-1])
    psi = {}
    for s in range(parts):
        for t in range(s, parts):
            psi[s, t] = _every(st.lensing_ell, _cross(st.lensing_ell, st.k, lenses[s], lenses[t],
                                                      power), 2, lmax, lmax)
    variance = [deflection_variance(psi[s, s]) for s in range(parts)]
    own = np.zeros(lmax + 1)
    for s in range(parts):
        for t in range(s, parts):
            many = 1.0 if s == t else 2.0
            cl = _every(st.ell, _cross(st.ell, st.k, pieces[s], pieces[t], power), 1, top, lmax)
            own += many * cross_second_order_change(cl, psi[s, t], 0.5 * (variance[s] + variance[t]))
    star = _every(st.lensing_ell, _cross(st.lensing_ell, st.k, st.lensing[0], st.lensing[0], power),
                  2, lmax, lmax)
    shell = _every(st.ell, _interface._quadrature(st.ell, st.k, st.temperature[0], power), 1, top,
                   lmax)
    production = second_order_change(shell, star)
    total = _interface._quadrature(st.ell, st.k, st.temperature.sum(axis=0), power)
    ell = np.arange(RECORD_ELL[0], min(RECORD_ELL[1], top) + 1)
    cl_every = _every(st.ell, total, 1, top, lmax)[ell]
    gap = np.abs(pieces.sum(axis=0) - st.temperature[0])
    return PrimaryRecord(parts=parts, ell=ell, record=(own - production)[ell] / cl_every,
                         partition=float(gap.max() / np.abs(st.temperature[0]).max()))
