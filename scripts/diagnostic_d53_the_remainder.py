r"""D53: v1.6.0's remainder, recorded beside Step 1's drift on the control's pairs (not gated).

The remainder is every $O(\varepsilon^2)$ product of two $O(\varepsilon)$ quantities that the second-order
operator applies to the $O(\varepsilon)$ radiation field, other than the drift (P1-T's specification
of 23 December, registered in v1.6.13). It is carried in $Y=\frac14(\Pi/\bar\Pi_\varnothing-1)$, whose
first-order part is $\delta T/\bar T$ with its monopole, and projected along the background ray
with the survival weight, as D49 projects the drift:
$Y^{(2)}_{\rm R}(\mathbf n)=\int_0^{\eta_0}W\,S_{\rm R}\,d\eta$, $W\kappa'=\mathcal V$.

**The products**, for each ordering: the lens mode L supplies $\Phi_A$, $\Phi_H$, $\Phi_H'$,
$\mathbf v_B$, $\delta_b$; the temperature mode T supplies the field. The other ordering swaps them.

- L1 $=-4\Phi_H'^{\,L}Y^T$, the expansion with its lapse;
- L2 $=-4(\mathbf e\cdot\nabla\Phi_A^L)Y^T$, the redshift;
- L3 $=-(\Phi_A^L-\Phi_H^L)\,\mathbf e\cdot\nabla Y^T$, the time delay;
- T1 $=\kappa'(\mathbf v_B^L\cdot\mathbf e)Y^T$; T2 $=3\kappa'(\mathbf v_B^L\cdot\mathbf e)[Y_0^T+\frac1{10}Y^T_{ab}e^ae^b]$;
  T3 $=-\frac23\kappa'\mathbf v_B^L\cdot\mathbf Y_1^T$;
  T4 $=-\frac12\kappa'[(\mathbf v_B^L\cdot\mathbf e)(\mathbf Y_1^T\cdot\mathbf e)-\frac13\mathbf v_B^L\cdot\mathbf Y_1^T]$;
  T5 $=-\frac15\kappa'Y^T_{ab}e^a(v^L_{B\perp})^b$;
  T6 $=(\Phi_A^L+\delta_b^L)\kappa'[Y_0^T+\frac1{10}Y^T_{ab}e^ae^b-Y^T]$;
- the observer's conversion, $-\frac32Y^L_{\ell\ge1}Y^T_{\ell\ge1}-4Y^L_0Y^T_{\ell\ge1}$ at $\mathbf x_0,\eta_0$ (half of
  the first term to each ordering).

**The first-order field, with its monopole.** The drift's field $F$ (`drift_control.field_at_ray_time`,
the three slots with the endpoint at $\eta$) is $-Y$ less its by-parts end point, the monopole
$\Phi_A(\eta)$: $Y=-(F+\Phi_A)$. Measured, not assumed: the restored monopole meets the solve's
$\delta T$ along the ray, weighted by the visibility (`monopole_*` in the record), its dipole is
$i\tau_1\hat{\mathbf k}$ and its quadrupole the solve's $\tau_2\hat k_{\langle a}\hat k_{b\rangle}$. In the same
convention the baryons move with $\mathbf v_B=iv_b\hat{\mathbf k}$, so that $\delta_b'=kv_b-3\Phi_H'$ is
$\delta_b'+\nabla\cdot\mathbf v_B=-3\Phi_H'$.

**The record.** Each product, the conversion and their total, as a share of the drift's largest
angular amplitude over the pair's range of $\ell$ (D49's measure). **The remainder is the summed
cross field**, both orderings together, with the total split at $2\eta_*$ and the total less the
time delay beside it; each ordering's shares follow, as recorded. In one ordering the redshift and
the conversion are large: $Y$ is linear in $\Pi$, so the redshift's rescaling of the brightness
appears as L1 and L2 along the ray and as $-4Y_0Y_{\ell\ge1}$ at the observer, and these undo each
other in the sum. **The caveat:** the part other than L3 depends on the variable at the level of
the excluded terms and is indicative; L3 does not, since $Y$ and $\frac14\ln\Pi$ agree at
$O(\varepsilon)$. P1-T's expected sizes beside
it: L3 near $2\cot\theta_T/(k_L\chi_*)$, L2 a few per cent, T1--T6 and the conversion near $10^{-3}$.

USAGE
    python scripts/diagnostic_d53_the_remainder.py --pair 4    one pair, both orderings, cached
    python scripts/diagnostic_d53_the_remainder.py             every pair, then the record
    python scripts/diagnostic_d53_the_remainder.py --replot    the report from the stamped CSV
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _fingerprint import source_fingerprint as _digest  # noqa: E402

from functions.spectra import drift_control as dc  # noqa: E402
from functions.spectra import interface as s24  # noqa: E402
from functions.spectra import two_frame  # noqa: E402
from functions.spectra.decoupling import F2_DEFAULT  # noqa: E402
from functions.spectra.transfer import shape_parameter  # noqa: E402

CSV_REL = ("diagnostics", "d53-the-remainder.csv")
TXT_REL = ("diagnostics", "d53-the-remainder-v1.6.0.txt")
#: D49's environment: the second-order phase resolved at |k_T + k_L| <= 60.
ENV_K_MAX = 64.0
#: D49's range of l: from 2 to where the drift's amplitude falls below this share of its largest.
RANGE_FLOOR = 1e-3
#: The epochs: the Thomson products live before twice the visibility's peak.
EPOCH_SPLIT = 2.0
PRODUCTS = ("L1", "L2", "L3", "T1", "T2", "T3", "T4", "T5", "T6")
PARTS = PRODUCTS + ("conversion",)
ORDERINGS = ("1", "2", "sum")
#: The record's own checks, not the physics: the restored monopole against the solve, and this
#: drift against D49's, built from Table I's rows.
MONOPOLE_TOLERANCE = 2e-3
DRIFT_TOLERANCE = 1e-6


def environment():
    """D49's: PLANCK on the released path, the Newtonian threading."""
    model = s24.MODELS["PLANCK"]
    bg = model.background
    return two_frame.build_environment(
        ENV_K_MAX, omega_m=bg.omega_m, omega_lambda=bg.omega_lambda, omega_r=bg.omega_r, nu_fraction=bg.nu_fraction,
        omega_b_h2=model.omega_b_h2, transfer_gamma=shape_parameter(bg.omega_m, model.hubble_h),
        hubble_h=model.hubble_h, f_2=F2_DEFAULT, line_of_sight_weight="printed",
        acoustic_start="radiation era", potential="solved", transition="a5")


