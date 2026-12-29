r"""D52: v1.6.0's Step 2 on the production route: the lensed spectrum, gates (t), (u), (v), (w).

The transfer through S24 (`functions.spectra.interface`), the temperature and the lensing
potential from the same modes on F9's grid, at the two polarisation settings (u) names:
$\bar f_2=\tfrac1{10}$, the released (`F2_ANISOTROPIC`), and $\tfrac14$ (`F2_POLARISED`). The
released setting carries its samples to 3000 for (v). Every gate reads the production range,
inputs to 2000 as `TEMPERATURE_SAMPLE` and `LENSING_SAMPLE` sample them, at Planck's
$(A_s,n_s)$, over $2\le\ell\le1000$:

- **(t1)** quartic: $\max|\Delta D_\ell(\psi/2)-\tfrac14\Delta D_\ell(\psi)|$ below 5% of
  $\max|\tfrac14\Delta D_\ell(\psi)|$;
- **(t2)** the variance: $\sum(2\ell+1)\Delta C_\ell$ over the inputs below $10^{-3}$ of
  $\sum(2\ell+1)C_\ell$;
- **(t3)** standard lensing: CAMB's all-orders correlation-function method on the same inputs, to
  $10^{-3}$ of $C_\ell$ (CAMB as context code, run where it is installed; `--replot` runs it on
  the stamped record);
- **(u)** polarisation held fixed: the two settings' changes, with one $C^\psi_L$, against the
  remapping of their unlensed difference, to $10^{-10}$ of $C_\ell$; $C^\psi_L$'s move with
  $\bar f_2$ recorded;
- **(v)** the input range: raising the production's top, 2000, by half moves the lensed spectrum
  by less than $5\times10^{-4}$ of $C_\ell$;
- **(w1)** the interface at $2A_s$ and at a second $n_s$ against the production route computed
  directly there, to $10^{-10}$; **(w2)** Eq. (78) at $2A_s$ less twice at $A_s$ against twice the
  change, to $10^{-10}$; **(w3)** recorded: on the whole-sky remapping the same difference departs
  from $2\Delta C_\ell$ by the remapping's higher orders, and (t1) bounds it. Both measure the
  orders beyond the second, (t1) by scaling $\psi$ and (w3) by scaling $A_s$; with one next order
  alone, $\Delta C_\ell(x C^\psi)=xQ_\ell+x^2S_\ell$, (w3) in (t1)'s measure is $8/3$ of (t1).

**On Einstein--de Sitter (v1.7.0)**, where nothing carries an anisotropic stress and the
potentials are constant: **(z1)** $C^\psi_L$ from $\Phi_A$ alone and from $-\Phi_H$ alone agree to
$10^{-12}$ of either; **(z2)** the lensing transfer equals $-2\Phi_A(k)$ times its geometric integral,
$\int_0^{\chi_*}d\chi\,\frac{\chi_*-\chi}{\chi_*\chi}j_L(k\chi)$, taken here by an independent quadrature
(cumulative Simpson in $x=k\chi$, at two steps), to $10^{-4}$ of its largest over $L\le2000$, the
quadrature's two steps agreeing to below $10^{-6}$ of it, so the reference is not the limiting
error. D52 runs on each background with `--model`, at Planck's
$(A_s,n_s)$.

The record carries $\Delta C_\ell$ itself, the whole-sky change at Planck's $(A_s,n_s)$ on the
released setting, at every $\ell$ to the production's top (rows `delta`), so its zeros and its
size are read from the bundle. CAMB enters only (t3), as a check run on the bundle's own inputs.

USAGE
    python scripts/diagnostic_d52_the_lensed_spectrum.py --setting released --chunk 0 --chunks 6
    python scripts/diagnostic_d52_the_lensed_spectrum.py     every chunk, then the record
    python scripts/diagnostic_d52_the_lensed_spectrum.py --replot
    ... --model LCDM | EdS          another background (v1.7.0)
"""

