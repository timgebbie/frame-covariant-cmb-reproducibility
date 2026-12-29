#!/usr/bin/env python3
r"""F10 --- the angular autocorrelation as it forms: $C_\ell(\eta)$, a surface.

**The PI's figure, respecified 2026-10-25.** The first version of this file
drew six multipoles' accumulation against $\eta$ and called itself a surface.
**It was not one.** It sampled the surface along six lines of constant $\ell$
and threw the $\ell$ axis away, which is the axis the plateau and the acoustic
peaks live on. The question asked was *how the spectrum evolves through
conformal time*, and the answer to that is a spectrum at a sequence of times.

WHAT IT DRAWS
-------------
**(a) The autocorrelation at a sequence of conformal times.** $D_\ell$ against
$\ell$, one curve per epoch, from before decoupling through $\eta_\ast$ to
today. This is the picture the PI asked for in three parts --- *just before
decoupling, at decoupling, after decoupling* --- with the intermediate epochs
drawn so the three are read as a progression rather than as three facts.

**(b) The surface itself.** $C_\ell(\eta)/C_\ell(\eta_0)$ over the full
$(\ell,\eta)$ plane. Where panel (a) is read along $\ell$, this is read along
$\eta$: a correct assembly has structure in the upper band, where the late
integrated Sachs--Wolfe effect deposits power at low $\ell$ long after the
visibility has closed.

WHY A SPECTRUM AT EACH TIME AND NOT A FRACTION
----------------------------------------------
A normalised fraction answers *"how much of this multipole is in place?"* and
cannot answer *"what shape is the spectrum right now?"*. The plateau is a
statement about $\ell$-dependence at fixed $\eta$, so it is invisible to any
per-$\ell$ normalisation --- which is what the first version of this figure
did, and why it could show the defect only as a flat line rather than as the
missing shape.

THE LOWER LIMIT IS NOT $\eta_\ast$
----------------------------------
The line of sight runs from the **recombination start** (T-58), not from
$\eta_\ast$, so *before decoupling* is a real epoch here with real
accumulation in it rather than an empty panel. The first slice is the grid's
own floor and the curve there is what the integral has built by then. The
integral is the supplement's eq:assembly-invariant with Paper 1's source signs:
each slot is accumulated to each slice, and the $\eta_0$ column is the
full integral.

GATE
----
The $\eta_0$ column must reproduce the released quadrature --- it is the same
integral, decomposed. Asserted at $10^{-9}$.

``--replot``
------------
The accumulation lands in `outputs/f10-formation-surface.csv`, stamped with a
digest of the code that produced it, and ``--replot`` refuses to redraw
numbers this tree did not compute (**T-54**, **T-129**).
"""
from __future__ import annotations

import hashlib
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from functions.background.flrw import (  # noqa: E402
    PLANCK_H, PLANCK_MODEL, PLANCK_MODEL_PHOTONS, PLANCK_N_S, PLANCK_OMEGA_B_H2)
from functions.plotting.style import (  # noqa: E402
    INK, SERIES, SERIES_DASH, save_figure, use_house_style)
from functions.spectra.bessel_table import BesselTable  # noqa: E402
from functions.spectra.decoupling import F2_DEFAULT  # noqa: E402
from functions.spectra.integral_solution import required_multipoles  # noqa: E402
from functions.spectra.pipeline import primordial_power, required_k_points  # noqa: E402
from functions.spectra.transfer import shape_parameter  # noqa: E402
from functions.spectra.line_of_sight import kernel_set, three_slots  # noqa: E402
from functions.spectra.two_frame import (  # noqa: E402
    build_environment, covariant_coefficient_sets, line_of_sight_inputs)

from _fingerprint import source_fingerprint as _digest  # noqa: E402

#: The release that last changed what this figure shows. T-191's one kappa
#: does not move it: at k_max = 400 the line-of-sight grid is the recombination
#: grid's own 8000 points, where the weights were already one function.
VERSION = "v1.3.0"
STEM = "f10-formation-surface"
CSV = ROOT / "outputs" / "f10-formation-surface.csv"