@dataclass(frozen=True)
class Mode:
    """One first-order mode on the environment's $\\eta$ grid, in $Y$'s convention."""

    k: float
    phi_a: np.ndarray
    phi_h: np.ndarray
    phi_h_prime: np.ndarray
    #: $\mathbf v_B=v\hat{\mathbf k}$, $v=iv_b$.
    v: np.ndarray
    delta_b: np.ndarray
    bracket: tuple
    #: $Y$'s PSTF amplitudes at the time of the ray: $Y_0$, $\mathbf Y_1=y_1\hat{\mathbf k}$,
    #: $Y_{ab}=y_2\hat k_{\langle a}\hat k_{b\rangle}$.
    y0: np.ndarray
    y1: np.ndarray
    y2: np.ndarray
    #: $\sum\mathcal V|Y_0-\delta T|/\sum\mathcal V|\delta T|$, where the solve carries $\delta T$.
    monopole: float


def mode(k: float, env) -> Mode:
    history = two_frame.mode_history(k, env)
    solved = history.solved
    bracket = dc.field_bracket(k, env)
    eta_0 = float(env.background.eta_0)
    nodes, weights = np.polynomial.legendre.leggauss(int(k * eta_0) + 60)
    field, _ = dc.field_at_ray_time(k, nodes, env, bracket)
    t = dc.multipole_amplitudes(field, nodes, weights, 2)
    y0 = -(t[0] + history.phi_a)
    vis = np.asarray(env.visibility, dtype=float)
    ok = np.isfinite(solved.delta_t)
    monopole = float(np.sum(vis[ok] * np.abs(y0[ok] - solved.delta_t[ok]))
                     / np.sum(vis[ok] * np.abs(solved.delta_t[ok])))
    return Mode(k=float(k), phi_a=history.phi_a, phi_h=history.phi_h,
                phi_h_prime=history.phi_h_prime, v=1j * np.asarray(solved.v_b, dtype=float),
                delta_b=np.asarray(solved.delta_b, dtype=float), bracket=bracket,
                y0=y0, y1=-t[1], y2=-t[2], monopole=monopole)