from __future__ import annotations

import argparse
import ast
import csv
import dataclasses
import os
import pickle
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import _backgrounds as bgs  # noqa: E402
from _fingerprint import source_fingerprint as _digest  # noqa: E402

from functions.background.flrw import PLANCK_A_S, PLANCK_N_S  # noqa: E402
from functions.spectra import interface as s24  # noqa: E402
from functions.spectra.decoupling import F2_POLARISED  # noqa: E402
from functions.spectra.lensing import lensed_change, remap  # noqa: E402
from scipy.integrate import cumulative_simpson  # noqa: E402
from scipy.special import spherical_jn  # noqa: E402

CSV_REL = ("diagnostics", "d52-the-lensed-spectrum.csv")
TXT_REL = ("diagnostics", "d52-the-lensed-spectrum-v1.6.0.txt")
MODEL = "PLANCK"
#: F9's grid of modes (T-56), on Planck and LCDM. Einstein-de Sitter's last scattering is at
#: 0.62 of Planck's distance and its damping scale is 1.52 times Planck's, so at k = 1500 its
#: transfer is still 5.7e-2 of undamped and dropping the top tenth of the grid moved C_l by
#: 1.8e-3 at l >= 1840 (T-225). At 2400 its reach in k chi_* (4660) and its damping at the top
#: (6.6e-4) are Planck's at 1500 (4690, 1.3e-3).
K_MAXES = {"PLANCK": 1500.0, "LCDM": 1500.0, "CDM": 2400.0}
CHUNKS = 6
TOP = s24.REMAPPING_TOP
RAISED = 3 * TOP // 2
SETTINGS = {
    "released": (s24.RELEASED, RAISED),
    "polarised": (dataclasses.replace(s24.RELEASED, f_2=F2_POLARISED), TOP),
}
OUT = (2, 1000)
TOLERANCE = {"t1": 0.05, "t2": 1e-3, "t3": 1e-3, "u": 1e-10, "v": 5e-4, "w1": 1e-10,
             "w2": 1e-10, "s_production": 1e-12, "z1": 1e-12, "z2": 1e-4}
#: (z2)'s quadrature steps in x = k chi, the second half the first.
Z2_STEPS = (0.05, 0.025)
#: The second n_s (w1) reads, inside the envelope.
SECOND_N_S = 1.0


def _samples(top: int) -> tuple[np.ndarray, np.ndarray]:
    t = list(s24.TEMPERATURE_SAMPLE) + list(range(TOP + 15, top, 15)) + [top]
    p = list(s24.LENSING_SAMPLE) + list(range(TOP + 25, top, 25)) + [top]
    return np.unique(np.array(t, dtype=int)), np.unique(np.array(p, dtype=int))


def _arguments(setting: str) -> dict:
    configuration, top = SETTINGS[setting]
    ells, lens = _samples(top)
    return dict(configuration=configuration, ells=ells, k_max=K_MAXES[MODEL], lensing_ells=lens,
                halves=setting == "released")


def _cache() -> Path:
    return Path(os.environ.get("D52_CACHE", Path(tempfile.gettempdir()) / "fccmb-d52"))


def run_chunk(setting: str, chunk: int, chunks: int) -> Path:
    path = _cache() / f"d52-{bgs.cache_tag(MODEL)}{_digest(__file__)}-{setting}-{chunk}-of-{chunks}.pkl"
    if not path.exists():
        part = s24.transfer_chunk(MODEL, chunk=chunk, chunks=chunks, **_arguments(setting))
        _cache().mkdir(parents=True, exist_ok=True)
        partial = path.with_name(path.name + ".partial")
        partial.write_bytes(pickle.dumps(part))
        os.replace(partial, path)
    return path


def transfer(setting: str, chunks: int = CHUNKS) -> s24.Transfer:
    parts = [pickle.loads(run_chunk(setting, c, chunks).read_bytes()) for c in range(chunks)]
    return s24.transfer(MODEL, chunks=parts, **_arguments(setting))


