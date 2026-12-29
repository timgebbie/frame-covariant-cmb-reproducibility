#!/usr/bin/env python3
r"""F9 --- the normalised angular spectrum with the acoustic peaks.

    python scripts/figure_f9_acoustic_spectrum.py

**The figure v1.2.0 was promised.** The README's roadmap has said since v1.0.0
that *"at v1.2.0 the key figure of this README becomes the normalised angular
spectrum for CDM and ΛCDM, with the peaks --- the present Figure 3 moves to
second place"*. F3 is the almost-Friedmann--Lemaitre skeleton, claimed only to
$\ell\le20$ and drawn on a $k$ grid that stops short of the Silk scale. This is
the spectrum once it has structure in it.

**Three backgrounds, because the deliverable names them.** Decision **S1** makes
v1.0.0's deliverable *the CDM and ΛCDM angular power spectra*, and the external
comparison runs on `PLANCK_MODEL`; drawing two of the three and calling it the
key figure would leave the third asserted rather than shown.

**Shape, never amplitude.** Each spectrum is renormalised at $\ell=30$, as the
5b comparison is, because neither this bundle nor the external codes fixes $A_s$
the same way and an amplitude comparison would measure a normalisation.

**CAMB and CLASS are drawn as context and labelled as such** --- decision
**S4c**. They are not the gate, they are not a target, and the distance to them
is itemised in `provenance/CRITERION-5B-v1.md` rather than left for a reader to
eyeball off a log axis.
"""

from __future__ import annotations

import csv
import hashlib
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _fingerprint import source_fingerprint as _digest  # noqa: E402
from _peak import first_acoustic_peak  # noqa: E402

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from functions.background.flrw import (  # noqa: E402
    CDM_MODEL,
    LCDM_MODEL,
    PLANCK_H,
    PLANCK_MODEL,
    PLANCK_N_S,
    PLANCK_OMEGA_B_H2,
)
from functions.spectra.angular import cl_covariant_route, d_ell  # noqa: E402
from functions.spectra.bessel_table import BesselTable  # noqa: E402
from functions.spectra.decoupling import F2_DEFAULT  # noqa: E402
from functions.spectra.integral_solution import required_multipoles  # noqa: E402
from functions.spectra.line_of_sight import kernel_set, three_slots  # noqa: E402
from functions.spectra.pipeline import (  # noqa: E402
    primordial_power,
    required_k_points,
)
from functions.spectra.transfer import shape_parameter  # noqa: E402
from functions.spectra.two_frame import (  # noqa: E402
    build_environment,
    coefficient_sets,
    covariant_coefficient_sets,
    line_of_sight_inputs,
    transfer_by_rank,
)
from functions.plotting.style import (  # noqa: E402
    INK,
    SERIES,
    SERIES_DASH,
    save_figure,
    use_house_style,
)

#: The release that last changed what this figure shows. v1.4.0: one kappa on
#: the line-of-sight grid (T-191) moves every transfer at the 1e-3 level.
VERSION = "v1.4.0"

#: The external spectra's own stamp, matched to F9's route (v1.8.0): the CAMB and CLASS runs
#: with three massless neutrinos, $N_{\rm eff}=3.044$ (`reference/REFERENCE-STAMP-v1.8.0.md`),
#: which a new F9 does not rerun. The photons-only set, v1.2.0, is the predecessor's routes'.
REFERENCE_VERSION = "v1.8.0"

#: Linear across the acoustic band, as `compare_criterion_5b.py` is and for the
#: same reason: the peaks sit near 200, 410 and 610, and a logarithmic grid
#: samples the first peak many times and the third twice.
ELLS = np.unique(np.concatenate([
    np.array([2, 4, 7, 11, 16, 22]),
    np.arange(30, 1001, 30),
]))

#: Linear to 1500. Linear is the rule, not a preference: a logarithmic $k$ grid
#: aliases the integrand at high $k$ however many points it has. 1500 runs past
#: the damping scale, which **T-32** requires.
#:
#: **The spacing is now derived --- finding T-56.** This line read
#: ``np.arange(0.05, 1500.0, np.pi / 3.0)`` until 2026-10-17: the comment above
#: argued correctly against a logarithmic grid and then chose the linear step by
#: hand. $C_\ell$ carries $j_\ell(k\Delta\eta)$ **squared**, whose period in $k$
#: is $\pi/\Delta\eta$, so $dk=\pi/3$ gave **0.96 samples per oscillation** on
#: `PLANCK_MODEL` and 0.94 on $\Lambda$CDM --- below one --- for a measured
#: quadrature error of up to 22.5%, non-monotonic in $\ell$.
#:
#: `required_k_points` is called **per background**, because $\Delta\eta$ is:
#: Einstein--de Sitter's line of sight is 40% shorter and needs proportionally
#: fewer modes. `K_MAX` is shared; the grid is not.
K_MAX = 1500.0

