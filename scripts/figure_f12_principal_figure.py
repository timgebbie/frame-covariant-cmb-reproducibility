r"""F12: v1.6.0's principal figure, the temperature spectrum and the change lensing makes.

Three rows of two columns, read in order. (a) the spectrum, 1+3 covariant, unlensed and lensed,
against CAMB and CLASS, with the frame-equivalence inset; (b) what is recovered against CAMB at
both polarisation settings; (c) the change lensing makes, against CAMB's; (d) the sky, a 10-degree
patch simulated from (a) and (e); (e) the two halves of the deflection in the Newtonian threading.

Every number drawn is a stamped record's: D52's spectra (the production route, its stamp checked
against D52's own sources before anything is drawn), D44's frame inset, and the context codes'
stamped data (`reference/`). Every legend sits above its panel and every label in an empty
region: `check_furniture` lists any text, legend or inset that touches a plotted line, an image or
another text, and the run fails if there is one.

USAGE
    python scripts/figure_f12_principal_figure.py
"""

from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.legend import Legend  # noqa: E402,F401
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter, NullLocator  # noqa: E402,F401
import matplotlib.pyplot as plt  # noqa: E402
from scipy.ndimage import map_coordinates  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _fingerprint import source_fingerprint as _digest  # noqa: E402

from functions.plotting.style import INK, SERIES, SERIES_DASH, use_house_style  # noqa: E402
from functions.spectra import interface as s24  # noqa: E402
from functions.spectra.lensing import remap  # noqa: E402

PNG_REL = ("figures", "f12-principal-figure-v1.6.0.png")
PDF_REL = ("figures", "f12-principal-figure-v1.6.0.pdf")
CSV_REL = ("outputs", "f12-principal-figure.csv")
D52_SCRIPT = ROOT / "scripts" / "diagnostic_d52_the_lensed_spectrum.py"
D52_CSV = ROOT / "diagnostics" / "d52-the-lensed-spectrum.csv"
D44_CSV = ROOT / "diagnostics" / "d44-line-of-sight-invariant-slots.csv"
CAMB_TT = ROOT / "reference" / "camb-tt-v1.2.0.csv"
CLASS_TT = ROOT / "reference" / "class-tt-v1.2.0.csv"
CAMB_LENSING = ROOT / "reference" / "camb-lensing-v1.6.0.csv"

LENS, PHI_A, PHI_H = "#2a78d6", "#eb6834", "#1baf7a"      # validated set, light surface
FLOOR = "#d6d5cf"                                        # the CAMB-CLASS band, darker than the grid
T0 = 2.7255e6                                            # muK
OURS = "1+3 covariant"
FS = dict(base=8.4, tick=7.6, legend=7.6, title=9.2, inset=7.0, tile=7.4, note=7.0)
DPI = 170
TOP = s24.REMAPPING_TOP
OUT_TOP = 1000

use_house_style()
plt.rcParams.update({"font.size": FS["base"], "xtick.labelsize": FS["tick"],
                     "ytick.labelsize": FS["tick"], "legend.fontsize": FS["legend"]})


def read(path):
    rows = [r for r in csv.reader(line for line in open(path, encoding="utf-8")
                                  if not line.startswith("#"))]
    return rows[0], rows[1:]


# --- data: D52's record, checked current ----------------------------------------------
def _d52_rows():
    with D52_CSV.open(encoding="utf-8") as fh:
        stamp = fh.readline().strip().removeprefix("# sources: ")
        if stamp != _digest(D52_SCRIPT):
            raise SystemExit(f"REFUSED: D52's record carries {stamp} and its sources are "
                             f"{_digest(D52_SCRIPT)}: run D52 first (T-54).")
        fh.readline()
        return [r for r in csv.reader(fh) if r and r[0] != "spectrum"]


def _picked(rows, kind, setting, top=TOP):
    pairs = [(int(float(r[2])), float(r[3])) for r in rows
             if r[0] == kind and r[1] == setting and float(r[2]) <= top]
    ell_, values = zip(*pairs)
    return np.array(ell_), np.array(values)