#: The $\ell$ axis, and it must carry the plateau AND the first peak or the
#: figure cannot show the thing it is about. Dense below 30 where the plateau
#: is a shape, then stepping to past the first acoustic peak.
ELLS = np.unique(np.concatenate([
    np.array([2, 3, 4, 5, 7, 9, 12, 16, 20, 25, 30]),
    np.arange(40, 301, 20)]))

#: 400 reaches $\ell=300$ on PLANCK with room. Not F9's 1500: the damping
#: tail is F9's subject and it arrives with everything else.
K_MAX = 400.0

#: The potential both slots read, and the title. F10 keeps the released one.
POTENTIAL = "released"
TITLE = "F10  the angular autocorrelation as it forms — Planck 2018, CDM frame"

#: **F11 is this figure with the radiation era solved: `--radiation-era`.**
#: v1.4.0's lead figure, in the PI's plan of 2026-11-04. Both slots read the
#: potential solved through the radiation era (sec:a3-construction), and the
#: axis runs to $\ell=910$ with $k_{\max}$ at F9's 1500, so the modes that build
#: the second and third maxima are present. That axis is the one `--high-res`
#: added on 2026-10-26 at the PI's request; its one run, on (102), found the
#: secondaries absent, and its outputs left the tree with (102). It writes its
#: own stem and CSV, and the release route replots it as it does F10.
if "--radiation-era" in sys.argv:
    ELLS = np.unique(np.concatenate([
        np.array([2, 3, 4, 5, 7, 9, 12, 16, 20, 25, 30]),
        np.arange(40, 301, 10),
        np.arange(310, 921, 15)]))
    K_MAX = 1500.0
    POTENTIAL = "solved"
    VERSION = "v1.4.0"
    STEM = "f11-formation-surface"
    CSV = ROOT / "outputs" / "f11-formation-surface.csv"
    TITLE = ("F11  the angular autocorrelation as it forms, the radiation era "
             "solved — Planck 2018, CDM frame")

#: **Low granulation in time, as the PI specified.** Fourteen epochs is
#: enough to read a progression and few enough that each curve is
#: distinguishable in panel (a).
N_SLICES = 14

#: The filled levels and the subset that carries a labelled line.
#: **Twenty-one filled levels and five labelled**, chosen so the eye reads
#: *when each fifth of the power arrives* rather than estimating a grey ramp
#: against a colourbar. 0.99 is included deliberately: the whole question the
#: panel answers is whether anything arrives after the visibility closes, and
#: the difference between 0.99 and 1.00 is the entire late integrated
#: Sachs--Wolfe budget.
LEVELS = np.linspace(0.0, 1.0, 21)
LABELLED = (0.25, 0.50, 0.75, 0.90, 0.99)

FRAME = "cdm"
FRAMES = ("newtonian", "cdm")

#: The three the PI named, located once the grid exists and annotated by
#: name rather than by number, because *"at decoupling"* is the physical
#: statement and $\eta_\ast=0.0606$ is not.
NAMED = ("just before decoupling", "at decoupling", "after decoupling")