#: Where this run writes. **A diagnostic run must not overwrite the release
#: artefacts** --- decision **V14**, *a control is not evidence; controls live
#: in `diagnostics/`, never `figures/`*. `--b-slot-repair` rebinds both of
#: these in `main()`, so the released figure, its CSV and their manifest
#: hashes are untouched by a T-88 run.
STEM = "f9-acoustic-spectrum"
CSV_PATH_REL = ("outputs", "f9-acoustic-spectrum.csv")

#: **The solved potential, step 2 of sec:a3-construction.** On PLANCK each
#: mode's $\Phi$ is integrated with the matter and the photons from the one
#: start; the two $\Omega_r=0$ backgrounds keep the released potential, which
#: is the restated (g2), so their curves cannot move.
POTENTIAL = "solved"

BACKGROUNDS = [
    ("CDM (Einstein-de Sitter)", CDM_MODEL, 0.0224, 0.5),
    (r"$\Lambda$CDM", LCDM_MODEL, 0.0224, 0.7),
    ("PLANCK_MODEL", PLANCK_MODEL, PLANCK_OMEGA_B_H2, PLANCK_H),
]


def spectrum(background, omega_b_h2: float,
             hubble_h: float) -> dict[str, np.ndarray]:
    r"""$C_\ell$ in **both frames**, with the transfer function and Silk damping.

    **The line of sight is the supplement's eq:assembly-invariant**, built from
    the coefficients with Paper 1's source signs: the Sachs--Wolfe and Doppler
    slots where photons scatter, the integrated slot along the path, each
    invariant under a change of frame. Both frames come from one solve, so the
    two columns differ only by what the frame can change, which for
    $\ell\ge2$ is nothing. The bulk-source lattice of (102) is still reachable
    through `BULK_SOURCE_CONTROLS` and `B_SLOT_REPAIR`, for the diagnostic
    flags below, and with the coefficients as built.
    """
    gamma = shape_parameter(background.omega_m, hubble_h)
    env = build_environment(
        K_MAX, omega_m=background.omega_m,
        omega_lambda=background.omega_lambda, omega_r=background.omega_r, nu_fraction=background.nu_fraction,
        omega_b_h2=omega_b_h2, transfer_gamma=gamma, hubble_h=hubble_h,
        f_2=F2_DEFAULT, line_of_sight_weight="printed",
        acoustic_start="radiation era", potential=POTENTIAL, transition="a5")
    r_theta = float(env.background.eta_0 - env.eta_star)
    k_com = np.linspace(0.05, K_MAX, required_k_points(K_MAX, r_theta))
    print(f"      r_theta = {r_theta:.4f}, k to {K_MAX:.0f} in {k_com.size} modes "
          f"({(np.pi / r_theta) / (k_com[1] - k_com[0]):.2f} samples per "
          f"j_l^2 oscillation; T-56)")
    needed = required_multipoles(ELLS)
    table = BesselTable.build(
        ell_max=int(needed.max()), ells=needed,
        x_max=float(k_com.max() * (env.background.eta_0 - env.eta[0])) + 20.0)
    # **Checkpointed per mode, T-187, because a per-background checkpoint is
    # not one here.** On 2026-11-02 the `--bracket-all-at-w` run finished
    # Einstein--de Sitter, started LCDM's 4575 modes, and died with the
    # container. The checkpoint below this function records a background only
    # when it is finished, so the forty minutes spent on LCDM were simply lost,
    # and the run that is P1-T's registered falsifier cannot complete in an
    # environment that is reclaimed more often than it takes.
    #
    # **The key names the CONFIGURATION, not only the code.**
    # `source_fingerprint` covers the files; it cannot see
    # `BULK_SOURCE_CONTROLS` or `B_SLOT_REPAIR`, which the CLI flags set at
    # run time. A key without them would let a `--bracket-all-at-w` run resume
    # from a released-run cache and report the mixture as either --- T-125's
    # hazard, a control that reads as live and is not, arriving through a
    # cache rather than through a call path.
    #
    # Written outside the tree for the reason `compare_criterion_5b` gives:
    # this bundle freezes behind a DOI and a scratch file in a manifest is a
    # permanent artefact of a temporary convenience.
    from functions.spectra import two_frame as _tf
    lattice = bool(_tf.BULK_SOURCE_CONTROLS) or bool(_tf.B_SLOT_REPAIR)
    config = repr((
        float(background.omega_m), float(background.omega_lambda),
        float(background.omega_r), float(omega_b_h2), float(hubble_h),
        sorted(dict(_tf.BULK_SOURCE_CONTROLS).items()),
        bool(_tf.B_SLOT_REPAIR), int(k_com.size), float(K_MAX), POTENTIAL,
        "lattice, as built" if lattice else "three slots, paper 1"))
    key = hashlib.sha256(
        (source_fingerprint() + config).encode("utf-8")).hexdigest()[:16]
    cache = Path(os.environ.get("F9_MODE_CACHE", tempfile.gettempdir())) \
        / f"f9-modes-{key}.npz"

    transfer = {"newtonian": np.zeros((ELLS.size, k_com.size)),
                "cdm": np.zeros((ELLS.size, k_com.size))}
    start = 0
    if cache.exists():
        try:
            with np.load(cache) as held:          # closed before any replace (T-220)
                if held["newtonian"].shape == transfer["newtonian"].shape:
                    transfer = {"newtonian": held["newtonian"].copy(),
                                "cdm": held["cdm"].copy()}
                    start = int(held["done"])
                print(f"      resuming at mode {start} of {k_com.size} "
                      f"({cache.name})", flush=True)
        except Exception as exc:      # a bad cache is a recompute, not an error
            print(f"      mode cache unreadable ({exc}); recomputing")
            start = 0
    eta_0 = float(env.background.eta_0)
    for j, k in enumerate(k_com):
        if j < start:
            continue
        if lattice:
            sets = dict(zip(("newtonian", "cdm"),
                            coefficient_sets(float(k), env, source="as built")))
            for name, coefficients in sets.items():
                transfer[name][:, j] = transfer_by_rank(
                    ELLS, float(k), coefficients, env, table)[-1]
        else:
            kern = kernel_set(ELLS, float(k), eta=env.eta, eta_0=eta_0,
                              table=table)
            for name, cs in zip(("newtonian", "cdm"),
                                covariant_coefficient_sets(float(k), env)):
                sources, damping = line_of_sight_inputs(float(k), cs, env)
                transfer[name][:, j] = three_slots(kern, sources).transfer(damping)
        if (j + 1) % 50 == 0 or j + 1 == k_com.size:
            tmp = cache.with_suffix(".tmp.npz")
            np.savez(tmp, newtonian=transfer["newtonian"],
                     cdm=transfer["cdm"], done=j + 1)
            os.replace(tmp, cache)   # atomic: a kill mid-write keeps the old
            if (j + 1) % 500 == 0:
                print(f"      mode {j + 1:5d} of {k_com.size}", flush=True)
    power = primordial_power(k_com, n_s=PLANCK_N_S, amplitude=1.0)
    return {name: np.array([cl_covariant_route(int(l), k_com, block[i], power)
                            for i, l in enumerate(ELLS)])
            for name, block in transfer.items()}