def field(m: Mode, mu: np.ndarray, env) -> tuple[np.ndarray, np.ndarray]:
    """$Y(\\mu,\\eta)=-(F+\\Phi_A)$ and $\\partial_\\mu Y$, shape `(mu, eta)`."""
    f, df = dc.field_at_ray_time(m.k, np.atleast_1d(mu), env, m.bracket)
    return -(f + m.phi_a[None, :]), -df


def terms(mu_f, mu_g, cos_beta: float, k_f: float, k_g: float) -> dict:
    r"""The products as `(angular factor, amplitude)` pairs. The amplitudes are functions of $\eta$
    alone; a name with `Y:` multiplies the field $Y^f(\mathbf e)$ at the point, the rest its
    multipoles. $\mu_f=\hat{\mathbf k}_f\cdot\mathbf e$, $\mu_g=\hat{\mathbf k}_g\cdot\mathbf e$, $\cos\beta=\hat{\mathbf k}_f\cdot\hat{\mathbf k}_g$;
    $\mathbf e\cdot\nabla\to ik\mu$ on a plane wave. This one table is what the record integrates and
    what `tests/test_remainder.py` checks against the exact boosted Thomson term."""
    mu_f, mu_g = np.asarray(mu_f), np.asarray(mu_g)
    quad = 0.1 * (mu_f * mu_f - 1.0 / 3.0)
    return {
        "L1": [(-4.0 + 0.0 * mu_g, "Y:W phi_h'")],
        "L2": [(-4j * k_g * mu_g, "Y:W phi_a")],
        "L3": [(-1j * k_f * mu_f + 0.0 * mu_g, "Y:W psi")],
        "T1": [(mu_g, "Y:V v")],
        "T2": [(3.0 * mu_g, "V v y0"), (3.0 * mu_g * quad, "V v y2")],
        "T3": [(-(2.0 / 3.0) * cos_beta + 0.0 * mu_g, "V v y1")],
        "T4": [(-0.5 * (mu_g * mu_f - cos_beta / 3.0), "V v y1")],
        "T5": [(-0.2 * mu_f * (cos_beta - mu_g * mu_f), "V v y2")],
        "T6": [(1.0 + 0.0 * mu_g, "V r y0"), (quad + 0.0 * mu_g, "V r y2"), (-1.0 + 0.0 * mu_g, "Y:V r")],
    }


def amplitudes(f: Mode, g: Mode, env) -> dict:
    """The functions of $\\eta$ `terms` names, for field mode `f` and factor mode `g`."""
    w = np.asarray(env.opacity, dtype=float)
    vis = np.asarray(env.visibility, dtype=float)
    r = g.phi_a + g.delta_b
    return {
        "Y:W phi_h'": w * g.phi_h_prime, "Y:W phi_a": w * g.phi_a,
        "Y:W psi": w * (g.phi_a - g.phi_h), "Y:V v": vis * g.v, "Y:V r": vis * r,
        "V v y0": vis * g.v * f.y0, "V v y1": vis * g.v * f.y1, "V v y2": vis * g.v * f.y2,
        "V r y0": vis * r * f.y0, "V r y2": vis * r * f.y2,
    }


def thomson_vector(e: np.ndarray, v: np.ndarray, y0, y1: np.ndarray, y2: np.ndarray,
                   y: np.ndarray) -> dict:
    """T1--T5 in direction space, $\\kappa'=1$, as P1-T's page writes them: `e` is `(n, 3)`, `v`
    and `y1` vectors, `y2` a symmetric trace-free matrix, `y` the field at each `e`."""
    ve = e @ v
    v_perp = v[None, :] - ve[:, None] * e
    ye = np.einsum("ij,ni,nj->n", y2, e, e)
    return {"T1": ve * y, "T2": 3.0 * ve * (y0 + 0.1 * ye),
            "T3": -(2.0 / 3.0) * (v @ y1) * np.ones_like(ve),
            "T4": -0.5 * (ve * (e @ y1) - (v @ y1) / 3.0),
            "T5": -0.2 * np.einsum("ij,ni,nj->n", y2, e, v_perp)}