def _production(tr: s24.Transfer) -> s24.Transfer:
    """The transfer read at the production's samples, to `TOP`."""
    keep, lens = tr.ell <= TOP, tr.lensing_ell <= TOP
    halves = None if tr.lensing_halves is None else tuple(h[lens] for h in tr.lensing_halves)
    return dataclasses.replace(tr, ell=tr.ell[keep], values=tr.values[keep],
                               values_cdm=tr.values_cdm[keep],
                               lensing_ell=tr.lensing_ell[lens], lensing=tr.lensing[lens],
                               lensing_halves=halves)


def _spectra(tr: s24.Transfer, a_s: float, n_s: float) -> tuple[np.ndarray, np.ndarray]:
    power = s24.primordial_power(tr.k, n_s=n_s, amplitude=s24.primordial_amplitude(
        a_s, n_s, s24.MODELS[MODEL].hubble_h))
    return (s24._quadrature(tr.ell, tr.k, tr.values, power),
            s24._quadrature(tr.lensing_ell, tr.k, tr.lensing, power))


def score(transfers: dict) -> tuple[list[list[float]], dict]:
    released = transfers["released"]
    production = _production(released)
    found = {"k_modes": int(released.k.size), "top": TOP, "raised": RAISED}
    # (w1): the interface's spectrum at 2 A_s and a second n_s against the direct route.
    w1 = 0.0
    for a_s, n_s in ((2.0 * PLANCK_A_S, PLANCK_N_S), (PLANCK_A_S, SECOND_N_S)):
        sp = s24.spectrum(production, a_s=a_s, n_s=n_s)
        cl, cpsi = _spectra(production, a_s, n_s)
        full, _ = remap(*s24._remapping_inputs(production.ell, cl, production.lensing_ell, cpsi))
        direct = cl[production.ell <= OUT[1]] + full[sp.ell]
        w1 = max(w1, float(np.max(np.abs(sp.lensed - direct) / np.abs(sp.unlensed))))
    found["w1"] = w1
    # (w2): Eq. (78)'s change is quadratic in A_s.
    one = s24.spectrum(production, a_s=PLANCK_A_S, n_s=PLANCK_N_S)
    two = s24.spectrum(production, a_s=2.0 * PLANCK_A_S, n_s=PLANCK_N_S)
    found["w2"] = float(np.max(np.abs((two.unlensed + two.second_order_change)
                                      - 2.0 * (one.unlensed + one.second_order_change)
                                      - 2.0 * one.second_order_change) / np.abs(one.unlensed)))
    found["certificate"] = dataclasses.asdict(released.certificate)
    found["model"] = MODEL
    if MODEL == "CDM":
        found["z2"] = geometric_check(released)
    found["truncation"] = one.truncation_sensitivity
    found["lensing_truncation"] = one.lensing_truncation_sensitivity
    rows = []
    for setting, tr in transfers.items():
        cl, cpsi = _spectra(tr, PLANCK_A_S, PLANCK_N_S)
        rows += [["T", setting, float(l), float(c)] for l, c in zip(tr.ell, cl)]
        rows += [["psi", setting, float(l), float(c)] for l, c in zip(tr.lensing_ell, cpsi)]
        if setting == "released":
            cdm = dataclasses.replace(tr, values=tr.values_cdm)
            rows += [["T_cdm", setting, float(l), float(c)]
                     for l, c in zip(tr.ell, _spectra(cdm, PLANCK_A_S, PLANCK_N_S)[0])]
        if tr.lensing_halves is not None:
            power = s24.primordial_power(tr.k, n_s=PLANCK_N_S, amplitude=s24.primordial_amplitude(
                PLANCK_A_S, PLANCK_N_S, s24.MODELS[MODEL].hubble_h))
            for kind, half in zip(("psi_a", "psi_h"), tr.lensing_halves):
                c_half = s24._quadrature(tr.lensing_ell, tr.k, half, power)
                rows += [[kind, setting, float(l), float(c)]
                         for l, c in zip(tr.lensing_ell, c_half)]
    t_ell, cl = _read(rows, "T", "released", TOP)
    p_ell, cpsi = _read(rows, "psi", "released", TOP)
    change, _ = remap(*s24._remapping_inputs(t_ell, cl, p_ell, cpsi))
    rows += [["delta", "released", float(l), float(change[l])] for l in range(2, TOP + 1)]
    return rows, found