def _accumulate():
    r"""$C_\ell$ at every slice, for both frames. One pass in $k$."""
    # F11, on the released route, carries the neutrinos (v1.8.0); F10's released
    # potential is a predecessor's route and stays on v1.7.0's photons-only Planck.
    bg = PLANCK_MODEL if POTENTIAL == "solved" else PLANCK_MODEL_PHOTONS
    env = build_environment(
        K_MAX, omega_m=bg.omega_m,
        omega_lambda=bg.omega_lambda, omega_r=bg.omega_r, nu_fraction=bg.nu_fraction,
        omega_b_h2=PLANCK_OMEGA_B_H2,
        transfer_gamma=shape_parameter(bg.omega_m, PLANCK_H),
        hubble_h=PLANCK_H, f_2=F2_DEFAULT, line_of_sight_weight="printed",
        acoustic_start="radiation era", potential=POTENTIAL, transition="a5")
    eta_star, eta_0 = float(env.eta_star), float(env.background.eta_0)
    floor = float(env.eta[0])

    # From the recombination START (T-58), through eta_*, to today. Linear
    # across recombination so the three named epochs are resolved, then
    # geometric so the free-streaming era is sampled at all.
    pre = np.linspace(floor, eta_star, 4)
    post = eta_star + np.geomspace(
        (eta_0 - eta_star) * 1e-4, eta_0 - eta_star, N_SLICES - 4)
    sl = np.concatenate([pre, post])

    k_com = np.linspace(0.05, K_MAX, required_k_points(K_MAX, eta_0 - eta_star))
    needed = required_multipoles(ELLS)
    table = BesselTable.build(
        ell_max=int(needed.max()), ells=needed,
        x_max=float(k_com.max() * (eta_0 - floor)) + 20.0)
    power = primordial_power(k_com, n_s=PLANCK_N_S, amplitude=1.0)

    acc = {f: np.zeros((ELLS.size, sl.size)) for f in FRAMES}
    gate, dk = 0.0, k_com[1] - k_com[0]
    # **Checkpointed per mode, as F9 is (T-187).** On the solved potential the
    # accumulation is the better part of an hour, longer than the container
    # is reliably kept. The key names the code and the configuration, and the
    # file lives outside the tree, so a run resumes only from itself.
    config = repr((POTENTIAL, float(K_MAX), tuple(int(l) for l in ELLS),
                   int(N_SLICES), int(k_com.size)))
    key = hashlib.sha256((_digest(__file__) + config).encode("utf-8")).hexdigest()[:16]
    cache = Path(os.environ.get("F10_MODE_CACHE", tempfile.gettempdir())) \
        / f"{STEM}-modes-{key}.npz"
    start = 0
    if cache.exists():
        try:
            with np.load(cache) as held:          # closed before any replace (T-220)
                if held["cdm"].shape == acc["cdm"].shape:
                    acc = {f: held[f].copy() for f in FRAMES}
                    start, gate = int(held["done"]), float(held["gate"])
                print(f"      resuming at mode {start} of {k_com.size} ({cache.name})",
                      flush=True)
        except Exception as exc:     # a bad cache is a recompute, not an error
            print(f"      mode cache unreadable ({exc}); recomputing")
            start = 0
    for j, k in enumerate(k_com):
        if j < start:
            continue
        kern = kernel_set(ELLS, float(k), eta=env.eta, eta_0=eta_0, table=table)
        for f, cs in zip(FRAMES, covariant_coefficient_sets(float(k), env)):
            sources, damping = line_of_sight_inputs(float(k), cs, env)
            res = three_slots(kern, sources, eta_slices=sl)
            full = res.transfer(damping)
            laid = res.partial_transfer(damping)
            # The gate, against the largest transfer at this k (T-158): the
            # eta_0 column must be the full integral, not a second one.
            scale = max(float(np.max(np.abs(full))), 1e-300)
            gate = max(gate, float(np.max(np.abs(laid[:, -1] - full))) / scale)
            acc[f] += (k ** 2 * power[j]) * laid ** 2 * dk
        if (j + 1) % 100 == 0 or j + 1 == k_com.size:
            tmp = cache.with_suffix(".tmp.npz")
            np.savez(tmp, done=j + 1, gate=gate, **acc)
            os.replace(tmp, cache)   # atomic: a kill mid-write keeps the old
        if j % 200 == 0:
            print(f"      k {k:7.1f} of {K_MAX:.0f}", flush=True)
    return acc, sl, eta_star, eta_0, floor, gate


def _late_share(a, sl, eta_star, eta_0) -> np.ndarray:
    """Fraction of today's C_l laid down after the visibility has closed."""
    x = (sl - eta_star) / (eta_0 - eta_star)
    return np.array([1.0 - float(np.interp(0.01, x, a[i] / a[i, -1]))
                     if a[i, -1] > 0 else 0.0 for i in range(a.shape[0])])


def _write_csv(acc, sl, eta_star, eta_0, floor):
    import csv as _csv

    with CSV.open("w", newline="", encoding="utf-8") as fh:
        fh.write(f"# sources: {_digest(__file__)}\n")
        fh.write(f"# eta_star {eta_star:.9e}  eta_0 {eta_0:.9e}  "
                 f"floor {floor:.9e}\n")
        w = _csv.writer(fh, lineterminator="\n")
        w.writerow(["frame", "ell", "eta", "c_ell"])
        for f in FRAMES:
            for i, l in enumerate(ELLS):
                for j, e in enumerate(sl):
                    w.writerow([f, int(l), f"{e:.9e}", f"{acc[f][i, j]:.9e}"])


