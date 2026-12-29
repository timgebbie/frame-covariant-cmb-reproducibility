#!/usr/bin/env python3
r"""D47 --- the tight-coupling transition (A-5) on the spectrum: its convergence and its record.

QUESTION
    With the photons carried through the end of tight coupling
    (`functions.spectra.transition`, supplement `sec:a5-construction`), is the
    spectrum converged in the construction's own numerical choices, and what
    does A-5 do to the heights, step by step?

WHAT IS MEASURED, on PLANCK_MODEL_PHOTONS with F9's environment, k grid and multipoles
    1. GATE (l), registered 26 November 2026: doubling the hierarchy's
       `ell_max`, halving both switch thresholds, and moving the end of the
       reading from $1-W=10^{-4}$ to $10^{-5}$ each move $D_\ell$ by less than
       $10^{-4}$ of its maximum over $2\le\ell\le1000$.
    2. THE RECORD, not gated (the PI, 26 November):
       - the heights relative to $\ell=30$ at the maxima $\ell=210$, 480 and
         720, at $\ell=840$, and as the rms over $30\le\ell\le990$, against
         CAMB and CLASS (both run with helium), for the step before A-5 and
         for A-5;
       - A-5 taken apart in four, each step against the one before: remove
         the factor alone; carry the hierarchy through the transition, the
         Doppler slot still reading the photons' dipole and no quadrupole
         slot; read the baryons' own velocity; add the quadrupole slot;
       - the polarised sensitivity, $\bar f_2=\tfrac14$ in the hierarchy and
         the fourth slot, against the released $\tfrac1{10}$, beside the
         registration's brackets: T-21's envelope at $\eta_*$ and over the
         visibility, from the start (T-209) and from $z=3000$ as registered,
         read at $k=\ell/r_\theta$, the registration's estimator;
       - the same brackets on the spectrum: the step-2 spectrum with its
         scattering slots under each envelope in place of v1.4.0's factor.
         A-5's heights are read against these, since a height is a ratio of
         spectra and at $\ell$ the spectrum carries power from
         $k>\ell/r_\theta$.

HOW
    Every spectrum is the Newtonian frame's: one solve, F9's three slots and
    the fourth, F9's projection. The frame test is F9's and D44's. Each
    configuration is checkpointed per mode outside the tree, keyed on the
    code and the configuration (T-202), so a run that dies resumes.

    python scripts/diagnostic_d47_the_transition.py            # compute, write, report
    python scripts/diagnostic_d47_the_transition.py --replot   # report from the stamped CSV
    python scripts/diagnostic_d47_the_transition.py --configuration 3   # one spectrum's cache

    `--configuration N` fills the cache of the N-th configuration (0 to 8, in
    the order of `CONFIGURATIONS`) and writes nothing in the tree, so the nine
    spectra can be computed by nine processes, on any machine with this
    commit checked out, and the run without it finds them done.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import os
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _fingerprint import source_fingerprint as _digest  # noqa: E402

from functions.background.flrw import (  # noqa: E402
    PLANCK_H,
    PLANCK_MODEL_PHOTONS,
    PLANCK_N_S,
    PLANCK_OMEGA_B_H2,
)
from functions.spectra import two_frame  # noqa: E402
from functions.spectra.acoustic import baryon_photon_ratio  # noqa: E402
from functions.spectra.angular import cl_covariant_route, d_ell  # noqa: E402
from functions.spectra.bessel_table import BesselTable  # noqa: E402
from functions.spectra.decoupling import (  # noqa: E402
    F2_ANISOTROPIC,
    F2_POLARISED,
    diffusion_scale,
)
from functions.spectra.integral_solution import required_multipoles  # noqa: E402
from functions.spectra.line_of_sight import kernel_set, three_slots  # noqa: E402
from functions.spectra.pipeline import primordial_power, required_k_points  # noqa: E402
from functions.spectra.transfer import shape_parameter  # noqa: E402
from functions.spectra.transition import SWITCH  # noqa: E402

CSV_REL = ("diagnostics", "d47-the-transition.csv")

#: F9's multipoles and k ceiling (the same lines as `figure_f9_acoustic_spectrum`).
ELLS = np.unique(np.concatenate([
    np.array([2, 4, 7, 11, 16, 22]),
    np.arange(30, 1001, 30),
]))
K_MAX = 1500.0
REFERENCE_VERSION = "v1.2.0"
HEIGHTS_AT = (210, 480, 720, 840)

#: The configurations, each a full spectrum: (environment, A5_READING, solve options).
CONFIGURATIONS = {
    "A-5": ("a5", {}, {}),
    "(l) ell_max doubled": ("a5", {}, {"ell_max": 64}),
    "(l) switch thresholds halved": ("a5", {}, {"switch": 0.5 * SWITCH}),
    "(l) read end at 1e-5": ("a5", {}, {"read_end": 1e-5}),
    "step 2: the held pair, step 2's factor": ("held", {}, {}),
    "1. the factor removed": ("held", {"factor": False}, {}),
    "2. the hierarchy through the transition": (
        "a5", {"doppler": "photons", "quadrupole": False}, {}),
    "3. the baryons' own velocity": ("a5", {"quadrupole": False}, {}),
    "A-5, polarised (fbar_2 = 1/4)": ("polarised", {}, {}),
}
GATE_L = ("(l) ell_max doubled", "(l) switch thresholds halved", "(l) read end at 1e-5")
#: The step before A-5. Its scattering and integrated slots are kept per mode,
#: undamped, so that T-21's envelopes can stand on the spectrum in place of
#: v1.4.0's factor (`brackets_on_the_spectrum`).
STEP_TWO = "step 2: the held pair, step 2's factor"
IN_FOUR = ("step 2: the held pair, step 2's factor", "1. the factor removed",
           "2. the hierarchy through the transition", "3. the baryons' own velocity",
           "A-5")


def environment(kind: str):
    bg = PLANCK_MODEL_PHOTONS
    f_2 = {"a5": F2_ANISOTROPIC, "held": F2_POLARISED, "polarised": F2_POLARISED}[kind]
    return two_frame.build_environment(
        K_MAX, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda, omega_r=bg.omega_r,
        omega_b_h2=PLANCK_OMEGA_B_H2, transfer_gamma=shape_parameter(bg.omega_m, PLANCK_H),
        hubble_h=PLANCK_H, f_2=f_2, line_of_sight_weight="printed",
        acoustic_start="radiation era", potential="solved",
        transition="held" if kind == "held" else "a5")


def spectrum(name: str, envs: dict) -> tuple[np.ndarray, tuple | None]:
    """One configuration's D_l on ELLS, Newtonian frame, checkpointed per mode.

    For the step before A-5 it also returns its slots, `(k, scattering,
    integrated, factor)`: the Sachs--Wolfe and Doppler slots summed and
    undamped, the integrated slot, and v1.4.0's factor, per mode, so that
    `transfer = factor * scattering + integrated` mode by mode.
    """
    kind, reading, options = CONFIGURATIONS[name]
    env = envs[kind]
    eta_0 = float(env.background.eta_0)
    r_theta = float(eta_0 - env.eta_star)
    k_com = np.linspace(0.05, K_MAX, required_k_points(K_MAX, r_theta))
    needed = required_multipoles(ELLS)
    table = BesselTable.build(ell_max=int(needed.max()), ells=needed,
                              x_max=float(k_com.max() * (eta_0 - env.eta[0])) + 20.0)
    key = hashlib.sha256((_digest(__file__) + repr((name, kind, sorted(reading.items()),
                                                    sorted(options.items()),
                                                    k_com.size, K_MAX))).encode()).hexdigest()[:16]
    cache = Path(os.environ.get("D47_CACHE", tempfile.gettempdir())) / f"d47-{key}.npz"
    transfer = np.zeros((ELLS.size, k_com.size))
    keep = name == STEP_TWO
    kept = {"scattering": np.zeros_like(transfer), "integrated": np.zeros_like(transfer),
            "factor": np.zeros(k_com.size)} if keep else {}
    start = 0
    if cache.exists():
        try:
            with np.load(cache) as held:          # closed before any replace (T-220)
                if held["transfer"].shape == transfer.shape and all(n in held.files for n in kept):
                    transfer, start = held["transfer"].copy(), int(held["done"])
                    kept = {n: held[n].copy() for n in kept}
                print(f"      {name}: resuming at mode {start} of {k_com.size}", flush=True)
        except Exception as exc:      # a bad cache is a recompute, not an error
            print(f"      {name}: cache unreadable ({exc}); recomputing", flush=True)
    t0 = time.time()
    two_frame.A5_READING.clear()
    two_frame.A5_READING.update(reading)
    try:
        for j, k in enumerate(k_com):
            if j < start:
                continue
            k = float(k)
            kern = kernel_set(ELLS, k, eta=env.eta, eta_0=eta_0, table=table)
            history = two_frame.mode_history(k, env, **options)
            newtonian, _ = two_frame.coefficient_sets(k, env, source="paper 1",
                                                      history=history)
            sources, damping = two_frame.line_of_sight_inputs(k, newtonian, env)
            slots = three_slots(kern, sources)
            transfer[:, j] = slots.transfer(damping)
            if keep:
                kept["scattering"][:, j] = slots.sachs_wolfe + slots.doppler
                kept["integrated"][:, j] = slots.integrated
                kept["factor"][j] = damping
            if (j + 1) % 50 == 0 or j + 1 == k_com.size:
                tmp = cache.with_suffix(".tmp.npz")
                np.savez(tmp, transfer=transfer, done=j + 1, **kept)
                os.replace(tmp, cache)
                if (j + 1) % 500 == 0:
                    print(f"      {name}: mode {j + 1:5d} of {k_com.size} "
                          f"({time.time() - t0:.0f} s)", flush=True)
    finally:
        two_frame.A5_READING.clear()
    power = primordial_power(k_com, n_s=PLANCK_N_S, amplitude=1.0)
    d = d_ell(ELLS, np.array([cl_covariant_route(int(l), k_com, transfer[i], power)
                              for i, l in enumerate(ELLS)]))
    if not keep:
        return d, None
    return d, (k_com, kept["scattering"], kept["integrated"], kept["factor"])


def reference(name: str) -> tuple[np.ndarray, np.ndarray]:
    ell, cl = [], []
    with (ROOT / "reference" / f"{name}-tt-{REFERENCE_VERSION}.csv").open(encoding="utf-8") as fh:
        for row in csv.reader(fh):
            if not row or row[0].startswith("#") or row[0] == "ell":
                continue
            ell.append(int(row[0]))
            cl.append(float(row[1]))
    return np.array(ell), np.array(cl)


def heights(d: np.ndarray) -> np.ndarray:
    """D_l / D_30 on ELLS."""
    return d / float(np.interp(30.0, ELLS, d))


def against(d: np.ndarray, ref: np.ndarray) -> dict:
    """The heights' residuals against a reference's, at the registered points and as an rms."""
    h, r = heights(d), heights(ref)
    band = (ELLS >= 30) & (ELLS <= 990)
    out = {f"l = {l}": float(np.interp(l, ELLS, h) / np.interp(l, ELLS, r) - 1.0)
           for l in HEIGHTS_AT}
    out["rms, 30 <= l <= 990"] = float(np.sqrt(np.mean((h[band] / r[band] - 1.0) ** 2)))
    return out


def brackets(env) -> dict:
    r"""T-21's two envelopes on $C_\ell$, relative to $\ell=30$ and to v1.4.0's factor.

    At $\eta_*$: $e^{-2(k/k_D(\eta_*))^2}$; over the visibility:
    $[\int\mathcal V e^{-(k/k_D(\eta))^2}\mathrm d\eta]^2$; both with 8/9 at
    $R(\eta)$ over v1.4.0's factor ($16/15$ at $R=0$), at $k=\ell/r_\theta$, and
    the released over the polarised. Each from the start (T-209) and from
    $z=3000$, as registered.
    """
    rec, bg = env.recombination, env.background
    r = baryon_photon_ratio(np.asarray(bg.a_of_eta(rec.eta)), omega_b_h2=env.omega_b_h2)
    r_theta = float(bg.eta_0 - env.eta_star)
    released_factor = diffusion_scale(rec, r_of_eta=np.zeros_like(rec.eta), f_2=F2_POLARISED)
    out = {}
    for start in ("big bang", "history"):
        kd = {f2: diffusion_scale(rec, r_of_eta=r, f_2=f2, start=start)
              for f2 in (F2_ANISOTROPIC, F2_POLARISED)}
        k_d_star = {f2: float(kd[f2](env.eta_star)) for f2 in kd}
        k_d_eta = {f2: kd[f2](env.eta) for f2 in kd}
        k_d_140 = float(released_factor(env.eta_star))

        def at_star(k, f2):
            return math.exp(-2.0 * (k / k_d_star[f2]) ** 2)

        def over_v(k, f2):
            return float(np.trapezoid(env.visibility * np.exp(-(k / k_d_eta[f2]) ** 2),
                                      env.eta)) ** 2

        def v140(k, _f2=None):
            return math.exp(-2.0 * (k / k_d_140) ** 2)

        def rel(f, f2, l):
            return f(l / r_theta, f2) / f(30.0 / r_theta, f2)

        a, p = F2_ANISOTROPIC, F2_POLARISED
        for l in HEIGHTS_AT:
            out[f"envelope at eta_*, from {start}, l = {l}"] = (
                rel(at_star, a, l) / rel(v140, a, l))
            out[f"envelope over the visibility, from {start}, l = {l}"] = (
                rel(over_v, a, l) / rel(v140, a, l))
            out[f"released over polarised at eta_*, from {start}, l = {l}"] = (
                rel(at_star, a, l) / rel(at_star, p, l))
            out[f"released over polarised over the visibility, from {start}, l = {l}"] = (
                rel(over_v, a, l) / rel(over_v, p, l))
    return out


def brackets_on_the_spectrum(slots: tuple, env) -> dict:
    r"""T-21's two envelopes on the step-2 spectrum, in place of v1.4.0's factor.

    The registration's estimator (`brackets`) reads each $\ell$ at the one
    $k=\ell/r_\theta$. A height is a ratio of spectra, and at $\ell$ the
    spectrum carries power from $k>\ell/r_\theta$ through the projection and
    the Doppler slot's $j_\ell'$, so the bracket a height is read against is
    measured on the spectrum: the step before A-5, slot by slot per mode, with
    its scattering slots multiplied by $e^{-(k/k_D(\eta_*))^2}$ or by
    $\int\mathcal V e^{-(k/k_D(\eta))^2}\mathrm d\eta$ in place of v1.4.0's
    factor, the integrated slot untouched. 8/9 at $R(\eta)$, and the released
    over the polarised; relative to $\ell=30$ and to the step-2 spectrum. Each
    from the start (T-209) and from $z=3000$.
    """
    k_com, scattering, integrated, factor = slots
    rec, bg = env.recombination, env.background
    r = baryon_photon_ratio(np.asarray(bg.a_of_eta(rec.eta)), omega_b_h2=env.omega_b_h2)
    eta, visibility = np.asarray(env.eta, dtype=float), np.asarray(env.visibility, dtype=float)
    power = primordial_power(k_com, n_s=PLANCK_N_S, amplitude=1.0)

    def heights_with(f: np.ndarray) -> np.ndarray:
        t = f[None, :] * scattering + integrated
        return heights(d_ell(ELLS, np.array([cl_covariant_route(int(l), k_com, t[i], power)
                                             for i, l in enumerate(ELLS)])))

    def at(h: np.ndarray, l: int) -> float:
        return float(np.interp(l, ELLS, h))

    base = heights_with(factor)
    out = {}
    for start in ("big bang", "history"):
        envelope = {}
        for f2 in (F2_ANISOTROPIC, F2_POLARISED):
            k_d = diffusion_scale(rec, r_of_eta=r, f_2=f2, start=start)
            inverse_square = 1.0 / np.asarray(k_d(eta), dtype=float) ** 2
            star = 1.0 / float(k_d(env.eta_star)) ** 2
            envelope[f2] = (
                heights_with(np.exp(-k_com**2 * star)),
                heights_with(np.array([np.trapezoid(visibility * np.exp(-k**2 * inverse_square), eta)
                                       for k in k_com])))
        (a_star, a_vis), (p_star, p_vis) = envelope[F2_ANISOTROPIC], envelope[F2_POLARISED]
        for l in HEIGHTS_AT:
            out[f"on the spectrum, envelope at eta_*, from {start}, l = {l}"] = (
                at(a_star, l) / at(base, l))
            out[f"on the spectrum, envelope over the visibility, from {start}, l = {l}"] = (
                at(a_vis, l) / at(base, l))
            out[f"on the spectrum, released over polarised at eta_*, from {start}, l = {l}"] = (
                at(a_star, l) / at(p_star, l))
            out[f"on the spectrum, released over polarised over the visibility, from {start}, "
                f"l = {l}"] = at(a_vis, l) / at(p_vis, l)
    return out


def compute() -> dict:
    envs = {kind: environment(kind) for kind in ("a5", "held", "polarised")}
    d, step_two_slots = {}, None
    for name in CONFIGURATIONS:
        print(f"    {name}", flush=True)
        d[name], kept = spectrum(name, envs)
        step_two_slots = kept if kept is not None else step_two_slots
    ref = {n: d_ell(*reference(n.lower())) for n in ("CAMB", "CLASS")}
    ref = {n: np.interp(ELLS, reference(n.lower())[0], v) for n, v in ref.items()}
    released = d["A-5"]
    top = float(np.max(np.abs(released[(ELLS >= 2) & (ELLS <= 1000)])))
    found = {"spectra": d, "references": ref,
             "gate (l)": {name: float(np.max(np.abs(d[name] - released)) / top)
                          for name in GATE_L},
             "heights": {f"{name} against {n}": against(d[name], ref[n])
                         for name in ("step 2: the held pair, step 2's factor", "A-5",
                                      "A-5, polarised (fbar_2 = 1/4)")
                         for n in ref},
             "in four": {},
             "brackets": {**brackets(envs["a5"]),
                          **brackets_on_the_spectrum(step_two_slots, envs["held"])}}
    for before, after in zip(IN_FOUR[:-1], IN_FOUR[1:]):
        hb, ha = heights(d[before]), heights(d[after])
        found["in four"][after] = {f"l = {l}": float(np.interp(l, ELLS, ha)
                                                     / np.interp(l, ELLS, hb) - 1.0)
                                   for l in HEIGHTS_AT}
    hb, ha = heights(d["A-5, polarised (fbar_2 = 1/4)"]), heights(released)
    found["polarised"] = {f"released over polarised, l = {l}": float(
        np.interp(l, ELLS, ha) / np.interp(l, ELLS, hb)) for l in HEIGHTS_AT}
    return found


def _write_csv(found: dict, stamp: str) -> None:
    path = ROOT.joinpath(*CSV_REL)
    with path.open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"# sources: {stamp}\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["part", "quantity", "values"])
        w.writerow(["spectra", "ell", *[str(int(l)) for l in ELLS]])
        for name, v in {**found["spectra"], **found["references"]}.items():
            w.writerow(["spectra", name, *[repr(float(x)) for x in v]])
        for part in ("gate (l)", "brackets", "polarised"):
            for q, v in found[part].items():
                w.writerow([part, q, repr(float(v))])
        for part in ("heights", "in four"):
            for name, row in found[part].items():
                for q, v in row.items():
                    w.writerow([part, f"{name} | {q}", repr(float(v))])


def _from_csv() -> tuple[dict, str] | None:
    path = ROOT.joinpath(*CSV_REL)
    here = _digest(__file__)
    stamp = ""
    if path.exists():
        with path.open(encoding="utf-8") as fh:
            stamp = fh.readline().strip().removeprefix("# sources: ")
    if stamp != here:
        print(f"REFUSED: the CSV carries {stamp or 'nothing'} and this tree's sources "
              f"are {here}. --replot draws only numbers this code computed (T-54); run "
              "without it first.")
        return None
    found: dict = {"spectra": {}, "gate (l)": {}, "brackets": {}, "polarised": {},
                   "heights": {}, "in four": {}}
    with path.open(encoding="utf-8") as fh:
        rows = [r for r in csv.reader(fh) if r and not r[0].startswith("#")][1:]
    for part, q, *vals in rows:
        if part == "spectra":
            if q != "ell":
                found["spectra"][q] = np.array([float(v) for v in vals])
        elif part in ("heights", "in four"):
            name, quantity = q.split(" | ")
            found[part].setdefault(name, {})[quantity] = float(vals[0])
        else:
            found[part][q] = float(vals[0])
    return found, here


def report(found: dict, stamp: str) -> int:
    say = print
    say("D47 --- the tight-coupling transition (A-5) on the spectrum, PLANCK_MODEL_PHOTONS")
    say(f"sources: {stamp}")
    say("\n1. GATE (l): max |dD_l| / max D_l over 2 <= l <= 1000   (registered < 1e-4)")
    worst = 0.0
    for q, v in found["gate (l)"].items():
        worst = max(worst, v)
        say(f"   {q:32s} {v:.2e}   {'PASS' if v < 1e-4 else 'FAIL'}")
    say("\n2. THE HEIGHTS relative to l = 30, against the references (recorded)")
    for name, row in found["heights"].items():
        say(f"   {name}: " + ", ".join(f"{q} {v:+.2%}" for q, v in row.items()))
    say("\n   A-5 in four, each step's heights over the step before:")
    for name, row in found["in four"].items():
        say(f"   {name}: " + ", ".join(f"{q} {v:+.2%}" for q, v in row.items()))
    say("\n   the polarised sensitivity: " + ", ".join(
        f"{q.split(', ')[-1]} {v:.4f}" for q, v in found["polarised"].items()))
    say("   the registration's brackets, relative to l = 30 and v1.4.0's factor:")
    for q, v in found["brackets"].items():
        say(f"     {q}: {v:.4f}")
    say("\n   A-5 over the step before, against the bracket on the spectrum (from the start;")
    say("   a height outside it is a finding about the tail, not a failure):")
    for l in HEIGHTS_AT:
        step = _over_step_two(found, l)
        lo = found["brackets"].get(f"on the spectrum, envelope over the visibility, from big bang, l = {l}")
        hi = found["brackets"].get(f"on the spectrum, envelope at eta_*, from big bang, l = {l}")
        if step is None or lo is None or hi is None:
            continue
        inside = min(lo, hi) <= step <= max(lo, hi)
        say(f"     l = {l}: {step:.4f} in [{min(lo, hi):.4f}, {max(lo, hi):.4f}]"
            f"   {'inside' if inside else 'OUTSIDE: the tail'}")
    return 0 if worst < 1e-4 else 1


def _over_step_two(found: dict, l: int) -> float | None:
    """A-5's height over the step before, relative to l = 30, from the kept spectra."""
    spectra = found["spectra"]
    if "A-5" not in spectra or STEP_TWO not in spectra:
        return None
    a, b = heights(np.asarray(spectra["A-5"])), heights(np.asarray(spectra[STEP_TWO]))
    return float(np.interp(l, ELLS, a) / np.interp(l, ELLS, b))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--replot", action="store_true",
                    help="rewrite the report from the stamped CSV alone")
    ap.add_argument("--configuration", type=int, choices=range(len(CONFIGURATIONS)),
                    help="fill one configuration's cache and write nothing in the tree")
    args = ap.parse_args()
    if args.configuration is not None:
        name = list(CONFIGURATIONS)[args.configuration]
        kind = CONFIGURATIONS[name][0]
        print(f"    {name}", flush=True)
        spectrum(name, {kind: environment(kind)})
        print(f"    {name}: cache complete", flush=True)
        return 0
    if not args.replot:
        _write_csv(compute(), _digest(__file__))
    loaded = _from_csv()
    if loaded is None:
        return 1
    return report(*loaded)


if __name__ == "__main__":
    raise SystemExit(main())
