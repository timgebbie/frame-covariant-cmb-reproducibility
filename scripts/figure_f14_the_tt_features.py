#!/usr/bin/env python3
r"""F14: the temperature spectrum's features, and what each release did to the spectrum.

Drawn each release from D61's record (the TT feature ledger), never from a computation of its own.

- **(a)** the current release's unlensed $D_\ell$ on Planck with the ledger's features marked:
  the plateau's band, $2\le\ell\le10$; the maxima and the troughs the shared prominence rule
  reads, at their parabola vertices; equality's multipole $\ell_{\rm eq}$; and the acoustic
  scale's multiples $m\ell_A$ along the top, so each peak's phase is its distance from its tick.
  The lensed spectrum and the matched CAMB set are drawn beside it, CAMB as a check.
- **(b)** each release's spectrum over its predecessor's, and v1.8.0's two recorded steps,
  the neutrinos' density and then their free streaming, as a percentage change.

Every number is D61's stamped record; its stamp is checked against D61's sources first (T-54).
"""

from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import diagnostic_d61_the_tt_features as d61  # noqa: E402
from _fingerprint import source_fingerprint as _digest  # noqa: E402
from figure_f12_principal_figure import check_furniture  # noqa: E402

from functions.plotting.style import INK, SERIES, SERIES_DASH, save_figure, use_house_style  # noqa: E402

STEM, VERSION = "f14-the-tt-features", "v1.9.0"
D61_SCRIPT = ROOT / "scripts" / "diagnostic_d61_the_tt_features.py"
#: F12's validated set, light surface: the features, then the two steps.
FEATURE, STEP_ONE, STEP_TWO = "#2a78d6", "#eb6834", "#1baf7a"
FLOOR = "#d6d5cf"
#: The matched comparator drawn beside each release, by the release's model.
MATCHED = {"PLANCK_PHOTONS": "CAMB, N_eff = 0", "PLANCK": "CAMB, N_eff = 3.044"}
#: The multipole axis: logarithmic over the plateau, to `JOIN`, and linear above it, so the
#: plateau and the acoustic series are both legible (the share of the width the plateau takes).
JOIN, LOG_SHARE = 30.0, 0.24
TICKS = (2, 5, 10, 30, 200, 400, 600, 800, 1000)


def _forward(x):
    x = np.asarray(x, dtype=float)
    span = math.log(JOIN / 2.0)
    low = LOG_SHARE * np.log(np.clip(x, 1e-9, None) / 2.0) / span
    high = LOG_SHARE + (1.0 - LOG_SHARE) * (x - JOIN) / (d61.RECOVERED - JOIN)
    return np.where(x < JOIN, low, high)


def _inverse(y):
    y = np.asarray(y, dtype=float)
    low = 2.0 * np.exp(y / LOG_SHARE * math.log(JOIN / 2.0))
    high = JOIN + (y - LOG_SHARE) / (1.0 - LOG_SHARE) * (d61.RECOVERED - JOIN)
    return np.where(y < LOG_SHARE, low, high)


def _multipole_axis(ax) -> None:
    ax.set_xscale("function", functions=(_forward, _inverse))
    ax.set_xlim(2, d61.RECOVERED)
    ax.set_xticks(TICKS)
    ax.set_xticklabels([str(t) for t in TICKS])
    # Where the axis turns from logarithmic to linear; a curve's slope breaks there with it.
    ax.axvline(JOIN, color=INK["muted"], linewidth=0.6, linestyle=SERIES_DASH[4], zorder=0)


def _spectra() -> dict[str, np.ndarray]:
    path = ROOT.joinpath(*d61.SPECTRA_REL)
    with path.open(encoding="utf-8") as fh:
        stamp = fh.readline().strip().removeprefix("# sources: ")
        if stamp != _digest(D61_SCRIPT):
            raise SystemExit(f"REFUSED: {path.name} carries {stamp} and D61's sources are "
                             f"{_digest(D61_SCRIPT)}: run D61 first (T-54).")
        fh.readline()
        rows = list(csv.reader(fh))
    head = rows[0]
    data = np.array([[float(x) for x in r] for r in rows[1:]])
    return {name: data[:, j] for j, name in enumerate(head)}