def shape(ell: np.ndarray, cl: np.ndarray) -> np.ndarray:
    r"""$D_\ell/D_{30}$ --- **the plotted quantity. Reverted 2026-10-19.**

    This was briefly $C_\ell/C_{30}$ on log--log. The PI's call, having seen
    both: **linear--log works better and is more recognisable**, and that is
    the right criterion for a figure whose job is to be read. $D_\ell$ on a
    linear axis against $\log\ell$ is what a CMB spectrum is plotted in, the
    acoustic peaks are what the eye should find first, and a reader should not
    have to re-learn the axes to see them.

    The log--log experiment is not wasted: it is what made the *absence* of
    structure legible while the spectrum had none, and it is how the damping
    tail was read. Now that there is structure, the standard axes win.

    **$D_{30}$ is exact, not interpolated.** `ELLS` contains 30 explicitly
    (`np.arange(30, 1001, 30)` starts there), so `np.interp(30.0, ell, d)`
    returns the grid value. `d_ell` is $\ell(\ell+1)C_\ell/2\pi$ --- checked.
    """
    d = d_ell(ell, cl)
    return d / np.interp(30.0, ell, d)


def shape_d(ell: np.ndarray, cl: np.ndarray) -> np.ndarray:
    r"""$D_\ell/D_{30}$ --- retained for **peak finding only**, not for the axes."""
    d = d_ell(ell, cl)
    return d / np.interp(30.0, ell, d)


def reference(name: str) -> tuple[np.ndarray, np.ndarray]:
    ell, cl = [], []
    with (ROOT / "reference" / f"{name}-tt-{REFERENCE_VERSION}.csv").open(encoding="utf-8") as fh:
        for row in csv.reader(fh):
            if not row or row[0].startswith("#") or row[0] == "ell":
                continue
            ell.append(int(row[0])); cl.append(float(row[1]))
    return np.array(ell), np.array(cl)