ROWS = _d52_rows()
ell = np.arange(TOP + 1)
fac = ell * (ell + 1) / (2 * math.pi)
_t, _c = _picked(ROWS, "T", "released")
_p, _cp = _picked(ROWS, "psi", "released")
cl_full, cpsi_full = s24._remapping_inputs(_t, _c, _p, _cp)
dcl, _ = remap(cl_full, cpsi_full)
_tc, _cc = _picked(ROWS, "T_cdm", "released")
cl_cdm, _ = s24._remapping_inputs(_tc, _cc, _p, _cp)
dcl_cdm, _ = remap(cl_cdm, cpsi_full)
_t4, _c4 = _picked(ROWS, "T", "polarised")
_p4, _cp4 = _picked(ROWS, "psi", "polarised")
cl_pol, _ = s24._remapping_inputs(_t4, _c4, _p4, _cp4)
_pa, c_a = _picked(ROWS, "psi_a", "released")
_ph, c_h = _picked(ROWS, "psi_h", "released")
dl_b = cl_full * fac * T0**2
dl_lensed_b = (cl_full + dcl) * fac * T0**2

_, crow = read(CAMB_TT)
camb_u = np.zeros(TOP + 1)
for r in crow:
    if int(r[0]) <= TOP:
        camb_u[int(r[0])] = float(r[1])
_, krow = read(CLASS_TT)
class_u = np.zeros(TOP + 1)
for r in krow:
    if int(r[0]) <= TOP:
        class_u[int(r[0])] = float(r[1])
_, lrow = read(CAMB_LENSING)
camb_lu, camb_ll, camb_pp = (np.zeros(TOP + 1) for _ in range(3))
for r in lrow:
    l = int(r[0])
    camb_lu[l], camb_ll[l], camb_pp[l] = float(r[1]), float(r[2]), float(r[3])

h44, r44 = read(D44_CSV)
d44 = np.array([[float(x) for x in r[1:]] for r in r44 if r[0] == "PLANCK"])
h44 = h44[1:]
ell44 = d44[:, 0]


def frame_gap(n, c):
    a, b = d44[:, h44.index(n)], d44[:, h44.index(c)]
    return np.maximum(np.abs(a - b) / np.abs(a), 1e-17)


lensed_gap = np.maximum(np.abs((cl_cdm + dcl_cdm) - (cl_full + dcl))[2:OUT_TOP + 1]
                        / np.abs(cl_full + dcl)[2:OUT_TOP + 1], 1e-17)
halves_gap = float(np.max(np.abs(c_a / c_h - 1.0)))

# --- the sky: a flat 10-degree patch, simulated from (a) and (e) ---------------------------
rng = np.random.default_rng(20261216)
N, side = 512, math.radians(10.0)
kx = np.fft.fftfreq(N, d=side / N) * 2 * math.pi
lx, ly = np.meshgrid(kx, kx, indexing="ij")
lmod = np.hypot(lx, ly)


def field(cl_of_l):
    amp = np.sqrt(np.interp(lmod, np.arange(cl_of_l.size), cl_of_l, right=0.0)
                  / (side / N) ** 2 / N**2)
    return amp * np.fft.fft2(rng.standard_normal((N, N)))


t_k = field(cl_full * T0**2)
p_k = field(cpsi_full)
t_map = np.real(np.fft.ifft2(t_k))
p_map = np.real(np.fft.ifft2(p_k))
ax_def = np.real(np.fft.ifft2(1j * lx * p_k)) / (side / N)      # deflection in pixels
ay_def = np.real(np.fft.ifft2(1j * ly * p_k)) / (side / N)
pixel = np.arange(N)
ii, jj = np.meshgrid(pixel, pixel, indexing="ij")
lensed = map_coordinates(t_map, [ii + ax_def, jj + ay_def], order=3, mode="grid-wrap")


# --- the multipole axis of (a) and (b): logarithmic to 30, linear above, as Planck draws it --
ELL_BREAK, LOG_SHARE = 30.0, 0.27
_LOG_B = math.log(ELL_BREAK)
_SLOPE = (1000.0 - ELL_BREAK) * LOG_SHARE / ((1.0 - LOG_SHARE) * math.log(ELL_BREAK / 2.0))


def _forward(x):
    x = np.asarray(x, dtype=float)
    return np.where(x <= ELL_BREAK, np.log(np.clip(x, 1e-9, None)), _LOG_B + (x - ELL_BREAK) / _SLOPE)


def _inverse(y):
    y = np.asarray(y, dtype=float)
    return np.where(y <= _LOG_B, np.exp(np.minimum(y, _LOG_B)), ELL_BREAK + (y - _LOG_B) * _SLOPE)