def geometric_integral(lens_ell, k, chi_star: float, step: float) -> np.ndarray:
    r"""$G_L(k)=\int_0^{\chi_*}d\chi\,\frac{\chi_*-\chi}{\chi_*\chi}j_L(k\chi)
    =\int_0^X\big[\tfrac{j_L(x)}x-\tfrac{j_L(x)}X\big]dx$, $X=k\chi_*$: cumulative Simpson on a grid of
    `step` in $x$, the last part to $X$ by five-point Gauss--Legendre. Independent of the
    interface's grid in $\eta$, its Bessel table and its trapezoid."""
    lens_ell = np.asarray(lens_ell, dtype=int)
    big_x = np.asarray(k, dtype=float) * chi_star
    x = np.arange(0.0, float(big_x.max()) + 2.0 * step, step)
    nodes, weights = np.polynomial.legendre.leggauss(5)
    out = np.zeros((lens_ell.size, big_x.size))
    for i, big_l in enumerate(lens_ell):
        j = spherical_jn(int(big_l), x)
        over = np.divide(j, x, out=np.zeros_like(j), where=x > 0.0)
        first, second = cumulative_simpson(over, x=x, initial=0.0), cumulative_simpson(j, x=x, initial=0.0)
        m = np.minimum((big_x / step).astype(int), x.size - 1)
        lo = x[m]
        half = 0.5 * (big_x - lo)
        xs = lo[:, None] + half[:, None] * (nodes[None, :] + 1.0)
        js = spherical_jn(int(big_l), xs)
        tail = half * np.sum(weights[None, :] * js * (1.0 / xs - 1.0 / big_x[:, None]), axis=1)
        out[i] = first[m] - second[m] / big_x + tail
    return out


def geometric_check(tr: s24.Transfer) -> dict:
    r"""(z2) on Einstein--de Sitter: the lensing transfer against $-2\Phi_A(k)G_L(k)$ over $L\le2000$,
    as a share of its largest, at both steps; and how far $\Phi_A+\Phi_H$ is from zero today."""
    env = s24.environment(MODEL, tr.configuration, K_MAXES[MODEL])
    chi_star = float(env.background.eta_0) - float(env.eta_star)
    keep = tr.lensing_ell <= TOP
    ours = np.asarray(tr.lensing)[keep]
    phi_a, phi_h = np.asarray(tr.potentials_today)
    scale = float(np.max(np.abs(ours)))
    misses, references = [], []
    for step in Z2_STEPS:
        theirs = -2.0 * phi_a[None, :] * geometric_integral(tr.lensing_ell[keep], tr.k, chi_star, step)
        references.append(theirs)
        misses.append(float(np.max(np.abs(ours - theirs)) / scale))
    # Where the residual comes from, recorded and not gated: at a few modes, the transfer's own
    # trapezoid in eta with Phi_A held, on its grid and on one four times finer, against the
    # independent reference.
    eta = np.asarray(env.eta, dtype=float)
    fine = np.interp(np.arange(4 * (eta.size - 1) + 1) / 4.0, np.arange(eta.size), eta)
    sampled = np.unique(np.linspace(0, tr.k.size - 1, 6).astype(int))
    grids = {}
    for name, grid in (("transfer's grid", eta), ("four times finer", fine)):
        chi = float(env.background.eta_0) - grid
        weight = s24.lensing_weight(chi, chi_star)
        worst = 0.0
        for j in sampled:
            for i, big_l in enumerate(tr.lensing_ell[keep]):
                mine = -np.trapezoid(2.0 * phi_a[j] * weight * spherical_jn(int(big_l), tr.k[j] * chi), grid)
                worst = max(worst, float(abs(mine - references[-1][i, j]) / scale))
        grids[name] = worst
    return {"misses": misses, "steps": list(Z2_STEPS), "chi_star": chi_star,
            "steps_agree": float(np.max(np.abs(references[0] - references[1])) / scale),
            "trapezoid": grids, "modes": [float(tr.k[j]) for j in sampled],
            "stress": float(np.max(np.abs(phi_a + phi_h)) / np.max(np.abs(phi_a)))}