def source_fingerprint() -> str:
    r"""A digest of **the code that produced the numbers**, for the CSV header.

    **Finding T-54.** F9 is wired into `run_all.py` as ``--replot``, because a
    full recompute is 1433 modes across three backgrounds and two frames and
    cannot run on every harness pass. That cache is sound and the staleness it
    allows was **invisible to every gate in the bundle**: `--replot` does not
    rewrite the CSV, so the CSV still matches its manifest hash, so
    `make_manifests.py --check` passes, so `run_all --rerun` prints **CLEAN**
    --- over a spectrum computed two days and three findings earlier. On
    2026-10-17 it printed CLEAN over an F9 carrying the pre-**T-51** acoustic
    scale, peak spacing 589.7 against the corrected 284.

    **A content hash cannot detect a file that was never regenerated.** It
    answers *"is this file what it was?"*, and the question here is *"was this
    file made by this code?"* --- so the code's identity goes into the file.

    **Corrected 2026-10-25, finding T-129.** This hashed *every `functions.*`
    module actually in `sys.modules`*, resolved from the live process rather
    than listed --- which made the digest a property of **the path the process
    took** and not of the tree. `functions.spectra.peebles` is imported lazily
    inside `build_environment`: the compute branch hashed it and **the replot
    branch, which never calls that function, did not hash it at all**. So the
    reading side of the guard was blind to the recombination history, which is
    precisely the sort of change that must invalidate a cached spectrum. The
    digest now comes from `scripts/_fingerprint.py`, which walks a **declared**
    set from disk --- every `.py` under `functions/`, plus this script --- so
    both branches ask the same question. The reasoning is unchanged and only
    the set it is applied to is.

    **Deliberately conservative**: a docstring change invalidates the cache,
    because bytes cannot say whether a change was semantic. The cost of a false
    invalidation is one rerun; the cost of a false validation is shipping a
    stale spectrum under a CLEAN banner, which is what happened.
    """
    return _digest(__file__)


def first_peak(ell: np.ndarray, s: np.ndarray, *, floor: float = 30.0) -> float:
    r"""The first **interior** maximum above `floor`, interpolated rather than
    read off the grid --- or `nan` when the curve has none.

    The $\ell$ grid steps by 30 across the acoustic band, so a grid maximum can
    only ever land on a multiple of 30 --- which would report the peak as 150 or
    180 and nothing between, an apparent precision the sampling does not have. A
    parabola through the maximum and its two neighbours gives the vertex to a
    fraction of a step, which is what the curve actually says.

    **This searched a fixed window, $80\le\ell\le400$, and returned the window's
    edge when the maximum sat on it.** On 2026-10-16, with the acoustic start
    corrected (**T-51**, **S40**), the Einstein--de Sitter curve stopped having an
    interior maximum there and this reported $\ell=90.0$ --- exactly the first
    grid point at or above 80, carrying no interpolation and no peak. It read as
    a measurement because it was a number.

    **A search window fitted to a result is a window that hides the result
    changing.** 80--400 was chosen when the peak sat near 170; the moment the
    physics moved, the window reported its own lower edge rather than the
    absence it had found. So there is no window now: this scans for the first
    *interior* local maximum above `floor` --- 30, the normalisation anchor,
    below which "first peak" means nothing --- and returns **`nan`** when the
    curve has none, which the caller must then say out loud.

    **T-184 found three copies of this, merged them, and missed two.** This
    was the fifth, and it escaped the structural guard because that guard
    matched the names `_peak` and `peak_position` and this one is called
    `first_peak`. A guard keyed to names is a guard against the names it
    knows; it is now keyed to any function in `scripts/` whose name contains
    "peak", which is what the five had in common and nothing else does.
    """
    return first_acoustic_peak(ell, s, floor=floor)[0]


def label_for(name: str, curves: dict) -> str:
    """Say in the legend that CLASS lies underneath CAMB, because it does.

    The two agree to 0.3% across the whole range --- which is the *point*, since
    that mutual difference is the scale any external comparison must be read
    against. Drawn, it makes CLASS invisible, and an invisible curve with a
    legend entry reads as a plotting failure rather than as a result. So the
    legend states the coincidence and the number.
    """
    if name != "CLASS":
        return f"{name} — context (S4c)"
    gap = float(np.max(np.abs(curves["CLASS"] - curves["CAMB"])
                       / np.abs(curves["CAMB"])))
    return f"CLASS — under CAMB, agreeing to {gap:.1%}"