def _read_csv():
    import csv as _csv

    with CSV.open(newline="", encoding="utf-8") as fh:
        stamped = fh.readline()
        meta = fh.readline().split()
        rows = list(_csv.DictReader(fh))
    stamped = (stamped.split(":", 1)[1].strip()
               if stamped.startswith("# sources:") else "")
    if stamped != _digest(__file__):
        raise SystemExit(
            f"    FAIL  the cached CSV was produced by different code "
            f"(stamped {stamped or 'nothing'}, this tree {_digest(__file__)}).\n"
            "          --replot cannot redraw numbers it did not compute.\n"
            "          Rerun with no arguments. Finding T-54.")
    eta_star, eta_0, floor = float(meta[2]), float(meta[4]), float(meta[6])
    sl = np.array(sorted({float(r["eta"]) for r in rows}))
    acc = {f: np.zeros((ELLS.size, sl.size)) for f in FRAMES}
    idx = {float(e): j for j, e in enumerate(sl)}
    ell_idx = {int(l): i for i, l in enumerate(ELLS)}
    for r in rows:
        acc[r["frame"]][ell_idx[int(r["ell"])], idx[float(r["eta"])]] = \
            float(r["c_ell"])
    return acc, sl, eta_star, eta_0, floor


def _d_ell(c):
    return ELLS * (ELLS + 1.0) * c / (2.0 * np.pi)