def _read(rows, kind, setting, top):
    picked = [(l, c) for k, s, l, c in rows if k == kind and s == setting and l <= top]
    ell, values = zip(*picked)
    return np.array(ell, dtype=int), np.array(values)


def gates(rows, found) -> dict:
    """(t), (u) and (v) from the record's spectra; (t3) where CAMB is installed."""
    t_ell, cl = _read(rows, "T", "released", TOP)
    p_ell, cpsi = _read(rows, "psi", "released", TOP)
    c_every, p_every = s24._remapping_inputs(t_ell, cl, p_ell, cpsi)
    full, _ = remap(c_every, p_every)
    window = slice(OUT[0], OUT[1] + 1)
    ell = np.arange(c_every.size, dtype=float)
    d = ell * (ell + 1.0) / (2.0 * np.pi)
    quarter = lensed_change(c_every, p_every / 4.0)
    out = {}
    out["t1"] = float(np.max(np.abs(d * quarter - d * full / 4.0)[window])
                      / np.max(np.abs(d * full / 4.0)[window]))
    weight = 2.0 * ell + 1.0
    out["t2"] = float(abs(np.sum((weight * full)[2:])) / np.sum((weight * c_every)[2:]))
    try:
        from camb import correlations
    except ImportError:
        out["t3"] = None
    else:
        cls = np.zeros((c_every.size, 4))
        cls[:, 0] = c_every * d
        theirs = correlations.lensed_cls(cls, p_every * (ell * (ell + 1.0)) ** 2 / (2.0 * np.pi),
                                         lmax=c_every.size - 1, delta_cls=True,
                                         theta_max=None)[:, 0]
        theirs = theirs / np.where(d > 0, d, 1.0)
        out["t3"] = float(np.max(np.abs(full - theirs)[window] / c_every[window]))
    # (u): one C^psi, the two settings' unlensed spectra.
    t4_ell, cl4 = _read(rows, "T", "polarised", TOP)
    p4_ell, cpsi4 = _read(rows, "psi", "polarised", TOP)
    c4_every, p4_every = s24._remapping_inputs(t4_ell, cl4, p4_ell, cpsi4)
    full4, _ = remap(c4_every, p_every)
    difference, _ = remap(c4_every - c_every, p_every)
    out["u"] = float(np.max(np.abs((full4 - full) - difference)[window] / c_every[window]))
    out["u_psi"] = float(np.max(np.abs(p4_every - p_every)[2:TOP + 1] / p_every[2:TOP + 1]))
    out["u_shift"] = float(np.max(np.abs(full4 - full)[window] / c_every[window]))
    # (v): the top raised by half.
    tr_ell, clr = _read(rows, "T", "released", RAISED)
    pr_ell, cpsir = _read(rows, "psi", "released", RAISED)
    raised, _ = remap(*s24._remapping_inputs(tr_ell, clr, pr_ell, cpsir, top=RAISED))
    out["v"] = float(np.max(np.abs(raised[:TOP + 1] - full)[window] / c_every[window]))
    out["w1"], out["w2"] = found["w1"], found["w2"]
    # (w3): the whole-sky remapping at 2 A_s, both spectra doubled, less twice at A_s, less twice
    # the change at A_s; recorded as a share of C_l and in (t1)'s measure, beside (t1).
    doubled, _ = remap(2.0 * c_every, 2.0 * p_every)
    departure = doubled - 4.0 * full
    out["w3"] = float(np.max(np.abs(departure[window]) / c_every[window]))
    out["w3_t1"] = float(np.max(np.abs(d * departure)[window])
                         / np.max(np.abs(d * 2.0 * full)[window]))
    # (s)'s production clause: the lensed spectra in the two threadings, as D44's agree.
    tc_ell, cl_cdm = _read(rows, "T_cdm", "released", TOP)
    c_cdm, _ = s24._remapping_inputs(tc_ell, cl_cdm, p_ell, cpsi)
    full_cdm, _ = remap(c_cdm, p_every)
    out["s_production"] = float(np.max(np.abs((c_cdm + full_cdm) - (c_every + full))[window]
                                       / c_every[window]))
    if any(r[0] == "psi_a" for r in rows):
        _, ca = _read(rows, "psi_a", "released", TOP)
        _, ch = _read(rows, "psi_h", "released", TOP)
        out["halves"] = float(np.max(np.abs(ca - ch) / (0.5 * (ca + ch))))
    else:
        out["halves"] = None
    if found.get("model") == "CDM":
        out["z1"] = out["halves"]
        out["z2"] = found["z2"]["misses"][-1]
    out["largest_change"] = float(np.max(np.abs(full[window]) / c_every[window]))
    return out