def draw(curves, peaks, frames, gaps) -> int:
    use_house_style()
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.2), sharey=True)

    # (a) the deliverable: three backgrounds, CDM frame, external codes dashed.
    ax = axes[0]
    for i, (label, _, _, _) in enumerate(BACKGROUNDS, start=1):
        ax.plot(ELLS, curves[label], color=SERIES[i], lw=1.8, label=label)
    for j, name in enumerate(("CAMB", "CLASS"), start=3):
        ax.plot(ELLS, curves[name], color=INK["muted"], lw=1.2,
                ls=SERIES_DASH[j], label=label_for(name, curves))
    # **A curve with no interior maximum gets no peak line and says so.**
    # `first_peak` returns nan rather than a window edge (T-53), and a figure
    # that drew a line at nan would draw nothing at all while the caption went
    # on claiming a peak.
    ours = peaks["PLANCK_MODEL"]
    if np.isfinite(ours):
        said = f"first peak $\\ell\\simeq{ours:.0f}$"
    else:
        said = "no interior maximum above $\\ell=30$"
    ax.annotate(
        said + f"\nCAMB $\\ell\\simeq{peaks['CAMB']:.0f}$",
        # Upper left, where no curve runs: at the right it sat on CAMB's
        # second and third peaks.
        xy=(0.015, 0.975), xycoords="axes fraction", ha="left", va="top",
        fontsize=7.2, color=INK["secondary"])
    ax.set_title("(a) the spectrum, CDM frame", fontsize=9, loc="left")
    ax.set_ylabel(r"$D_\ell/D_{30}$  (shape, renormalised at $\ell=30$)")

    # (b) the same spectra in BOTH frames. (102) is carried with a generic u^a
    # and specialised at the end, so both frames come from one solve --- the
    # thing a gauge-fixed treatment cannot exhibit, drawn rather than asserted.
    ax = axes[1]
    for i, (label, _, _, _) in enumerate(BACKGROUNDS, start=1):
        ax.plot(ELLS, frames[label]["cdm"], color=SERIES[i], lw=1.8,
                label=f"{label} — CDM frame")
        ax.plot(ELLS, frames[label]["newtonian"], color=SERIES[i], lw=1.1,
                ls=SERIES_DASH[2], alpha=0.85,
                label=f"{label} — Newtonian frame")
    worst = max(float(np.max(g)) for g in gaps.values())
    ax.annotate(
        "one solve, frame chosen at the end\n"
        f"largest frame gap {worst:.1e}",
        # Upper left, as panel (a)'s: with the radiation era solved the Planck
        # curve's second and third peaks fill the lower right.
        xy=(0.015, 0.975), xycoords="axes fraction", ha="left", va="top",
        fontsize=7.2, color=INK["secondary"])
    ax.set_title("(b) the same spectra, both frames", fontsize=9, loc="left")

    # **Log-log, the PI's call, 2026-10-19.** A linear $D_\ell$ axis shows peak
    # *contrast* and hides everything below a few percent of $D_{30}$, which on
    # these curves is most of $\ell>400$. The damping tail is a power law times
    # a Gaussian and on log-log it is a straight line with a knee at $k_D$, so
    # the diffusion scale becomes something the eye can place rather than
    # something the caption has to assert. It also makes a curve that is
    # *monotonic* --- no acoustic structure at all --- immediately legible as
    # such, which a linear axis with one visible bump does not.
    #
    # `symlog` is deliberately **not** used: these are renormalised ratios that
    # stay positive, and a symlog threshold would be a free parameter sitting
    # under a figure whose whole claim is the shape.
    # **Legend in the north-east, one column, PI 2026-11-04.** In the lower
    # left it ran across the damping tail and both annotations. The top of
    # the shared axis is lifted so that the stacked legend sits above every
    # curve, CAMB's first peak included, instead of on one.
    top = max(float(np.max(c)) for c in curves.values())
    for ax in axes:
        ax.set_xscale("log")
        ax.set_xlabel(r"multipole $\ell$")
        ax.set_ylim(top=1.6 * top)
        ax.legend(fontsize=6.4, frameon=False, loc="upper right", ncol=1,
                  handlelength=2.2, borderaxespad=0.4)
    # The first-peak marker stops just above the curves, so it no longer runs
    # through the legend in the space the lifted axis leaves for it.
    if np.isfinite(ours):
        lo, hi = axes[0].get_ylim()
        axes[0].axvline(ours, ymax=(1.05 * top - lo) / (hi - lo),
                        color=INK["muted"], lw=0.8, ls=SERIES_DASH[4], zorder=1)
    fig.tight_layout()
    written = save_figure(fig, STEM, VERSION)
    if STEM != "f9-acoustic-spectrum":
        # V14: a control does not enter figures/. The pair is moved rather
        # than save_figure being taught a second destination -- one writer,
        # one rule.
        moved = []
        for path in written:
            dest = ROOT / "diagnostics" / path.name
            dest.parent.mkdir(exist_ok=True)
            path.replace(dest)
            moved.append(dest)
        written = moved
    for path in written:
        print(f"wrote {path.relative_to(ROOT)}")

    return 0


def readings(ells: np.ndarray, curves: dict, frames: dict) -> tuple[dict, dict]:
    r"""The first peaks and the frame gaps the figure prints, from the curves.

    **One definition for both branches, and it reads the recorded CSV.** The
    compute branch used to derive these from the numbers in memory and the
    replot branch from the CSV, and the two disagreed twice: the replot
    weighted the $D_\ell$ shape by $\ell(\ell+1)$ a second time, moving the
    printed first peak from 189 to 278, and a CSV at ten figures reads a frame
    gap of $3.5\times10^{-14}$ as zero. Both branches now draw from what the
    CSV holds, written to seventeen figures, so a replot is the figure.
    """
    peaks = {n: first_peak(ells, c) for n, c in curves.items()}
    gaps = {label: (np.abs(frames[label]["cdm"] - frames[label]["newtonian"])
                    / np.abs(frames[label]["cdm"]))
            for label, _, _, _ in BACKGROUNDS}
    return peaks, gaps