def _trapezoid_weights(x: np.ndarray) -> np.ndarray:
    dx = np.diff(x)
    w = np.zeros_like(x)
    w[:-1] += 0.5 * dx
    w[1:] += 0.5 * dx
    return w


def record_pair(index: int) -> dict:
    pair = dc.PAIRS[index]
    env = environment()
    eta = np.asarray(env.eta, dtype=float)
    eta_0 = float(env.background.eta_0)
    chi = eta_0 - eta
    trap = _trapezoid_weights(eta)
    early = (eta < EPOCH_SPLIT * float(env.eta_star)).astype(float)
    epochs = np.stack([early, 1.0 - early])                           # (2, eta)
    n_theta = int((pair.k_t + pair.k_l) * eta_0) + 40
    n_phi = 2 * n_theta
    grid = dc.sky(n_theta, n_phi)
    t_mode, l_mode = mode(pair.k_t, env), mode(pair.k_l, env)
    beta = math.radians(pair.angle_deg)
    cos_beta, sin_beta = math.cos(beta), math.sin(beta)
    y_t, dy_t = field(t_mode, -grid.cos_theta, env)                  # (theta, eta)
    roles = {"1": (t_mode, l_mode), "2": (l_mode, t_mode)}
    names = {o: list(amplitudes(*roles[o], env)) for o in ("1", "2")}
    columns = {o: np.stack([a for a in amplitudes(*roles[o], env).values()]) for o in ("1", "2")}
    psi = {o: np.asarray(env.opacity) * (roles[o][1].phi_a - roles[o][1].phi_h) for o in ("1", "2")}
    sky = {(o, p, e): np.zeros((n_theta, n_phi), complex)
           for o in ("1", "2") for p in PRODUCTS for e in (0, 1)}
    drift = {o: np.zeros((n_theta, n_phi), complex) for o in ("1", "2")}
    conversion = {o: np.zeros((n_theta, n_phi), complex) for o in ("1", "2")}
    y0_t, y0_l = complex(t_mode.y0[-1]), complex(l_mode.y0[-1])
    for i, ct in enumerate(grid.cos_theta):
        st = math.sqrt(max(0.0, 1.0 - ct * ct))
        mu_t = np.full(n_phi, -float(ct))
        mu_l = -(sin_beta * st * np.cos(grid.phi) + cos_beta * float(ct))
        p = np.exp(-1j * np.outer(pair.k_t * mu_t + pair.k_l * mu_l, chi)) * trap[None, :]
        y_l, dy_l = field(l_mode, mu_l, env)                          # (phi, eta)
        fields = {"1": (y_t[i][None, :], dy_t[i][None, :], mu_t, mu_l),
                  "2": (y_l, dy_l, mu_l, mu_t)}
        for o, (y_f, dy_f, mu_f, mu_g) in fields.items():
            f_mode, g_mode = roles[o]
            weighted = columns[o][:, None, :] * epochs[None, :, :]        # (key, epoch, eta)
            flat = weighted.reshape(-1, eta.size).T                       # (eta, key*epoch)
            plain = (p @ flat).reshape(n_phi, len(names[o]), 2)
            with_y = ((p * y_f) @ flat).reshape(n_phi, len(names[o]), 2)
            got = {name: (with_y if name.startswith("Y:") else plain)[:, j, :]
                   for j, name in enumerate(names[o])}
            for product, parts in terms(mu_f, mu_g, cos_beta, f_mode.k, g_mode.k).items():
                for e in (0, 1):
                    sky[(o, product, e)][i] = sum(c * got[name][:, e] for c, name in parts)
            drift[o][i] = 1j * g_mode.k * (cos_beta - mu_f * mu_g) * ((p * dy_f) @ psi[o])
        ya_t, ya_l = complex(y_t[i, -1]) - y0_t, y_l[:, -1] - y0_l
        conversion["1"][i] = -1.5 * ya_l * ya_t - 4.0 * y0_l * ya_t
        conversion["2"][i] = -1.5 * ya_l * ya_t - 4.0 * y0_t * ya_l

    # D49's drift, from Table I's rows on F = -(Y + Phi_A): the first ordering's is this one's
    # negative on the same sky; the second's is D49's swapped pair, a rotation of this sky, so its
    # amplitudes are this one's.
    d49 = {}
    for o, (f_mode, g_mode) in roles.items():
        top = int(f_mode.k * eta_0) + 60
        nodes, weights = np.polynomial.legendre.leggauss(top + 40)
        f_nodes, _ = dc.field_at_ray_time(f_mode.k, nodes, env, f_mode.bracket)
        rows = dc.drift_rows(dc.multipole_amplitudes(f_nodes, nodes, weights, top),
                             -grid.cos_theta)
        d49[o] = dc.second_order_sky(dc.Pair(f_mode.k, g_mode.k, pair.angle_deg), grid, env,
                                     lens=dc.lens_potential(g_mode.k, env), rows=rows)

    ell_max = n_theta - 1

    def amplitude(f):
        return dc.harmonic_amplitude(f, grid, ell_max)

    out = {"k_t": pair.k_t, "k_l": pair.k_l, "angle": pair.angle_deg,
           "monopole_t": t_mode.monopole, "monopole_l": l_mode.monopole,
           "l3_scale": 2.0 / (pair.k_l * (eta_0 - float(env.eta_star)))}
    fields_by = {}
    for o in ("1", "2"):
        fields_by[o] = {pr: sky[(o, pr, 0)] + sky[(o, pr, 1)] for pr in PRODUCTS}
        fields_by[o]["conversion"] = conversion[o]
        fields_by[o]["early"] = sum(sky[(o, pr, 0)] for pr in PRODUCTS)
        fields_by[o]["late"] = sum(sky[(o, pr, 1)] for pr in PRODUCTS)
        fields_by[o]["drift"] = drift[o]
    fields_by["sum"] = {key: fields_by["1"][key] + fields_by["2"][key] for key in fields_by["1"]}
    for o in ORDERINGS:
        f = fields_by[o]
        f["total"] = sum(f[part] for part in PARTS)
        f["rest"] = f["total"] - f["L3"]
        a_d = amplitude(f["drift"])
        big = float(a_d[2:].max())
        ell_top = int(np.max(np.nonzero(a_d > RANGE_FLOOR * big)))
        window = slice(2, ell_top + 1)
        out[f"drift_{o}"] = big
        out[f"ell_top_{o}"] = ell_top
        for key in PARTS + ("total", "rest", "early", "late"):
            out[f"{key}_{o}"] = float(amplitude(f[key])[window].max() / big)
        if o == "1":
            out["drift_check"] = float(amplitude(f["drift"] + d49["1"])[window].max() / big)
        if o == "2":
            out["drift_check_2"] = float(np.max(np.abs(a_d - amplitude(d49["2"]))[window]) / big)
    return out