def _draw(acc, sl, eta_star, eta_0, floor):
    use_house_style()
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.6))

    # --- (a) the autocorrelation at a sequence of epochs -------------------
    ax = axes[0]
    a = acc[FRAME]
    final = _d_ell(a[:, -1])
    norm = np.max(final) if np.max(final) > 0 else 1.0
    # The three the PI named, plus the rest as context.
    i_before, i_at = 1, 3
    for j, e in enumerate(sl):
        d = _d_ell(a[:, j]) / norm
        if not np.any(d > 0):
            continue
        if j == i_before:
            kw = dict(color=SERIES[1], linestyle=SERIES_DASH[2], lw=1.7,
                      label="just before decoupling", zorder=5)
        elif j == i_at:
            kw = dict(color=SERIES[1], linestyle=SERIES_DASH[1], lw=2.0,
                      label=r"at decoupling, $\eta_\ast$", zorder=6)
        elif j == sl.size - 1:
            kw = dict(color=SERIES[1], linestyle=SERIES_DASH[3], lw=2.0,
                      label=r"today, $\eta_0$", zorder=6)
        else:
            kw = dict(color=SERIES[4], lw=0.8, alpha=0.9, zorder=2)
        ax.plot(ELLS, d, **kw)
    ax.set_xscale("log")
    ax.set_xlabel(r"$\ell$", fontsize=9)
    ax.set_ylabel(r"$D_\ell$, normalised to its maximum today", fontsize=8.5)
    ax.set_title("(a)  the autocorrelation, epoch by epoch", fontsize=9)
    ax.legend(fontsize=7, frameon=False, loc="upper left")

    # --- (b) the surface ---------------------------------------------------
    ax = axes[1]
    with np.errstate(invalid="ignore", divide="ignore"):
        frac = a / np.where(a[:, -1:] > 0, a[:, -1:], np.nan)
    x = (sl - eta_star) / (eta_0 - eta_star)
    # A symlog abscissa: recombination is a sliver of the span and a linear
    # axis would spend the panel on free streaming, where nothing is added.
    #
    # **Filled contours, not `pcolormesh` --- the PI's respecification,
    # 2026-10-27.** The top-down mesh spent most of its area rendering a
    # plateau at $1.0$, with every gradient the figure is about crammed into
    # one narrow band beside $\eta_\ast$. A grey ramp also makes *when* each
    # fraction arrives something the reader has to estimate against a
    # colourbar.
    #
    # Contours put ink where the gradient is and nowhere else, and the
    # labelled lines let the panel **state** its fractions instead of
    # requiring them to be read off a scale. A 3-D surface was considered and
    # rejected for the same reason the mesh failed: a flat tabletop with a
    # cliff at one edge spends the plot on the region where nothing happens,
    # and any viewing angle that shows the cliff hides part of it.
    # **Clipped at the data's ceiling, not at 1 (T-197).** Where the late
    # term cancels part of what recombination laid down, a multipole holds
    # more than today's value in between, and a ceiling at 1 hid it.
    top = max(1.0, float(np.nanmax(frac)))
    levels = LEVELS if top <= 1.0 else np.append(
        LEVELS, np.arange(LEVELS[-1] + 0.05, top + 0.05, 0.05))
    field = np.clip(frac, 0.0, levels[-1])
    mesh = ax.contourf(x, ELLS, field, levels=levels,
                       cmap="Greys", vmin=0.0, vmax=levels[-1], extend="neither")
    lines = ax.contour(x, ELLS, field, levels=LABELLED,
                       colors=INK["primary"], linewidths=0.7)
    ax.clabel(lines, fmt=lambda v: f"{v:.2f}", fontsize=6.5, inline=True)
    ax.set_xscale("symlog", linthresh=1e-4)
    ax.set_yscale("log")
    ax.axvline(0.0, color=INK["grid"], lw=0.8)
    ax.set_xlabel(r"$(\eta-\eta_\ast)/(\eta_0-\eta_\ast)$", fontsize=9)
    ax.set_ylabel(r"$\ell$", fontsize=9)
    ax.set_title(r"(b)  $C_\ell(\eta)/C_\ell(\eta_0)$, the surface",
                 fontsize=9)
    cb = fig.colorbar(mesh, ax=ax, pad=0.02)
    cb.set_label("fraction of today's value" + (
        "; above 1 before the late term cancels it" if top > 1.0 else ""),
        fontsize=7.5)
    cb.ax.tick_params(labelsize=7)

    fig.suptitle(TITLE, fontsize=10)
    # **The reading is computed, never typed** (T-161 was a typed sentence
    # that drifted from its own picture). The late share is the fraction of
    # today's C_l that arrives after (eta - eta_*) = 0.01 (eta_0 - eta_*),
    # when the visibility has closed.
    late = _late_share(acc[FRAME], sl, eta_star, eta_0)
    low = float(late[int(np.argmin(np.abs(ELLS - 2)))])
    high = float(np.max(np.abs(late[ELLS >= 30])))
    # Signed: since the one radiation-era start the late term at l = 2
    # cancels power rather than depositing it, and "deposits -32%" said so
    # badly.
    late_c2 = (f"still deposits {low:.0%} of today's $C_2$" if low >= 0.0
               else f"removes {-low:.0%} of today's $C_2$, which stood that "
                    f"much higher as the visibility closed")
    fig.text(0.5, 0.015,
             f"After the visibility closes the integrated Sachs–Wolfe term "
             f"{late_c2}; above $\\ell=30$ at most {high:.0%} of any "
             f"multipole arrives that late.",
             ha="center", fontsize=7.5, color=INK["muted"])
    fig.tight_layout(rect=(0, 0.055, 1, 0.94))
    return fig


def main() -> int:
    print(__doc__.split("WHAT IT DRAWS")[0])
    if "--replot" in sys.argv:
        print(f"    replotting from {CSV.relative_to(ROOT)}")
        for p in save_figure(_draw(*_read_csv()), STEM, VERSION):
            print(f"    wrote {p.relative_to(ROOT)}")
        return 0

    acc, sl, eta_star, eta_0, floor, gate = _accumulate()
    print(f"\n    GATE  eta_0 column vs the released quadrature: "
          f"worst rel {gate:.2e}  {'PASS' if gate < 1e-9 else '**FAIL**'}")
    if gate >= 1e-9:
        print("    The accumulation does not decompose the released integral; "
              "nothing is written.")
        return 1

    # The reading, printed so it is in the log as well as in the picture.
    late = _late_share(acc[FRAME], sl, eta_star, eta_0)
    for l, share in zip(ELLS, late):
        print(f"    late share  l={int(l):4d}  {share:+.4f}")

    _write_csv(acc, sl, eta_star, eta_0, floor)
    print(f"    wrote {CSV.relative_to(ROOT)}")
    # Drawn from the CSV just written, exactly as `--replot` draws it, so the
    # release route's replot reproduces the figure rather than approximating it.
    for p in save_figure(_draw(*_read_csv()), STEM, VERSION):
        print(f"    wrote {p.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