def load_csv() -> tuple[np.ndarray, dict, dict]:
    """Re-read what the expensive half already produced.

    **The computation and the picture are separable and must stay that way.**
    Two plotting bugs --- a dash tuple and a palette key --- each surfaced after
    the last number had been produced, and the first of them threw the numbers
    away. `--replot` exists so the third one costs seconds.
    """
    path = ROOT.joinpath(*CSV_PATH_REL)
    rows = [r for r in csv.reader(path.open(encoding="utf-8"))
            if r and not r[0].startswith("#")]
    header, body = rows[0][1:], np.array([[float(v) for v in r] for r in rows[1:]])
    ells = body[:, 0].astype(int)
    columns = {name: body[:, i + 1] for i, name in enumerate(header)}
    frames = {label: {frame: columns[f"{label}|{frame}"]
                      for frame in ("cdm", "newtonian")}
              for label, _, _, _ in BACKGROUNDS}
    curves = {label: frames[label]["cdm"] for label, _, _, _ in BACKGROUNDS}
    curves.update({n: columns[n] for n in ("CAMB", "CLASS")})
    return ells, curves, frames


def main() -> int:
    global ELLS, STEM, CSV_PATH_REL
    print("F9  the normalised angular spectrum with the acoustic peaks")
    print(f"    ells {ELLS.min()}..{ELLS.max()} ({ELLS.size}), "
          f"k to {K_MAX:.0f}, f_2 = {F2_DEFAULT}; the k grid is derived per "
          f"background (T-56) and the")
    print("    line-of-sight weight is stated, not defaulted (T-57, A-1).")

    # **`--b-slot-repair` --- finding T-88, and it is a DIAGNOSTIC switch.**
    # With it on, C_1's gravitational half takes W = e^-kappa, its Thomson half
    # takes g = V carrying (vhat_B + C_2) TOGETHER (T-82's boost-invariant
    # pair), and the missing +k Int W M j_l' bulk slot is supplied.
    #
    # **What to expect, stated before the run so the output cannot be read
    # charitably.** D14 measures the repair closing the frame gap by up to four
    # orders at l >= 50 for k <~ 60, and doing NOTHING at k = 300, where it
    # rewrites the Newtonian column by 7x on PLANCK. F9 integrates to k = 1500.
    # **So the peaks should improve and the damping tail should be WRONG.** A
    # tail that comes out right falsifies T-88's account rather than confirming
    # it, and that is the point of saying so here rather than afterwards.
    #
    # The figure this produces is a control and does not enter `figures/` as a
    # release artefact --- decision **V14**, a control is not evidence.
    # **`--candidate`, 2026-10-24. The missing step, and it is why F9 has not
    # moved since 21 October.**
    #
    # Everything measured since then sits behind a control that is OFF in the
    # released path, so F9 draws a configuration none of the week's work has
    # touched. D24-D29 report ell_peak and median k; **no instrument reports
    # the PLATEAU or the SECONDARY PEAKS**, and those are two of the three
    # morphology failures. Only the figure shows them.
    #
    # This draws the best configuration measured at RELEASED kappa'' --- CDM
    # first peak 0.869 ell_A against the released 0.030 --- across the full
    # k = 1500 grid, so the plateau and the tail are in the picture.
    #
    # **It is a control and does not enter `figures/`** (V14). The frames
    # disagree by 3.1x at the peak in this configuration, so it is not a
    # repair and must not be drawn as one.
    if "--candidate" in sys.argv:
        from functions.spectra import two_frame as _tf
        _tf.BULK_SOURCE_CONTROLS = dict(
            slot_weight_split=True, thomson_boundary_and_vdot=True,
            boundary_weight_w=True)
        STEM = "d31-f9-candidate"
        CSV_PATH_REL = ("diagnostics", "d31-f9-candidate.csv")
        print("    **CANDIDATE CONFIGURATION** -- slot_weight_split + "
              "thomson_boundary_and_vdot + boundary_weight_w, at released "
              "kappa''. Diagnostic run; not a release artefact.")
        print("    Watch the PLATEAU and the SECONDARY PEAKS: no gate "
              "measures either, and they are two of the three failures.")

    # **`--split-by-parts`, 2026-10-26. P1-T's repair at F9's resolution, and
    # it has never been drawn.**
    #
    # D34 scored the repair on four scalars at K_MAX = 460 and ELLS to 340.
    # That is enough to say the peak moved and the bump fell; it cannot show
    # the PLATEAU, the SECONDARY PEAKS or the DAMPING TAIL, which are the
    # morphology. **T-157** then found that the repair takes the Newtonian
    # frame from having no acoustic maximum at all to having one, and brings
    # the two frames' plateau bump from a factor of 14--33 apart to 4--16%
    # --- measured on D34's coarse grid and never seen as a picture.
    #
    # This draws it across the full k = 1500 grid in both frames. **It is a
    # control and does not enter `figures/`** (V14): the Einstein--de Sitter
    # null control of D34 still fails and T-155's 8% residue is open, so this
    # is what the repair looks like, not a claim that it is right.
    if "--split-by-parts" in sys.argv:
        from functions.spectra import two_frame as _tf
        _tf.BULK_SOURCE_CONTROLS = dict(split_by_parts=True,
                                        by_parts_weight_terms=True)
        STEM = "d37-f9-split-by-parts"
        CSV_PATH_REL = ("diagnostics", "d37-f9-split-by-parts.csv")
        print("    **SPLIT BY-PARTS (P1-T, T-154)** with the C_2 partners "
              "carried. Diagnostic run; not a release artefact.")
        print("    Watch the NEWTONIAN column: released it has no acoustic "
              "maximum at all (T-157).")

    # **`bracket_all_at_w` through a full spectrum, which nothing has ever
    # done.** P1-T registered this on 31 October as the falsifier for *why
    # there is no peak series*: the flag exists, D29, D32 and D36 exercise it,
    # and **no run has carried it through a C_l**. D36 scores it on two
    # numbers per background and those two numbers are the reason to look:
    #
    #     PLANCK, cdm       released    bracket_at_w     CAMB
    #     first peak / l_A    0.997        0.688         0.772
    #     bump D_7/D_30       8.82         0.266         0.779
    #
    # The released path puts the first peak at the UNDRIVEN position and the
    # plateau 11x high; this weighting moves the peak inside the
    # pre-registered [0.55, 0.80] and the plateau down by a factor of 33. It
    # also gives the Newtonian frame an acoustic maximum where released has
    # none at all.
    #
    # **What D36 cannot say is whether a SERIES appears**, because it reports
    # the first peak and one plateau sample and nothing between. That is the
    # whole question, and it needs the full k = 1500 grid.
    #
    # Control, not a release artefact (V14), for the same reason
    # `--split-by-parts` is: T-143 measured why this cannot be the repair as
    # it stands. This is what the weighting looks like carried all the way,
    # not a claim that it is right.
    if "--bracket-all-at-w" in sys.argv:
        from functions.spectra import two_frame as _tf
        # Character for character D36's `bracket_at_w` entry, so the picture
        # and the table cannot be of different configurations.
        _tf.BULK_SOURCE_CONTROLS = dict(bracket_all_at_w=True,
                                        by_parts_weight_terms=True)
        STEM = "d43-f9-bracket-all-at-w"
        CSV_PATH_REL = ("diagnostics", "d43-f9-bracket-all-at-w.csv")
        print("    **BRACKET ALL AT W (B-17 (i), T-143)** --- P1-T's "
              "registered falsifier for the absent peak series.")
        print("    PRE-REGISTERED: D36 puts the first peak at 0.688 l_A here "
              "against 0.997 released.")
        print("    A SERIES means secondaries were suppressed by the weight. "
              "ONE peak means the weight")
        print("    fixes the position and not the series, and the next "
              "question is upstream of it.")

    if "--b-slot-repair" in sys.argv:
        from functions.spectra import two_frame as _tf
        _tf.B_SLOT_REPAIR = True
        STEM = "d15-f9-b-slot-repair"
        CSV_PATH_REL = ("diagnostics", "d15-f9-b-slot-repair.csv")
        print("    **B-SLOT REPAIR ON (T-88)** --- diagnostic run. Expect the "
              "peaks to improve and the")
        print("    damping tail to be wrong above k ~ 100; see D14.")

    if "--replot" in sys.argv:
        cached = ROOT.joinpath(*CSV_PATH_REL)
        stamped = ""
        if cached.exists():
            for line in cached.read_text(encoding="utf-8").splitlines():
                if line.startswith("# sources:"):
                    stamped = line.split(":", 1)[1].strip()
                    break
        current = source_fingerprint()
        if stamped != current:
            print(f"    FAIL  the cached CSV was produced by different code "
                  f"(stamped {stamped or 'nothing'}, this tree {current}).")
            print("          --replot cannot redraw numbers it did not compute.")
            print("          Run `python scripts/figure_f9_acoustic_spectrum.py`")
            print("          with no arguments to recompute. Finding T-54.")
            return 1
        ells, curves, frames = load_csv()
        peaks, gaps = readings(ells, curves, frames)
        print("    replotting from outputs/f9-acoustic-spectrum.csv")
        return draw(curves, peaks, frames, gaps)

    # **Per-background resumption --- finding T-152.** F9 is three
    # backgrounds at 45-80 minutes each and wrote its CSV only at the end, so
    # a container restart at any point cost the whole run. It did, on
    # 2026-10-25, five hours in. `_resumable.Checkpoint` was built for exactly
    # this (T-127) and had been applied to the diagnostics and not to the one
    # run long enough to need it most.
    #
    # Each background's two frames are flushed and fsync'd the moment that
    # background completes, keyed on the background label AND the source
    # fingerprint, so a rerun after a code change recomputes rather than
    # resuming onto numbers a different tree produced --- T-54's rule applied
    # to the partial file as well as to the finished one.
    from _resumable import Checkpoint

    part = Checkpoint(ROOT / "diagnostics" / f"{STEM}-partial.csv",
                      ("fingerprint", "ell", "cdm", "newtonian"))
    stamp = source_fingerprint()
    done: dict[str, dict[str, np.ndarray]] = {}
    for row in part.all():
        if row.get("fingerprint") != stamp:
            continue
        d = done.setdefault(row["configuration"], {"cdm": [], "newtonian": []})
        d["cdm"].append(float(row["cdm"]))
        d["newtonian"].append(float(row["newtonian"]))

    curves, peaks, frames, gaps = {}, {}, {}, {}
    for label, background, omega_b_h2, hubble_h in BACKGROUNDS:
        if label in done and len(done[label]["cdm"]) == ELLS.size:
            both = {n: np.array(done[label][n]) for n in ("cdm", "newtonian")}
            print(f"    {label:26s} [resumed from "
                  f"{STEM}-partial.csv]", flush=True)
        else:
            both = spectrum(background, omega_b_h2, hubble_h)
            # At full precision: the two frames agree to 1e-14, so a resumed
            # background kept at ten digits read a frame gap of zero.
            for i, l in enumerate(ELLS):
                part.add(label, fingerprint=stamp, ell=int(l),
                         cdm=repr(float(both['cdm'][i])),
                         newtonian=repr(float(both['newtonian'][i])))
        frames[label] = {n: shape(ELLS, cl) for n, cl in both.items()}
        curves[label] = frames[label]["cdm"]
        # **Peaks are found on D_l, drawn on C_l.** The acoustic peak
        # positions and l_A are D_l statements; the first maximum of C_l
        # is not the first acoustic peak. Mixing the two would move every
        # reported peak by order l_A/2.
        peaks[label] = first_peak(ELLS, shape_d(ELLS, both["cdm"]))
        gaps[label] = (np.abs(frames[label]["cdm"] - frames[label]["newtonian"])
                       / np.abs(frames[label]["cdm"]))
        where = (f"l={peaks[label]:.1f}" if np.isfinite(peaks[label])
                 else "NONE above l=30 -- the curve has no interior maximum")
        print(f"    {label:26s} first peak {where};  frame gap "
              f"median {np.median(gaps[label]):.1e} worst {gaps[label].max():.1e}")

    for name in ("camb", "class"):
        ell_ref, cl_ref = reference(name)
        s = np.interp(ELLS, ell_ref, shape(ell_ref, cl_ref))
        curves[name.upper()] = s
        peaks[name.upper()] = first_peak(
            ELLS, np.interp(ELLS, ell_ref, shape_d(ell_ref, cl_ref)))
        found = peaks[name.upper()]
        print(f"    {name.upper():26s} first peak at "
              + (f"l={found:.1f}" if np.isfinite(found) else "NONE above l=30"))

    # **The data lands before the picture does.** A dash-style type error
    # once threw away three backgrounds of computation at the plotting
    # call, forty-five minutes after the last number was produced. The
    # CSV is the expensive artefact; the figure is cheap and redrawable.
    out = ROOT.joinpath(*CSV_PATH_REL)
    with out.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("# shape, D_l renormalised at l=30, both frames. "
                 "CAMB and CLASS are context (S4c).\n")
        # The code that made these numbers, so `--replot` cannot redraw a
        # spectrum some other version of this bundle computed --- T-54.
        fh.write(f"# sources: {source_fingerprint()}\n")
        cols = [(f"{b[0]}|{frame}", frames[b[0]][frame])
                for b in BACKGROUNDS for frame in ("cdm", "newtonian")]
        cols += [(n, curves[n]) for n in ("CAMB", "CLASS")]
        fh.write("ell," + ",".join(c.replace(",", ";") for c, _ in cols) + "\n")
        for i, l in enumerate(ELLS):
            fh.write(f"{int(l)}," + ",".join(f"{v[i]:.17e}" for _, v in cols) + "\n")
    print(f"wrote {out.relative_to(ROOT)}")
    # The partial is scratch and its job is done the moment the real CSV
    # exists. Leaving it would put a second, stale copy of the spectrum in
    # `diagnostics/` for `check_release_hygiene` to flag as an unproduced
    # build artefact -- which is what it would be.
    part.path.unlink(missing_ok=True)

    # The figure is drawn from the CSV just written, as `--replot` draws it.
    ells, curves, frames = load_csv()
    peaks, gaps = readings(ells, curves, frames)
    return draw(curves, peaks, frames, gaps)


if __name__ == "__main__":
    sys.exit(main())