COLUMNS = (("k_t", "k_l", "angle", "monopole_t", "monopole_l", "l3_scale", "drift_check",
            "drift_check_2")
           + tuple(f"{key}_{o}" for o in ORDERINGS
                   for key in ("drift", "ell_top") + PARTS + ("total", "rest", "early", "late")))


def _cache() -> Path:
    return Path(os.environ.get("D53_CACHE", Path(tempfile.gettempdir()) / "d53-cache"))


def _cached(index: int, stamp: str) -> Path:
    return _cache() / f"pair-{index:02d}-{stamp}.json"


def run_pair(index: int) -> None:
    stamp = _digest(__file__)
    path = _cached(index, stamp)
    if path.exists():
        return
    found = record_pair(index)
    _cache().mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(".partial")
    partial.write_text(json.dumps(found), encoding="utf-8", newline="\n")
    os.replace(partial, path)


def compute() -> list[dict]:
    stamp = _digest(__file__)
    found = []
    for index in range(len(dc.PAIRS)):
        run_pair(index)
        found.append(json.loads(_cached(index, stamp).read_text(encoding="utf-8")))
    return found


def _write_csv(found: list[dict], stamp: str) -> None:
    path = ROOT.joinpath(*CSV_REL)
    with path.open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"# sources: {stamp}\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        for row in found:
            w.writerow([repr(float(row[c])) for c in COLUMNS])


