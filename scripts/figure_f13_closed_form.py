#!/usr/bin/env python3
r"""F13: v1.7.0's finite map against its closed form, on the three backgrounds.

On each background, the whole-sky remapping's change in $C_\ell$, to all orders in the deflection,
less Paper 1's closed form for it at second order, Eq. (78) of v1.2.5, as a share of $C_\ell$
(sec:v170-construction, recorded). The two agree while $\ell$ times the rms deflection $\sigma$ is
small and part as it approaches one; $\ell\sigma=1$ is marked from each background's own lensing
potential. The band is cosmic variance per multipole, $[2/(2\ell+1)]^{1/2}$, so the figure says
where the orders beyond the second rise above the noise. Every number is a stamped record's:
D52's spectra on each background, at Planck's $(A_s,n_s)$, the inputs read to 3000 so the
remapping returns $\ell\le2000$; each record's stamp is checked against D52's sources first.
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

import _backgrounds as bgs  # noqa: E402
from _fingerprint import source_fingerprint as _digest  # noqa: E402
from figure_f12_principal_figure import check_furniture  # noqa: E402

from functions.plotting.style import INK, SERIES, SERIES_DASH, use_house_style  # noqa: E402
from functions.spectra import interface as s24  # noqa: E402
from functions.spectra.lensing import deflection_variance, remap  # noqa: E402

CSV_REL = ("outputs", "f13-closed-form.csv")
PNG_REL = ("figures", "f13-closed-form-v1.7.0.png")
PDF_REL = ("figures", "f13-closed-form-v1.7.0.pdf")
D52_SCRIPT = ROOT / "scripts" / "diagnostic_d52_the_lensed_spectrum.py"
D52_CSV = ("diagnostics", "d52-the-lensed-spectrum.csv")
#: The remapping's inputs, read to D52's raised top, return the change to here.
INPUTS, OUT_TOP = 3000, 2000
ORDER = ("PLANCK", "LCDM", "CDM")
#: The recovered range ends here; above it F13 shows the map acting on the bundle's own spectrum
#: (the damping tail is v1.11.0's).
RECOVERED = 1000
#: The inputs cut here instead, to state the figure's accuracy at its top.
SHORT = 2500
#: A smooth term enters the production path where its accumulated Delta chi^2 reaches this.
CHI2_ENTERS = 0.1
DPI = 170


def _rows(model: str) -> list[list[str]]:
    path = ROOT.joinpath(*bgs.csv_rel(D52_CSV, model))
    with path.open(encoding="utf-8") as fh:
        stamp = fh.readline().strip().removeprefix("# sources: ")
        if stamp != _digest(D52_SCRIPT):
            raise SystemExit(f"REFUSED: {path.name} carries {stamp} and D52's sources are "
                             f"{_digest(D52_SCRIPT)}: run D52 on {bgs.NAME[model]} first (T-54).")
        fh.readline()
        return [r for r in csv.reader(fh) if r and r[0] != "spectrum"]


def curves(model: str) -> dict:
    rows = _rows(model)

    def picked(kind):
        pairs = [(int(float(r[2])), float(r[3])) for r in rows
                 if r[0] == kind and r[1] == "released" and float(r[2]) <= INPUTS]
        ell_, values = zip(*pairs)
        return np.array(ell_), np.array(values)

    cl, cpsi = s24._remapping_inputs(*picked("T"), *picked("psi"), top=INPUTS)
    full, second = remap(cl, cpsi)
    ell = np.arange(2, OUT_TOP + 1)
    sigma = math.sqrt(deflection_variance(cpsi))
    beyond = (full - second)[ell] / cl[ell]
    # The figure's accuracy at its top: the same with the inputs stopping at SHORT.
    cl_s, cpsi_s = s24._remapping_inputs(*picked("T"), *picked("psi"), top=SHORT)
    full_s, second_s = remap(cl_s, cpsi_s)
    beyond_s = (full_s - second_s)[ell] / cl_s[ell]
    chi2 = np.cumsum(0.5 * (2.0 * ell + 1.0) * beyond**2)
    reach = np.nonzero(chi2 >= CHI2_ENTERS)[0]
    return {"ell": ell, "beyond": beyond, "sigma": sigma, "edge": 1.0 / sigma,
            "chi2_1000": float(chi2[ell <= RECOVERED][-1]), "chi2_2000": float(chi2[-1]),
            "reaches": int(ell[reach[0]]) if reach.size else None,
            "inputs_move": float(np.max(np.abs(beyond - beyond_s)))}


def _write_csv(found: dict, stamp: str) -> None:
    with ROOT.joinpath(*CSV_REL).open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("# F13: (all-orders change - Eq. (78)) / C_l on each background; sigma in rad.\n")
        fh.write(f"# sources: {stamp}\n")
        fh.write("# sigma: " + ", ".join(f"{m}={found[m]['sigma']:.6e}" for m in ORDER) + "\n")
        for m in ORDER:
            f = found[m]
            fh.write(f"# {m}: Delta chi^2 {f['chi2_1000']:.6e} to l = {RECOVERED}, "
                     f"{f['chi2_2000']:.6e} to l = {OUT_TOP}; reaches {CHI2_ENTERS} at l = "
                     f"{f['reaches']}; inputs to {SHORT} move it by {f['inputs_move']:.3e} of C_l\n")
        fh.write("ell," + ",".join(f"beyond_{bgs.SUFFIX[m] or 'planck'}" for m in ORDER) + "\n")
        for i, l in enumerate(found[ORDER[0]]["ell"]):
            fh.write(f"{l}," + ",".join(f"{found[m]['beyond'][i]:.12e}" for m in ORDER) + "\n")


def main() -> int:
    stamp = _digest(__file__)
    found = {m: curves(m) for m in ORDER}
    _write_csv(found, stamp)
    use_house_style()
    fig, ax = plt.subplots(figsize=(6.4, 3.9))
    ell = found[ORDER[0]]["ell"].astype(float)
    noise = np.sqrt(2.0 / (2.0 * ell + 1.0))
    ax.fill_between(ell, 1e-7, noise, color=INK["muted"], alpha=0.14, linewidth=0,
                    label=r"cosmic variance, $[2/(2\ell+1)]^{1/2}$")
    for i, m in enumerate(ORDER, start=1):
        f = found[m]
        ax.plot(ell, np.abs(f["beyond"]), color=SERIES[i], linestyle=SERIES_DASH[i], linewidth=1.3,
                label=f"{bgs.NAME[m]}: $\\sigma={math.degrees(f['sigma']) * 60:.2f}'$")
        if f["edge"] <= OUT_TOP:
            ax.axvline(f["edge"], color=SERIES[i], linestyle=SERIES_DASH[i], linewidth=0.8,
                       alpha=0.8)
    ax.axvline(RECOVERED, color=INK["muted"], linestyle=(0, (1.0, 2.0)), linewidth=0.8)
    ax.text(RECOVERED - 15, 2e-7, "recovered range ends;\nabove, the map on the\nbundle's own spectrum",
            fontsize=6.8, color=INK["muted"], va="bottom", ha="right")
    ax.set_yscale("log")
    ax.set_xlim(2, OUT_TOP)
    ax.set_ylim(1e-7, 1.0)
    ax.set_xlabel(r"multipole $\ell$")
    ax.set_ylabel(r"$|\Delta C_\ell^{\rm all\ orders}-\Delta C_\ell^{(78)}|\,/\,C_\ell$")
    ax.set_title("The finite map against its closed form, on three backgrounds\n"
                 r"vertical lines: $\ell\sigma=1$ from each background's own lensing potential",
                 fontsize=9.2)
    ax.legend(loc="upper left", bbox_to_anchor=(0.03, 0.99), fontsize=7.4, frameon=False)
    fig.text(0.5, 0.005, f"sources {stamp}: D52 on Planck, LCDM and Einstein-de Sitter "
             "(the production route).", ha="center", va="bottom", fontsize=7.0,
             color=INK["muted"])
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    ax._tag = "F13"
    problems = check_furniture(fig)
    for p in problems:
        print("furniture:", p)
    print(f"furniture: {len(problems)} problem(s)")
    if problems:
        return 1
    for rel in (PNG_REL, PDF_REL):
        fig.savefig(ROOT.joinpath(*rel), dpi=DPI, facecolor=INK["surface"],
                    metadata={"CreationDate": None} if rel[1].endswith(".pdf") else None)
        print("wrote", "/".join(rel))
    for m in ORDER:
        f = found[m]
        at = int(np.argmin(np.abs(f["ell"] - min(f["edge"], OUT_TOP))))
        print(f"{bgs.NAME[m]}: sigma = {math.degrees(f['sigma']) * 60:.2f} arcmin, l sigma = 1 at "
              f"l = {f['edge']:.0f}; beyond (78) at l = 1000: {abs(f['beyond'][998]):.2e} of C_l, "
              f"at l = {f['ell'][at]}: {abs(f['beyond'][at]):.2e}; Delta chi^2 {f['chi2_1000']:.1e} to "
              f"l = {RECOVERED}, {f['chi2_2000']:.1e} to {OUT_TOP}, reaching {CHI2_ENTERS} at l = "
              f"{f['reaches']}; inputs to {SHORT} move it by {f['inputs_move']:.1e} of C_l")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