def draw() -> list[Path]:
    found, _ = d61.read_record()
    spectra = _spectra()
    ell = spectra["ell"]
    columns = [c for c in (*d61.RELEASES, "this tree") if f"{c} unlensed" in spectra]
    current = columns[-1]
    feats = found[(current, "Planck")]
    later = current == "this tree" or d61._version(current) >= d61._version(d61.PHOTONS_ONLY_BEFORE)
    model = "PLANCK" if later else "PLANCK_PHOTONS"
    label = current

    use_house_style()
    fig = plt.figure(figsize=(6.6, 7.0))
    top = fig.add_axes([0.11, 0.47, 0.86, 0.38])
    bot = fig.add_axes([0.11, 0.07, 0.86, 0.23])
    top._tag, bot._tag = "(a)", "(b)"

    # (a) the spectrum and its features.
    unl, lens = spectra[f"{current} unlensed"], spectra[f"{current} lensed"]
    top.axvspan(d61.PLATEAU[0], d61.PLATEAU[1], color=FLOOR, alpha=0.55, linewidth=0, zorder=0)
    top.plot(ell, spectra[MATCHED[model]], color=SERIES[3], linestyle=SERIES_DASH[2], linewidth=1.0,
             label=r"CAMB, matched, $N_{\rm eff}=" + MATCHED[model].split("= ")[1] + "$", zorder=2)
    top.plot(ell, lens, color=SERIES[2], linestyle=SERIES_DASH[3], linewidth=1.0,
             label=f"{label}, lensed", zorder=3)
    top.plot(ell, unl, color=SERIES[1], linewidth=1.5, label=f"{label}, unlensed, $1+3$ covariant",
             zorder=4)
    peaks = [m for m in d61.MAXIMA if f"ell_{m}" in feats and feats[f"ell_{m}"] <= d61.RECOVERED]
    troughs = [t for t in d61.TROUGHS if f"ell_{t}" in feats and feats[f"ell_{t}"] <= d61.RECOVERED]
    # One marker per artist: a marker series is one Line2D, and the furniture check reads it
    # as the polyline through its points.
    for i, m in enumerate(peaks):
        top.plot([feats[f"ell_{m}"]], [feats[f"D_{m}"]], linestyle="none", marker="o",
                 markersize=4.5, color=FEATURE, zorder=5,
                 label=r"maxima $\ell_m$ and troughs $\ell_{m+1/2}$" if i == 0 else None)
    for t in troughs:
        top.plot([feats[f"ell_{t}"]], [feats[f"D_{t}"]], linestyle="none", marker="o",
                 markersize=4.5, markerfacecolor=INK["surface"], markeredgecolor=FEATURE, zorder=5)
    for m in peaks:
        top.annotate(rf"$\ell_{m}={feats[f'ell_{m}']:.0f}$", (feats[f"ell_{m}"], feats[f"D_{m}"]),
                     xytext=(0, 7), textcoords="offset points", ha="center", va="bottom",
                     fontsize=7, color=FEATURE)
    for t in troughs:
        name = {1.5: r"\ell_{3/2}", 2.5: r"\ell_{5/2}", 3.5: r"\ell_{7/2}"}[t]
        top.annotate(rf"${name}={feats[f'ell_{t}']:.0f}$", (feats[f"ell_{t}"], feats[f"D_{t}"]),
                     xytext=(0, -9), textcoords="offset points", ha="center", va="top",
                     fontsize=7, color=FEATURE)
    ymax = 1.32 * max(float(np.max(unl)), float(np.max(spectra[MATCHED[model]])))
    top.set_ylim(0.0, ymax)
    top.axvline(feats["ell_eq"], color=INK["muted"], linestyle=SERIES_DASH[4], linewidth=0.9,
                zorder=1)
    top.text(feats["ell_eq"] * 0.93, 0.05 * ymax, rf"$\ell_{{\rm eq}}={feats['ell_eq']:.0f}$",
             ha="right", va="bottom", fontsize=7, color=INK["secondary"])
    top.text(math.sqrt(d61.PLATEAU[0] * d61.PLATEAU[1]), 0.05 * ymax,
             rf"$P={feats['P']:.0f}\,\mu$K$^2$", ha="center", va="bottom", fontsize=7,
             color=INK["secondary"])
    multiples = [m * feats["ell_A"] for m in range(1, 5) if m * feats["ell_A"] <= d61.RECOVERED]
    for x in multiples:
        top.plot([x, x], [0.965 * ymax, ymax], color=FEATURE, linewidth=1.0, zorder=5)
    top.text(0.99, 0.935, rf"ticks above: $m\ell_A$, $\ell_A={feats['ell_A']:.1f}$",
             transform=top.transAxes, ha="right", va="top", fontsize=7, color=FEATURE)
    _multipole_axis(top)
    top.set_ylabel(r"$D_\ell=\ell(\ell+1)C_\ell/2\pi$  [$\mu$K$^2$]")
    top.legend(loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, fontsize=7, handlelength=2.6)
    top.set_title(f"(a)  Planck, {label}: the features D61 reads", pad=34)

    # (b) each release over its predecessor, and v1.8.0's two steps.
    pairs = [(a, b) for a, b in zip(columns[:-1], columns[1:])]
    for i, (a, b) in enumerate(pairs):
        newest = i == len(pairs) - 1
        ratio = spectra[f"{b} unlensed"] / spectra[f"{a} unlensed"] - 1.0
        bot.plot(ell, 100.0 * ratio, color=SERIES[1] if newest else SERIES[3],
                 linestyle=SERIES_DASH[1] if newest else SERIES_DASH[3],
                 linewidth=1.4 if newest else 1.0, label=f"{b} over {a}")
    for (a, b), colour, text in ((("photons", "fluid"), STEP_ONE, "step 1, the density"),
                                 (("fluid", "free"), STEP_TWO, "step 2, the free streaming")):
        ratio = spectra[f"step: {b}"] / spectra[f"step: {a}"] - 1.0
        bot.plot(ell, 100.0 * ratio, color=colour, linewidth=1.0, label=f"v1.8.0's {text}")
    bot.axhline(0.0, color=INK["muted"], linewidth=0.7, zorder=0)
    _multipole_axis(bot)
    lo = min(float(np.min(l.get_ydata())) for l in bot.get_lines() if len(l.get_ydata()) > 2)
    hi = max(float(np.max(l.get_ydata())) for l in bot.get_lines() if len(l.get_ydata()) > 2)
    bot.set_ylim(lo - 0.08 * (hi - lo), hi + 0.08 * (hi - lo))
    bot.set_xlabel(r"multipole $\ell$")
    bot.set_ylabel(r"change in $D_\ell$  [%]")
    bot.legend(loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, fontsize=7, handlelength=2.6)
    bot.set_title("(b)  Each release over its predecessor, unlensed", pad=30)

    problems = check_furniture(fig)
    if problems:
        raise SystemExit("FAIL  F14's furniture:\n  " + "\n  ".join(problems))
    return save_figure(fig, STEM, VERSION)


def main() -> int:
    for path in draw():
        print(f"wrote {path.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