def _write_csv(rows, found, stamp: str) -> None:
    path = ROOT.joinpath(*bgs.csv_rel(CSV_REL, MODEL))
    with path.open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"# sources: {stamp}\n")
        fh.write(f"# summary: {found!r}\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(("spectrum", "setting", "ell", "cl"))
        for row in rows:
            w.writerow([row[0], row[1], repr(row[2]), repr(row[3])])


def _from_csv():
    path = ROOT.joinpath(*bgs.csv_rel(CSV_REL, MODEL))
    here = _digest(__file__)
    if not path.exists():
        print("REFUSED: no record to replot; run without --replot.")
        return None
    with path.open(encoding="utf-8") as fh:
        stamp = fh.readline().strip().removeprefix("# sources: ")
        summary = ast.literal_eval(fh.readline().strip().removeprefix("# summary: "))
        rows = [(r[0], r[1], float(r[2]), float(r[3])) for r in csv.reader(fh)
                if r and r[0] in ("T", "T_cdm", "psi", "psi_a", "psi_h")]
    if stamp != here:
        print(f"REFUSED: the CSV carries {stamp or 'nothing'} and this tree's sources are "
              f"{here}. --replot draws only numbers this code computed (T-54); run without it.")
        return None
    return rows, summary, here


def report(rows, found, stamp: str) -> int:
    lines: list[str] = []

    def say(text: str = "") -> None:
        print(text)
        lines.append(text)

    say(__doc__.split("USAGE")[0].rstrip())
    say()
    say(f"sources: {stamp}")
    say(f"background: {bgs.NAME[found.get('model', 'PLANCK')]}, at Planck's (A_s, n_s)")
    say(f"modes: {found['k_modes']} to k = {K_MAXES[MODEL]:.0f}; production top {found['top']}, "
        f"raised to {found['raised']}")
    say(f"the k grid: dropping its top tenth moves C_l by {found['truncation']:.1e} and "
        f"C^psi_L by {found['lensing_truncation']:.1e}; the samples' interpolation "
        f"{found['certificate']['lensing_interpolation']:.1e}")
    g = gates(rows, found)
    say(f"the lensing change, largest: {g['largest_change']:.2e} of C_l over l = 2 to 1000; "
        f"Delta C_l at every l to {TOP} is in the record (rows 'delta')")
    say(f"G-34c (w3) recorded: the whole-sky remapping at 2 A_s less twice at A_s departs from twice the "
        f"change by {g['w3']:.2e} of C_l; in (t1)'s measure {g['w3_t1']:.2e}, "
        f"{g['w3_t1'] / g['t1']:.2f} times (t1) (8/3 with one next order alone): (t1) bounds it")
    say(f"G-32 (u) recorded: C^psi_L moves by {g['u_psi']:.1e} between the settings; the lensed "
        f"spectrum's change moves by {g['u_shift']:.1e} of C_l")
    if g.get("halves") is not None:
        say(f"the deflection's halves, Phi_A alone and -Phi_H alone: their spectra differ by "
            f"{g['halves']:.1e} at most, L = 2 to {TOP}")
    say()
    names = {"t1": "G-31a (t1) quartic, in D_l", "t2": "G-31b (t2) the variance is conserved",
             "t3": "G-31c (t3) CAMB's correlation-function method on the same inputs",
             "u": "G-32 (u) the two settings' changes, one C^psi", "v": "G-33 (v) the top raised by half",
             "w1": "G-34a (w1) the interface against the direct route",
             "w2": "G-34b (w2) Eq. (78) quadratic in A_s",
             "s_production": "G-30 (s) production: the lensed spectrum in the two threadings"}
    if found.get("model") == "CDM":
        z = found["z2"]
        say(f"G-37b (z2) the independent quadrature: {z['misses'][0]:.1e} at step {z['steps'][0]}, "
            f"{z['misses'][1]:.1e} at {z['steps'][1]}; its two steps agree to {z['steps_agree']:.1e} "
            f"of the transfer's largest (the reference is converged below a hundredth of the gate); "
            f"chi_* = {z['chi_star']:.5f}; Phi_A + Phi_H today, at most {z['stress']:.1e} of Phi_A")
        say("G-37b (z2) recorded, where the residual comes from: the transfer's own trapezoid in eta with "
            "Phi_A held, at k = " + ", ".join(f"{k:.1f}" for k in z["modes"]) + ", misses the "
            "reference by " + ", ".join(f"{v:.1e} on {n}" for n, v in z["trapezoid"].items()))
        names["z1"] = "G-37a (z1) Einstein-de Sitter: the halves' C^psi_L agree"
        names["z2"] = "G-37b (z2) Einstein-de Sitter: the lensing transfer is its geometric integral"
    sound = True
    for key, name in names.items():
        value = g[key]
        if value is None:
            say(f"NOT RUN  {name}: CAMB is not installed here; --replot runs it where it is")
            sound = False
            continue
        ok = value < TOLERANCE[key]
        if key == "z2":
            ok = ok and found["z2"]["steps_agree"] < 1e-2 * TOLERANCE["z2"]
        sound &= ok
        say(f"{'PASS' if ok else 'FAIL'}  {name}: {value:.2e} against {TOLERANCE[key]:.0e}")
    ROOT.joinpath(*bgs.txt_rel(TXT_REL, MODEL)).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return 0 if sound else 1


def main() -> int:
    global MODEL
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", default="PLANCK", choices=bgs.CHOICES,
                    help="the background (v1.7.0); Planck's records keep their names")
    ap.add_argument("--setting", choices=sorted(SETTINGS))
    ap.add_argument("--chunk", type=int)
    ap.add_argument("--chunks", type=int, default=CHUNKS)
    ap.add_argument("--replot", action="store_true")
    args = ap.parse_args()
    MODEL = bgs.key(args.model)
    if args.chunk is not None:
        if args.setting is None:
            ap.error("--chunk needs --setting")
        run_chunk(args.setting, args.chunk, args.chunks)
        return 0
    if not args.replot:
        rows, found = score({s: transfer(s, args.chunks) for s in SETTINGS})
        _write_csv(rows, found, _digest(__file__))
    loaded = _from_csv()
    if loaded is None:
        return 1
    return report(*loaded)


if __name__ == "__main__":
    raise SystemExit(main())