def _from_csv() -> tuple[list[dict], str] | None:
    path = ROOT.joinpath(*CSV_REL)
    here = _digest(__file__)
    stamp = ""
    if path.exists():
        with path.open(encoding="utf-8") as fh:
            stamp = fh.readline().strip().removeprefix("# sources: ")
    if stamp != here:
        print(f"REFUSED: the CSV carries {stamp or 'nothing'} and this tree's sources are "
              f"{here}. --replot draws only numbers this code computed (T-54); run without it.")
        return None
    with path.open(encoding="utf-8") as fh:
        rows = [r for r in csv.reader(fh) if r and not r[0].startswith("#")]
    return [dict(zip(rows[0], map(float, r))) for r in rows[1:]], here


def report(found: list[dict], stamp: str) -> int:
    lines: list[str] = []

    def say(text: str = "") -> None:
        print(text)
        lines.append(text)

    say(__doc__.split("USAGE")[0].rstrip())
    say()
    say(f"sources: {stamp}")
    for o, title in (("sum", "THE REMAINDER: the pair's cross field, both orderings summed"),
                     ("1", "as recorded, ordering 1: L supplies the factor, T the field"),
                     ("2", "as recorded, ordering 2: the roles swapped")):
        say()
        say(f"{title}; each a share of that field's drift")
        say("k_T  k_L  angle " + "".join(f"{p:>8}" for p in PARTS)
            + "    total  less L3   <2eta*   after   leads")
        for r in found:
            lead = max(PARTS, key=lambda p: r[f"{p}_{o}"])
            say(f"{r['k_t']:3.0f} {r['k_l']:4.0f} {r['angle']:5.0f}  "
                + "".join(f"{r[f'{p}_{o}']:8.1e}" for p in PARTS)
                + f"  {r[f'total_{o}']:7.1e}  {r[f'rest_{o}']:7.1e}  {r[f'early_{o}']:7.1e}"
                f"  {r[f'late_{o}']:7.1e}  {lead}")
    say()
    say("P1-T's expected sizes beside the record (estimates, not gated):")
    for r in found:
        say(f"  k_T {r['k_t']:3.0f} k_L {r['k_l']:3.0f} angle {r['angle']:3.0f}: "
            f"L3 {r['L3_1']:.2e} against 2/(k_L chi_*) = {r['l3_scale']:.2e}; "
            f"T1-T6 largest {max(r[f'{p}_1'] for p in PRODUCTS if p.startswith('T')):.1e}; "
            f"conversion {r['conversion_1']:.1e}")
    worst = {o: max(r[f"total_{o}"] for r in found) for o in ORDERINGS}
    say()
    say(f"the remainder, summed: up to {worst['sum']:.2e} of the drift; the time delay up to "
        f"{max(r['L3_sum'] for r in found):.2e}; the rest up to "
        f"{max(r['rest_sum'] for r in found):.2e}, indicative (the caveat above)")
    say("recorded beside it: "
        + ", ".join(f"ordering {o} up to {worst[o]:.2e}" for o in ("1", "2")))
    checks = {
        "the restored monopole meets the solve's delta T, visibility-weighted": all(
            max(r["monopole_t"], r["monopole_l"]) < MONOPOLE_TOLERANCE for r in found),
        "this record's drift is D49's, from Table I's rows, in both orderings": all(
            max(r["drift_check"], r["drift_check_2"]) < DRIFT_TOLERANCE for r in found),
        "every share is finite": all(
            all(math.isfinite(r[c]) for c in COLUMNS) for r in found),
    }
    say(f"recorded: the restored monopole against the solve, worst "
        f"{max(max(r['monopole_t'], r['monopole_l']) for r in found):.1e}; "
        f"the drift against D49's, worst "
        f"{max(max(r['drift_check'], r['drift_check_2']) for r in found):.1e}")
    for name, ok in checks.items():
        say(f"{'PASS' if ok else 'FAIL'}  {name}")
    ROOT.joinpath(*TXT_REL).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return 0 if all(checks.values()) else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pair", type=int, choices=range(len(dc.PAIRS)))
    ap.add_argument("--replot", action="store_true",
                    help="write the report from the stamped CSV alone")
    args = ap.parse_args()
    if args.pair is not None:
        run_pair(args.pair)
        return 0
    if not args.replot:
        _write_csv(compute(), _digest(__file__))
    loaded = _from_csv()
    if loaded is None:
        return 1
    return report(*loaded)


if __name__ == "__main__":
    raise SystemExit(main())