def hybrid_ell(ax):
    ax.set_xscale("function", functions=(_forward, _inverse))
    ax.set_xlim(2, 1000)
    ax.xaxis.set_major_locator(FixedLocator([2, 10, 30, 250, 500, 750, 1000]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.xaxis.set_minor_locator(FixedLocator([3, 4, 5, 6, 7, 8, 9, 20]
                                            + [v for v in range(50, 1000, 50) if v % 250]))
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.axvline(ELL_BREAK, color=INK["grid"], lw=1.0, zorder=0)
    ax.set_xlabel(r"multipole $\ell$   (logarithmic to 30, linear above)")


def legend_above(ax, handles, labels):
    """The legend sits above the axes, left-aligned, in as few rows as fit its width."""
    r = ax.figure.canvas.get_renderer()
    width = ax.get_window_extent(r).width
    for ncol in range(len(handles), 0, -1):
        leg = ax.legend(handles, labels, loc="lower left", bbox_to_anchor=(0.0, 1.02), ncol=ncol,
                        frameon=False, borderaxespad=0.0, borderpad=0.0, handlelength=2.6,
                        handletextpad=0.6, columnspacing=1.6, labelspacing=0.35)
        if leg.get_window_extent(r).width <= width or ncol == 1:
            return leg
    return None


def line(color, lw, ls=(0, ())):
    return Line2D([], [], color=color, lw=lw, ls=ls)


# --- the panels -----------------------------------------------------------------------
W = slice(2, OUT_TOP + 1)


def panel_a(ax):
    ax.plot(ell[W], dl_b[W], color=INK["primary"], lw=1.9, zorder=4)
    ax.plot(ell[W], dl_lensed_b[W], color=LENS, lw=1.4, zorder=3)
    ax.plot(ell[W], (camb_u * fac)[W], color=SERIES[2], ls=SERIES_DASH[2], lw=1.1)
    ax.plot(ell[W], (class_u * fac)[W], color=SERIES[3], ls=SERIES_DASH[3], lw=1.0)
    hybrid_ell(ax)
    ax.set_ylim(0, 7800)
    ax.set_ylabel(r"$D_\ell=\ell(\ell+1)C_\ell/2\pi$   [$\mu$K$^2$]")
    legend_above(ax, [line(INK["primary"], 1.9), line(LENS, 1.4),
                      line(SERIES[2], 1.1, SERIES_DASH[2]), line(SERIES[3], 1.0, SERIES_DASH[3])],
                 [f"{OURS}, unlensed", f"{OURS}, lensed", "CAMB, unlensed", "CLASS, unlensed"])
    ins = ax.inset_axes([0.57, 0.52, 0.42, 0.40])
    ins._tag = "(a) inset"
    ins.plot(ell44, frame_gap("three_N", "three_C"), color=INK["primary"], lw=1.5)
    ins.plot(ell[W], lensed_gap, color=LENS, lw=1.1)
    ins.plot(ell44, frame_gap("five_N", "five_C"), color=SERIES[3], ls=SERIES_DASH[3], lw=1.1)
    ins.set_xscale("log")
    ins.set_yscale("log")
    ins.set_xlim(2, 1200)
    ins.set_ylim(1e-17, 1e0)
    ins.yaxis.set_major_locator(FixedLocator([1e-16, 1e-12, 1e-8, 1e-4, 1e0]))
    ins.yaxis.set_minor_locator(NullLocator())
    ins.tick_params(labelsize=FS["inset"])
    ins.set_title(r"frame equivalence at first order: $|C_\ell^{\rm Newtonian}-C_\ell^{\rm CDM}|\,/\,C_\ell$",
                  fontsize=FS["inset"] + 0.4, loc="left", pad=4)
    ins.text(2.5, 6e-14, "Paper 1's three slots (D44), and the lensed spectrum, second order: (s)",
             fontsize=FS["inset"], color=INK["primary"])
    ins.text(2.5, 3e-2, "the five-term assembly: quadrature,\nfalling by four as the step halves (D45)",
             fontsize=FS["inset"], color=INK["secondary"], va="center", linespacing=1.3)


def panel_b(ax):
    s = slice(2, OUT_TOP + 1)
    r_ours = 100 * (cl_full[s] * T0**2 / camb_u[s] - 1)
    r_pol = 100 * (cl_pol[s] * T0**2 / camb_u[s] - 1)
    r_class = np.abs(100 * (class_u[s] / camb_u[s] - 1))
    floor = np.array([r_class[max(0, i - 3):i + 4].max() for i in range(r_class.size)])
    ax.fill_between(ell[s], -floor, floor, color=FLOOR, lw=0, zorder=1)
    ax.plot(ell[s], r_ours, color=INK["primary"], lw=1.6, zorder=3)
    ax.plot(ell[s], r_pol, color=INK["muted"], lw=1.2, ls=SERIES_DASH[4], zorder=2)
    hybrid_ell(ax)
    ax.set_yscale("symlog", linthresh=0.5, linscale=0.7)
    ax.set_ylim(-0.7, 10)
    ax.yaxis.set_major_locator(FixedLocator([-0.5, 0, 0.5, 1, 2, 5, 10]))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.set_ylabel("against CAMB, unlensed   [%]")
    # Above the curves, right of the break at l = 30: below, the polarised setting's troughs cross it.
    ax.text(35, 7.5, "above $\\ell\\simeq720$ the polarised return\ndoes not close it: open",
            ha="left", va="center", fontsize=FS["note"], color=INK["secondary"], linespacing=1.3)
    legend_above(ax, [line(INK["primary"], 1.6), line(INK["muted"], 1.2, SERIES_DASH[4]),
                      Patch(facecolor=FLOOR, edgecolor="none")],
                 [rf"{OURS}, $\bar f_2=1/10$", r"$\bar f_2=1/4$",
                  "the floor: CLASS against CAMB"])


def panel_c(ax):
    camb_change = ((camb_ll - camb_lu) * fac)[W]
    ours = (dcl * fac * T0**2)[W]
    ax.axhline(0, color=INK["grid"], lw=0.8, zorder=0)
    ax.plot(ell[W], camb_change, color=SERIES[2], ls=SERIES_DASH[2], lw=1.1, zorder=2)
    ax.plot(ell[W], ours, color=LENS, lw=1.4, zorder=3)
    ax.set_xlim(2, OUT_TOP)
    ax.set_ylim(-125, 75)
    ax.set_xlabel(r"multipole $\ell$")
    ax.set_ylabel(r"$\Delta D_\ell$, lensed less unlensed   [$\mu$K$^2$]")
    legend_above(ax, [line(LENS, 1.4), line(SERIES[2], 1.1, SERIES_DASH[2])],
                 [f"{OURS}, remapped", "CAMB"])
    ins = ax.inset_axes([0.13, 0.09, 0.44, 0.27])
    ins._tag = "(c) inset"
    diff = ours - camb_change
    ins.axhline(0, color=INK["grid"], lw=0.8, zorder=0)
    ins.plot(ell[W], diff, color=LENS, lw=1.2)
    ins.set_xlim(2, OUT_TOP)
    lim = 1.15 * np.abs(diff).max()
    ins.set_ylim(-lim, lim)
    ins.tick_params(labelsize=FS["inset"])
    ins.xaxis.set_major_locator(FixedLocator([250, 500, 750, 1000]))
    ins.set_title(r"1+3 covariant less CAMB   [$\mu$K$^2$]",
                  fontsize=FS["inset"] + 0.2, loc="left", pad=3)


def panel_d(fig, cell):
    sky = cell.subgridspec(2, 2, hspace=0.16, wspace=0.05)
    div = LinearSegmentedColormap.from_list("div", ["#1f5fae", "#efefef", "#c2392f"])
    tiles = [(t_map, "unlensed", False), (p_map, r"lensing potential $\psi$, deflection", True),
             (lensed, "lensed", False), (lensed - t_map, "lensed less unlensed", False)]
    axes = []
    for k, (img, label, quiver) in enumerate(tiles):
        sax = fig.add_subplot(sky[k // 2, k % 2])
        sax._tag = f"(d) {label}"
        lim = np.percentile(np.abs(img), 99.5)
        sax.imshow(img.T, origin="lower", cmap=div, vmin=-lim, vmax=lim, interpolation="nearest")
        if quiver:
            s = slice(16, N, 32)
            sax.quiver(ii[s, s], jj[s, s], ax_def[s, s], ay_def[s, s], color=INK["primary"],
                       width=0.006, scale=None)
        sax.set_xticks([])
        sax.set_yticks([])
        sax.grid(False)
        for sp in sax.spines.values():
            sp.set_visible(False)
        sax.set_title(label, fontsize=FS["tile"], pad=3)
        axes.append(sax)
    return axes


def panel_e(fig, cell):
    sub = cell.subgridspec(2, 1, height_ratios=[3, 1], hspace=0.10)
    ax = fig.add_subplot(sub[0])
    ax._tag = "(e)"
    L = _p.astype(float)
    weight = (L * (L + 1.0)) ** 2 / (2 * math.pi) * 1e7
    Lc = np.arange(2, 401)
    ax.plot(Lc, (Lc * (Lc + 1.0)) ** 2 * camb_pp[2:401] / (2 * math.pi) * 1e7, color=SERIES[2],
            ls=SERIES_DASH[2], lw=1.1)
    ax.plot(L, weight * _cp, color=LENS, lw=1.6)
    ax.plot(L, weight * 4.0 * c_a, color=PHI_A, ls=SERIES_DASH[3], lw=1.4)
    ax.plot(L, weight * 4.0 * c_h, color=PHI_H, ls=SERIES_DASH[4], lw=1.4)
    ax.set_xscale("log")
    ax.set_xlim(2, 400)
    ax.set_ylim(0, 2.0)
    ax.set_ylabel(r"$[L(L+1)]^2C^\psi_L/2\pi$   [$10^{-7}$]")
    ax.tick_params(labelbottom=False)
    legend_above(ax, [line(LENS, 1.6), line(SERIES[2], 1.1, SERIES_DASH[2]),
                      line(PHI_A, 1.4, SERIES_DASH[3]), line(PHI_H, 1.4, SERIES_DASH[4])],
                 [r"both halves, $\Phi_A-\Phi_H$", "CAMB",
                  r"$\Phi_A$ alone: the aberration", r"$-\Phi_H$ alone: the sections"])
    rax = fig.add_subplot(sub[1], sharex=ax)
    rax._tag = "(e) strip"
    rax.axhline(0.0, color=INK["grid"], lw=0.8, zorder=0)
    ratio = 1e4 * (c_a / c_h - 1)
    rax.plot(L, ratio, color=INK["primary"], lw=1.2)
    span = max(1.0, 1.6 * float(np.max(np.abs(ratio[L <= 400]))))
    rax.set_ylim(-span, span)
    # The note goes on the side the curve leaves empty: opposite its larger excursion.
    side = 1.0 if abs(float(np.min(ratio))) > abs(float(np.max(ratio))) else -1.0
    rax.text(390, side * 0.55 * span, rf"the halves agree to {halves_gap:.0e};" "\n"
             "without neutrinos the only anisotropic stress is the photons'",
             ha="right", va="center", fontsize=FS["note"], color=INK["secondary"],
             linespacing=1.3)
    rax.set_ylabel(r"halves $-1$  [$10^{-4}$]", fontsize=FS["tick"])
    rax.set_xlabel(r"lens multipole $L$")
    return [ax, rax]


# --- the furniture: titles above legends, and the check ---------------------------------
def place_titles(fig, rows, pad_pt=4.0):
    """Each row's titles share one baseline, above the tallest legend in the row."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    pad = pad_pt * fig.dpi / 72.0
    placed = []
    for row in rows:
        top = 0.0
        for axes, _ in row:
            for a in axes:
                top = max(top, a.get_tightbbox(r).y1)
                if a.get_legend() is not None:
                    top = max(top, a.get_legend().get_window_extent(r).y1)
        placed.append([fig.text(min(a.get_position().x0 for a in axes), (top + pad) / fig.bbox.height,
                                title, ha="left", va="bottom", fontsize=FS["title"], color=INK["primary"])
                       for axes, title in row])
    return placed


def check_furniture(fig, tol=2.0):
    """Every text, legend and inset clear of every plotted line and image, and of each other."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    every = []

    def walk(a):
        every.append(a)
        for c in a.child_axes:
            walk(c)

    for a in fig.axes:
        walk(a)
    texts = []

    def add(name, art):
        if art is None or not art.get_visible():
            return
        if not isinstance(art, Legend) and not art.get_text().strip():
            return
        bb = art.get_window_extent(r)
        if bb.width > 0 and bb.height > 0:
            texts.append((name, bb))

    for a in every:
        tag = getattr(a, "_tag", "?")
        add(f"{tag} x-label", a.xaxis.label)
        add(f"{tag} y-label", a.yaxis.label)
        for t in (a.title, a._left_title, a._right_title):
            add(f"{tag} title", t)
        lo, hi = sorted(a.get_xlim())
        for t in a.get_xticklabels(which="both"):
            if lo * (1 - 1e-9) <= t.get_position()[0] <= hi * (1 + 1e-9):
                add(f"{tag} x-tick {t.get_text()}", t)
        lo, hi = sorted(a.get_ylim())
        for t in a.get_yticklabels(which="both"):
            if lo - 1e-12 - abs(lo) * 1e-9 <= t.get_position()[1] <= hi + abs(hi) * 1e-9:
                add(f"{tag} y-tick {t.get_text()}", t)
        add(f"{tag} legend", a.get_legend())
        for t in a.texts:
            add(f"{tag} text '{t.get_text()[:24]}'", t)
    for t in fig.texts:
        add(f"figure text '{t.get_text()[:24]}'", t)

    points = {}
    for a in every:
        box = a.get_window_extent(r)
        found = []
        for ln in a.get_lines():
            xy = ln.get_xydata()
            if not ln.get_visible() or len(xy) < 2:
                continue
            d = ln.get_transform().transform(xy)
            d = d[np.all(np.isfinite(d), axis=1)]
            seg = np.diff(d, axis=0)
            n = np.maximum(1, (np.hypot(seg[:, 0], seg[:, 1]) / 1.5).astype(int))
            dense = np.concatenate([d[i] + np.outer(np.arange(n[i]) / n[i], seg[i]) for i in range(len(seg))]
                                   + [d[-1:]])
            keep = ((dense[:, 0] >= box.x0) & (dense[:, 0] <= box.x1)
                    & (dense[:, 1] >= box.y0) & (dense[:, 1] <= box.y1))
            found.append(dense[keep])
        points[a] = np.concatenate(found) if found else np.zeros((0, 2))

    def hits(P, bb, pad):
        return len(P) and np.any((P[:, 0] > bb.x0 - pad) & (P[:, 0] < bb.x1 + pad)
                                 & (P[:, 1] > bb.y0 - pad) & (P[:, 1] < bb.y1 + pad))

    def meet(p, q, pad=0.0):
        return p.x0 < q.x1 + pad and q.x0 < p.x1 + pad and p.y0 < q.y1 + pad and q.y0 < p.y1 + pad

    problems = []
    for i, (ni, bi) in enumerate(texts):
        for nj, bj in texts[i + 1:]:
            if meet(bi, bj, -0.5):
                problems.append(f"{ni}  overlaps  {nj}")
        for a in every:
            if hits(points[a], bi, tol):
                problems.append(f"{ni}  sits on a line of {getattr(a, '_tag', '?')}")
            if a.images and meet(bi, a.get_window_extent(r), -0.5):
                problems.append(f"{ni}  sits on the image {getattr(a, '_tag', '?')}")
    for a in every:
        for c in a.child_axes:
            if hits(points[a], c.get_window_extent(r), tol):
                problems.append(f"the inset {getattr(c, '_tag', '?')} sits on a line of {getattr(a, '_tag', '?')}")
    return problems


# --- the figure: three rows of two columns, spaced in inches ------------------------------
WIDTH_IN, ROW_AXES_IN = 9.0, [3.35, 2.65, 3.75]
TOP_IN, GAP_IN, FOOT_IN, FOOT_BASE_IN = 0.10, 0.34, 0.30, 0.08
TITLES = [[f"(a)  The temperature spectrum, {OURS}, against CAMB and CLASS"],
          ["(b)  Against CAMB, unlensed: what is recovered, and what is not yet",
           "(c)  The change lensing makes: v1.6.0"],
          ["(d)  The sky: a 10° patch simulated from (a) and (e)",
           "(e)  The two halves of the deflection,\n       in the Newtonian threading"]]


def layout(above, below):
    height = TOP_IN + sum(above) + sum(ROW_AXES_IN) + sum(below) + GAP_IN * (len(ROW_AXES_IN) - 1) + FOOT_IN
    cells, y = [], TOP_IN
    for a, h, b in zip(above, ROW_AXES_IN, below):
        cells.append((1 - (y + a) / height, 1 - (y + a + h) / height))
        y += a + h + b + GAP_IN
    return height, cells


def build(height, cells):
    fig = plt.figure(figsize=(WIDTH_IN, height), dpi=DPI)
    grids = [fig.add_gridspec(1, 2, top=t, bottom=b, left=0.085, right=0.975, wspace=0.30) for t, b in cells]
    ax_a = fig.add_subplot(grids[0][0, :])
    ax_a._tag = "(a)"
    panel_a(ax_a)
    ax_b = fig.add_subplot(grids[1][0, 0])
    ax_b._tag = "(b)"
    panel_b(ax_b)
    ax_c = fig.add_subplot(grids[1][0, 1])
    ax_c._tag = "(c)"
    panel_c(ax_c)
    sky_axes = panel_d(fig, grids[2][0, 0])
    e_axes = panel_e(fig, grids[2][0, 1])
    titles = place_titles(fig, [list(zip([[ax_a]], TITLES[0])),
                                list(zip([[ax_b], [ax_c]], TITLES[1])),
                                list(zip([sky_axes, e_axes[:1]], TITLES[2]))])
    return fig, grids, titles


def measure(fig, grids, titles):
    """Inches each row needs above its plotting cell and below it."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    out = []
    for gs, row_titles in zip(grids, titles):
        cell = gs[0, :].get_position(fig)
        top, bottom = cell.y1 * fig.bbox.height, cell.y0 * fig.bbox.height
        hi, lo = top, bottom
        for a in fig.axes:
            spec = a.get_subplotspec()
            if spec is None or spec.get_topmost_subplotspec().get_gridspec() is not gs:
                continue
            boxes = [a.get_tightbbox(r)] + ([a.get_legend().get_window_extent(r)] if a.get_legend() else [])
            hi, lo = max([hi] + [b.y1 for b in boxes]), min([lo] + [b.y0 for b in boxes])
        hi = max([hi] + [t.get_window_extent(r).y1 for t in row_titles])
        out.append(((hi - top) / fig.dpi, (bottom - lo) / fig.dpi))
    return out


def _write_csv(stamp: str) -> None:
    path = ROOT.joinpath(*CSV_REL)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("# F12's curves: D_l in muK^2 at Planck's (A_s, n_s); C^psi_L raw.\n")
        fh.write(f"# sources: {stamp}\n")
        fh.write("ell,dl_unlensed,dl_lensed,dl_change,dl_polarised,dl_camb,dl_class,"
                 "dl_change_camb,cpsi,cpsi_phi_a,cpsi_minus_phi_h\n")
        ca = np.interp(ell, _pa, c_a)
        ch = np.interp(ell, _ph, c_h)
        for l in range(2, OUT_TOP + 1):
            fh.write(",".join(f"{v:.12e}" for v in (
                dl_b[l], dl_lensed_b[l], dcl[l] * fac[l] * T0**2, cl_pol[l] * fac[l] * T0**2,
                camb_u[l] * fac[l], class_u[l] * fac[l], (camb_ll[l] - camb_lu[l]) * fac[l],
                cpsi_full[l], ca[l], ch[l])).join([f"{l},", ""]) + "\n")


def main() -> int:
    stamp = _digest(__file__)
    _write_csv(stamp)
    first = build(*layout([0.6, 1.0, 0.8], [0.55, 0.55, 0.55]))
    room = measure(*first)
    plt.close(first[0])
    height, cells = layout([a for a, _ in room], [b for _, b in room])
    fig, grids, titles = build(height, cells)
    fig.text(0.5, FOOT_BASE_IN / height, f"sources {stamp}: D52 (the production route), D44, and "
             "the stamped CAMB and CLASS data under reference/.",
             ha="center", va="bottom", fontsize=FS["note"], color=INK["muted"])
    problems = check_furniture(fig)
    for rel in (PNG_REL, PDF_REL):
        fig.savefig(ROOT.joinpath(*rel), dpi=DPI, facecolor=INK["surface"],
                    metadata={"CreationDate": None} if rel[1].endswith(".pdf") else None)
        print("wrote", "/".join(rel))
    print(f"furniture: {len(problems)} problem(s)")
    for p in problems:
        print("  ", p)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
