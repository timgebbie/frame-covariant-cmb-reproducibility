#!/usr/bin/env python3
r"""D61: the temperature spectrum's features, release by release (the TT feature ledger).

What each release's physics does to the features of the unlensed $D_\ell$ on Planck, at Planck's
$(A_s,n_s)$, with LCDM beside it where the release's record has it. The ledger's definitions and
the signs registered for v1.8.0 are P1-T's, fixed on 29 December 2026 before any v1.8.0 record
existed; this instrument computes them. **Recorded, never gated**: a sign that comes out the other
way is a finding about the construction, for adjudication, and the record says so.

Columns:

- **each release** from that tag's own stamped records, read with git: D52's spectra (the unlensed
  $C_\ell$ and the remapping's change) and F11's formation surface (the late share). The tree's
  records join as a column of their own once they differ from the newest tag's;
- **v1.8.0's two recorded steps** on Planck, from D60: the photons alone (v1.7.0's physics, G-38),
  the neutrinos' density as a perfect fluid, then their free streaming;
- **the matched CAMB and CLASS spectra**, a check and never a source: $N_{\rm eff}=0$ beside the
  photons-only columns and $N_{\rm eff}=3.044$ beside v1.8.0's.

**The scales come from the background and the transport, not the curve**: $\ell_A=\pi r_\theta/r_s$
at $\eta_\ast$, $r_s$ from the big bang with $R(\eta)$; $\ell_{\rm eq}=k_{\rm eq}r_\theta$ with
$k_{\rm eq}=a\mathcal H$ at equality; $\ell_D=k_D(\eta_\ast)r_\theta$ with T-21's $k_D$ at the loading
$R(\eta)$ from the big bang (A-5's envelope). Each column's on its own model, by this tree's code;
G-38 ties the photons-only model to v1.7.0's.

**The curve's features are read on every multipole**: the record's samples splined in $D_\ell$ as
the remapping splines them (`interface._every_multipole`), so the lensed spectrum, which the
remapping returns at every multipole, is read on the same grid. Extrema by the shared prominence
rule (`_peak`), each refined by the Lagrange parabola through the three multipoles about it,
which gives its position and its height. The plateau $P$ is the mean of $D_\ell$ over
$2\le\ell\le10$, the tilt $s$ the least-squares slope of $\ln D_\ell$ on $\ln\ell$ over
$2\le\ell\le30$, the phases $\varphi_m=m-\ell_m/\ell_A$ (maxima) and $m+\tfrac12-\ell_{m+1/2}/\ell_A$
(troughs), the heights $H_1=D_{\ell_1}/D_{10}$, $H_2=D_{\ell_2}/D_{\ell_1}$, $H_3=D_{\ell_3}/D_{\ell_2}$,
the amplitude $A_1=D_{\ell_1}$ in $\mu$K$^2$, and the contrasts
$c_m=(D_{\ell_m}-D_{\ell_{m+1/2}})/(D_{\ell_m}+D_{\ell_{m+1/2}})$, unlensed and lensed. The late
share is F11's: the part of today's $C_\ell$ laid down after $\eta-\eta_\ast=0.01(\eta_0-\eta_\ast)$,
in the CDM frame, at $\ell=2$ and at $\ell=10$ (linear between F11's 9 and 12). A feature above
$\ell=1000$ is printed with the note that the damping tail is v1.11.0's.

USAGE
    python scripts/diagnostic_d61_the_tt_features.py            the record (needs git and the tags)
    python scripts/diagnostic_d61_the_tt_features.py --replot   its report, from the record
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _fingerprint import source_fingerprint as _digest  # noqa: E402
from _peak import acoustic_maxima, acoustic_minima  # noqa: E402

from functions.spectra import interface as s24  # noqa: E402
from functions.spectra.acoustic import baryon_photon_ratio, sound_horizon_from_zero  # noqa: E402
from functions.spectra.decoupling import RecombinationHistory, diffusion_scale  # noqa: E402

CSV_REL = ("diagnostics", "d61-the-tt-features.csv")
SPECTRA_REL = ("diagnostics", "d61-the-tt-features-spectra.csv")
TXT_REL = ("diagnostics", "d61-the-tt-features-v1.9.0.txt")

#: The released tags read, oldest first. D52's spectra begin at v1.6.0.
RELEASES = ("v1.6.0", "v1.7.0", "v1.8.0")
#: The background each column is on. Before v1.8.0 Planck carried the photons alone.
PHOTONS_ONLY_BEFORE = "v1.8.0"
D52 = {"PLANCK": "diagnostics/d52-the-lensed-spectrum.csv",
       "LCDM": "diagnostics/d52-the-lensed-spectrum-lcdm.csv"}
F11 = "outputs/f11-formation-surface.csv"
D60 = "diagnostics/d60-the-neutrinos-on-planck.csv"
#: The two recorded steps (D60's settings) and the model each sits on.
STEPS = (("photons", "PLANCK_PHOTONS"), ("fluid", "PLANCK"), ("free", "PLANCK"))
#: The matched comparators: (column, file, model whose release they sit beside).
COMPARATORS = (
    ("CAMB, N_eff = 0", "reference/camb-tt-v1.2.0.csv", "reference/camb-lensing-v1.6.0.csv"),
    ("CLASS, N_eff = 0", "reference/class-tt-v1.2.0.csv", None),
    ("CAMB, N_eff = 3.044", "reference/camb-tt-v1.8.0.csv", "reference/camb-lensing-v1.8.0.csv"),
    ("CLASS, N_eff = 3.044", "reference/class-tt-v1.8.0.csv", None),
)
#: The scripts whose stamps the tree's inputs must carry (T-54: read only what this code made).
STAMPED_BY = {D52["PLANCK"]: "scripts/diagnostic_d52_the_lensed_spectrum.py",
              D52["LCDM"]: "scripts/diagnostic_d52_the_lensed_spectrum.py",
              D60: "scripts/diagnostic_d60_the_neutrinos_on_planck.py",
              F11: "scripts/figure_f10_formation_surface.py"}

T0_MUK = 2.7255e6
#: The remapping's top: the spline reads the samples to here.
TOP = s24.REMAPPING_TOP
#: The recovered range; above it a feature is printed with its note.
RECOVERED = 1000
PLATEAU = (2, 10)
TILT = (2, 30)
#: F10's and F11's epoch for "late": a hundredth of the way from eta_* to eta_0.
LATE_AT = 0.01
LATE_ELLS = (2, 10)
MAXIMA, TROUGHS = (1, 2, 3, 4), (1.5, 2.5, 3.5)

#: P1-T's registered signs (29 December 2026), per comparison of two columns: +1 up, -1 down,
#: 0 unchanged. Where two effects compete no sign was registered, and none is read.
SIGNS = {
    ("step 1, the density", "photons", "fluid"): {
        "ell_eq": -1, "ell_A": +1, "ell_D/ell_A": -1, "H_1": +1},
    ("step 2, the free streaming", "fluid", "free"): {
        "ell_A": 0, "ell_eq": 0, "ell_D": 0, "phi_1": +1, "phi_2": +1, "phi_3": +1,
        "phi_1.5": +1, "phi_2.5": +1, "H_1": -1, "A_1": -1},
    ("v1.8.0 over v1.7.0", "v1.7.0", "v1.8.0"): {
        "ell_eq": -1, "ell_A": +1, "ell_D/ell_A": -1, "phi_1": +1, "phi_2": +1, "phi_3": +1,
        "phi_1.5": +1, "phi_2.5": +1},
}

FEATURES = (
    "ell_A", "ell_eq", "ell_D", "ell_D/ell_A", "P", "s", "late_2", "late_10",
    *[f"ell_{m}" for m in MAXIMA], *[f"ell_{t}" for t in TROUGHS],
    *[f"phi_{m}" for m in MAXIMA], *[f"phi_{t}" for t in TROUGHS],
    "H_1", "H_2", "H_3", "A_1",
    *[f"D_{m}" for m in MAXIMA], *[f"D_{t}" for t in TROUGHS],
    "c_1", "c_2", "c_3", "c_1 lensed", "c_2 lensed", "c_3 lensed",
    "knots", *[f"dell_{m}" for m in MAXIMA], *[f"dell_{t}" for t in TROUGHS],
)
#: Where the knot spacing is read: the acoustic range the extrema sit in.
KNOTS_IN = (40, RECOVERED)


# ---- reading ------------------------------------------------------------------------------

def _git(*args: str) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True,
                          capture_output=True).stdout


def _version(tag: str) -> tuple[int, ...]:
    return tuple(int(x) for x in tag.lstrip("v").split("."))


def _blob(tag: str, path: str) -> str | None:
    """The tag's blob id for `path`, or None where the tag has no such file."""
    try:
        return _git("rev-parse", f"{tag}:{path}").decode().strip()
    except subprocess.CalledProcessError:
        return None


def _tree_text(path: str) -> str:
    """The tree's copy of a record, refused unless this tree's code made it (T-54)."""
    text = (ROOT / path).read_text(encoding="utf-8")
    stamp = text.split("\n", 1)[0].removeprefix("# sources: ").strip()
    want = _digest(ROOT / STAMPED_BY[path])
    if stamp != want:
        raise SystemExit(f"REFUSED: {path} carries {stamp} and its script's sources are {want}: "
                         "regenerate it first (T-54).")
    return text


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _rows(text: str) -> list[list[str]]:
    return [r for r in csv.reader(io.StringIO(text)) if r and not r[0].startswith("#")]


def _d52(text: str) -> dict:
    """Unlensed C_l at the samples, and the remapping's change at every multipole."""
    rows = _rows(text)[1:]
    pick = [(int(float(r[2])), float(r[3])) for r in rows if r[0] == "T" and r[1] == "released"]
    ell, cl = (np.array(v) for v in zip(*pick))
    change = np.zeros(TOP + 1)
    for r in rows:
        if r[0] == "delta" and r[1] == "released":
            change[int(float(r[2]))] = float(r[3])
    return {"ell": ell, "cl": cl, "change": change}


def _d60(text: str) -> dict:
    out: dict = {}
    for setting, ell, cl in _rows(text)[1:]:
        out.setdefault(setting, ([], []))
        out[setting][0].append(int(ell))
        out[setting][1].append(float(cl))
    return {s: {"ell": np.array(e), "cl": np.array(c)} for s, (e, c) in out.items()}


def late_share(text: str) -> dict[int, float]:
    r"""F11's late share in the CDM frame at each of its multipoles: $1-C_\ell(\eta)/C_\ell(\eta_0)$ at
    $\eta-\eta_\ast=0.01(\eta_0-\eta_\ast)$, linear in $\eta$ between F11's slices (F10's `_late_share`)."""
    lines = text.split("\n")
    meta = lines[1].split()
    eta_star, eta_0 = float(meta[2]), float(meta[4])
    acc: dict[int, list[tuple[float, float]]] = {}
    for r in csv.DictReader(io.StringIO("\n".join(lines[2:]))):
        if r["frame"] == "cdm":
            acc.setdefault(int(r["ell"]), []).append((float(r["eta"]), float(r["c_ell"])))
    out = {}
    for ell, pts in acc.items():
        pts.sort()
        eta = np.array([p[0] for p in pts])
        c = np.array([p[1] for p in pts])
        x = (eta - eta_star) / (eta_0 - eta_star)
        out[ell] = 1.0 - float(np.interp(LATE_AT, x, c / c[-1])) if c[-1] > 0 else 0.0
    return out


def _comparator(path: str, column: str) -> np.ndarray:
    """A comparator's C_l in muK^2 at every multipole, index = ell, zero below 2."""
    rows = _rows((ROOT / path).read_text(encoding="utf-8"))
    head = rows[0]
    j = head.index(column)
    out = np.zeros(TOP + 1)
    for r in rows[1:]:
        ell = int(r[0])
        if 2 <= ell <= TOP:
            out[ell] = float(r[j])
    return out


# ---- the features -------------------------------------------------------------------------

def scales(model: str) -> dict[str, float]:
    """ell_A, ell_eq, ell_D from the background and the transport, on `model`."""
    spec = s24.model_spec(model)
    bg = spec.background
    rec = RecombinationHistory.build(bg, omega_b_h2=spec.omega_b_h2, h=float(spec.hubble_h))
    eta_star = float(rec.eta_star)
    r_theta = float(bg.eta_0) - eta_star
    _, accumulated = sound_horizon_from_zero(bg, eta_star, omega_b_h2=spec.omega_b_h2)
    r_s = float(accumulated[-1])
    a_eq = float(bg.omega_r) / float(bg.omega_m)
    k_eq = float(bg.conformal_hubble(a_eq))
    loading = baryon_photon_ratio(np.asarray(bg.a_of_eta(rec.eta)), omega_b_h2=spec.omega_b_h2)
    k_d = diffusion_scale(rec, r_of_eta=loading, f_2=s24.RELEASED.f_2, start="big bang")
    ell_a = math.pi * r_theta / r_s
    ell_d = float(k_d(eta_star)) * r_theta
    return {"ell_A": ell_a, "ell_eq": k_eq * r_theta, "ell_D": ell_d, "ell_D/ell_A": ell_d / ell_a,
            "z_eq": 1.0 / a_eq - 1.0, "eta_star": eta_star, "r_theta": r_theta, "r_s": r_s}


def d_ell(cl_every: np.ndarray) -> np.ndarray:
    """D_l in muK^2 from dimensionless C_l at every multipole."""
    ell = np.arange(cl_every.size, dtype=float)
    return ell * (ell + 1.0) * cl_every / (2.0 * math.pi) * T0_MUK**2


def vertex(ell: np.ndarray, d: np.ndarray, at: float) -> tuple[float, float]:
    r"""The Lagrange parabola through the three multipoles about the sample `at`: its vertex's
    position and height. `_peak.first_acoustic_peak`'s vertex, which returns the position only;
    `tests/test_d61_tt_features.py` holds the two to one answer."""
    i = int(np.nonzero(ell == at)[0][0])
    x0, x1, x2 = ell[i - 1], ell[i], ell[i + 1]
    y0, y1, y2 = d[i - 1], d[i], d[i + 1]
    lag = (x0 - x1) * (x0 - x2) * (x1 - x2)
    a = (x2 * (y1 - y0) + x1 * (y0 - y2) + x0 * (y2 - y1)) / lag
    b = (x2 * x2 * (y0 - y1) + x1 * x1 * (y2 - y0) + x0 * x0 * (y1 - y2)) / lag
    c = y1 - a * x1 * x1 - b * x1
    if a == 0.0:
        return float(x1), float(y1)
    x = -b / (2.0 * a)
    return float(x), float(a * x * x + b * x + c)


def curve_features(d: np.ndarray, lensed: np.ndarray | None, ell_a: float | None,
                   halved: np.ndarray | None = None) -> dict:
    """The curve's features of D_l at every multipole (index = ell), lensed beside it if given."""
    ell = np.arange(2, d.size, dtype=float)
    dd = d[2:]
    out: dict[str, float] = {}
    lo, hi = PLATEAU
    out["P"] = float(np.mean(d[lo:hi + 1]))
    lo, hi = TILT
    tilt_ells = np.arange(lo, hi + 1.0)
    out["s"] = float(np.polyfit(np.log(tilt_ells), np.log(d[lo:hi + 1]), 1)[0])

    def extrema(values):
        found = {}
        for m, at in zip(MAXIMA, acoustic_maxima(ell, values)):
            found[m] = vertex(ell, values, at)
        for t, at in zip(TROUGHS, acoustic_minima(ell, values)):
            found[t] = vertex(ell, values, at)
        return found

    ext = extrema(dd)
    for key, (pos, height) in ext.items():
        out[f"ell_{key}"], out[f"D_{key}"] = pos, height
        if ell_a:
            out[f"phi_{key}"] = key - pos / ell_a
    out["A_1"] = out.get("D_1", math.nan)
    out["H_1"] = out.get("D_1", math.nan) / float(d[10])
    out["H_2"] = out.get("D_2", math.nan) / out.get("D_1", math.nan)
    out["H_3"] = out.get("D_3", math.nan) / out.get("D_2", math.nan)

    def contrasts(found, suffix):
        for m in (1, 2, 3):
            if m in found and m + 0.5 in found:
                top, low = found[m][1], found[m + 0.5][1]
                out[f"c_{m}{suffix}"] = (top - low) / (top + low)

    contrasts(ext, "")
    # Each extremum read again on the spline through every second knot (P1-T, P1T#134): an upper
    # bound on the full sampling's error in its position, the measure `_interpolation_error`
    # takes for C_l.
    if halved is not None:
        again = extrema(halved[2:])
        for key, (pos, _) in ext.items():
            if key in again:
                out[f"dell_{key}"] = abs(again[key][0] - pos)
    if lensed is not None:
        contrasts(extrema(lensed[2:]), " lensed")
    return out


def column(cl_samples: tuple[np.ndarray, np.ndarray], change: np.ndarray | None,
           model: str | None) -> tuple[dict, np.ndarray, np.ndarray | None]:
    """One bundle column: features, and its unlensed and lensed D_l at every multipole."""
    ell, cl = cl_samples
    every = s24._every_multipole(ell, cl, 1, 1, TOP)
    halved = d_ell(s24._every_multipole(ell, cl, 1, 2, TOP))
    d = d_ell(every)
    lensed = d_ell(every + change) if change is not None else None
    sc = scales(model) if model else {}
    feats = curve_features(d, lensed, sc.get("ell_A"), halved)
    inside = ell[(ell >= KNOTS_IN[0]) & (ell <= KNOTS_IN[1])]
    spacing = np.unique(np.diff(inside))
    feats["knots"] = float(spacing[0]) if spacing.size == 1 else math.nan
    feats.update({k: v for k, v in sc.items() if k in FEATURES})
    return feats, d, lensed


def compute() -> tuple[list[list], list[list], dict]:
    """Every column's features, every column's D_l, and the inputs each was read from."""
    features: list[list] = []
    spectra: dict[str, np.ndarray] = {}
    inputs: dict[str, dict] = {}

    def add(name, background, feats):
        for f in FEATURES:
            if f in feats and np.isfinite(feats[f]):
                features.append([name, background, f, feats[f]])

    last_blobs = {}
    for tag in RELEASES:
        photons = _version(tag) < _version(PHOTONS_ONLY_BEFORE)
        model_planck = "PLANCK_PHOTONS" if photons else "PLANCK"
        for bg, path in D52.items():
            blob = _blob(tag, path)
            if blob is None:
                continue
            text = _git("show", f"{tag}:{path}").decode("utf-8")
            rec = _d52(text)
            model = model_planck if bg == "PLANCK" else ("LCDM_PHOTONS" if photons else "LCDM")
            feats, d, lensed = column((rec["ell"], rec["cl"]), rec["change"], model)
            if bg == "PLANCK":
                f11_blob = _blob(tag, F11)
                share = late_share(_git("show", f"{tag}:{F11}").decode("utf-8"))
                feats["late_2"] = share[2]
                feats["late_10"] = float(np.interp(10, sorted(share), [share[k] for k in sorted(share)]))
                inputs[tag] = {path: f"{tag}:{blob}", F11: f"{tag}:{f11_blob}"}
                spectra[f"{tag} unlensed"], spectra[f"{tag} lensed"] = d, lensed
                last_blobs = {path: blob, F11: f11_blob}
            else:
                inputs.setdefault(f"{tag} LCDM", {})[path] = f"{tag}:{blob}"
                last_blobs[path] = blob
            add(tag, "Planck" if bg == "PLANCK" else "LCDM", feats)

    # The tree's records, a column of their own once they are not the newest tag's.
    tree = {p: _tree_text(p) for p in (*D52.values(), F11, D60)}
    moved = [p for p in (*D52.values(), F11)
             if _git("hash-object", p).decode().strip() != last_blobs.get(p)]
    if moved:
        rec = _d52(tree[D52["PLANCK"]])
        feats, d, lensed = column((rec["ell"], rec["cl"]), rec["change"], "PLANCK")
        share = late_share(tree[F11])
        feats["late_2"] = share[2]
        feats["late_10"] = float(np.interp(10, sorted(share), [share[k] for k in sorted(share)]))
        add("this tree", "Planck", feats)
        spectra["this tree unlensed"], spectra["this tree lensed"] = d, lensed
        rec = _d52(tree[D52["LCDM"]])
        add("this tree", "LCDM", column((rec["ell"], rec["cl"]), rec["change"], "LCDM")[0])
        inputs["this tree"] = {p: _sha256(tree[p]) for p in (*D52.values(), F11)}

    steps = _d60(tree[D60])
    for setting, model in STEPS:
        feats, d, _ = column((steps[setting]["ell"], steps[setting]["cl"]), None, model)
        add(f"step: {setting}", "Planck", feats)
        spectra[f"step: {setting}"] = d
    inputs["steps"] = {D60: _sha256(tree[D60])}

    for name, path, lensing in COMPARATORS:
        cl = _comparator(path, "cl_tt_muK2")
        ell = np.arange(cl.size, dtype=float)
        d = ell * (ell + 1.0) * cl / (2.0 * math.pi)
        lensed = None
        if lensing:
            lcl = _comparator(lensing, "cl_tt_lensed_muK2")
            lensed = ell * (ell + 1.0) * lcl / (2.0 * math.pi)
        add(name, "Planck", curve_features(d, lensed, None))
        spectra[name] = d
        inputs[name] = {path: _sha256((ROOT / path).read_text(encoding="utf-8"))}

    ells = np.arange(2, RECOVERED + 1)
    names = list(spectra)
    curve_rows = [[int(l), *[float(spectra[n][l]) for n in names]] for l in ells]
    return features, [["ell", *names], *curve_rows], inputs


# ---- the record ---------------------------------------------------------------------------

def _write(features, curves, inputs, stamp: str) -> None:
    with ROOT.joinpath(*CSV_REL).open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"# sources: {stamp}\n")
        fh.write(f"# inputs: {json.dumps(inputs, sort_keys=True)}\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["column", "background", "feature", "value"])
        for name, bg, feat, value in features:
            w.writerow([name, bg, feat, repr(float(value))])
    with ROOT.joinpath(*SPECTRA_REL).open("w", encoding="utf-8", newline="") as fh:
        fh.write(f"# sources: {stamp}\n")
        fh.write("# D_l in muK^2 at every multipole, unlensed unless named lensed; each column's "
                 "samples splined as the remapping splines them.\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(curves[0])
        for row in curves[1:]:
            w.writerow([row[0], *[f"{v:.10e}" for v in row[1:]]])


def read_record() -> tuple[dict, dict]:
    """The record's features {(column, background): {feature: value}} and its inputs; refused
    where its stamp is not this code's, or where the tree's inputs have moved since (T-54)."""
    path = ROOT.joinpath(*CSV_REL)
    if not path.exists():
        raise SystemExit(f"REFUSED: no {path.name}; run without --replot first.")
    with path.open(encoding="utf-8") as fh:
        stamp = fh.readline().strip().removeprefix("# sources: ")
        inputs = json.loads(fh.readline().removeprefix("# inputs: "))
        rows = list(csv.DictReader(fh))
    if stamp != _digest(__file__):
        raise SystemExit(f"REFUSED: {path.name} carries {stamp}, this code is {_digest(__file__)}; "
                         "--replot draws only numbers this code computed (T-54).")
    for col, files in inputs.items():
        if col in ("this tree", "steps"):
            for rel, sha in files.items():
                if _sha256((ROOT / rel).read_text(encoding="utf-8")) != sha:
                    raise SystemExit(f"REFUSED: {rel} has moved since the ledger read it; "
                                     "rerun D61 without --replot.")
    out: dict = {}
    for r in rows:
        out.setdefault((r["column"], r["background"]), {})[r["feature"]] = float(r["value"])
    return out, inputs


def report(found: dict, inputs: dict) -> list[str]:
    lines = ["D61  the temperature spectrum's features, release by release (the TT feature ledger)",
             "     Planck at Planck's (A_s, n_s), unlensed unless named; recorded, never gated.", ""]
    releases = [t for t in RELEASES if (t, "Planck") in found]
    if ("this tree", "Planck") in found:
        releases.append("this tree")
    else:
        lines.append(f"     This tree's records are {releases[-1]}'s, so it has no column of its own.")
    steps = [f"step: {s}" for s, _ in STEPS]
    comps = [c for c, *_ in COMPARATORS]
    cols = [(c, "Planck") for c in (*releases, *steps, *comps)]

    def fmt(feat, v):
        if v is None or not np.isfinite(v):
            return "—"
        if feat == "knots":
            return f"{v:.0f}"
        if feat.startswith("dell_"):
            return f"{v:.3f}"
        if feat.startswith(("ell_",)) and "/" not in feat:
            return f"{v:.1f}"
        if feat.startswith(("D_", "A_", "P")):
            return f"{v:.1f}"
        return f"{v:.4f}"

    width = 11
    lines.append("     " + "feature".ljust(13) + "".join(c[0].replace("step: ", "")[:width]
                                                       .rjust(width + 1) for c in cols))
    for feat in FEATURES:
        vals = [found.get(c, {}).get(feat) for c in cols]
        if all(v is None for v in vals):
            continue
        note = ""
        if feat.startswith("ell_") and "/" not in feat and feat not in ("ell_A", "ell_eq", "ell_D"):
            if any(v is not None and v > RECOVERED for v in vals):
                note = "  above 1000: the damping tail is v1.11.0's"
        lines.append("     " + feat.ljust(13) + "".join(fmt(feat, v).rjust(width + 1)
                                                        for v in vals) + note)
    if ("v1.7.0", "LCDM") in found:
        lines += ["", "     LCDM, where the release's record has it:"]
        lcols = [c for c in (*RELEASES, "this tree") if (c, "LCDM") in found]
        lines.append("     " + "feature".ljust(13) + "".join(c.rjust(width + 1) for c in lcols))
        for feat in FEATURES:
            vals = [found[(c, "LCDM")].get(feat) for c in lcols]
            if all(v is None for v in vals):
                continue
            lines.append("     " + feat.ljust(13) + "".join(fmt(feat, v).rjust(width + 1)
                                                            for v in vals))
    halved = [found[c].get(f"dell_{m}") for c in cols for m in (1, 2, 3)
              if found.get(c, {}).get(f"dell_{m}") is not None]
    spacing = {found[c].get("knots") for c in cols if found.get(c, {}).get("knots") is not None}
    if halved:
        worst = max(halved)
        lines += ["", f"     The knots: every {', '.join(f'{s:.0f}' for s in sorted(spacing))} "
                  f"in {KNOTS_IN[0]} <= l <= {KNOTS_IN[1]}, the record's samples the spline runs "
                  "through. dell_m is each extremum's position read again with every second knot "
                  "dropped,", f"     an upper bound on the full sampling's error: at the first three "
                  f"maxima at most {worst:.3f}, so a position printed to a tenth "
                  f"{'stands on' if worst / 8.0 < 0.05 else 'is finer than'} it (the error is about "
                  "an eighth of the bound, the vertex reading the spline's derivative, h^3)."]
    lines += ["", "     P1-T's registered signs (29 December 2026), read:"]
    other_way = 0
    for (label, a, b), signs in SIGNS.items():
        fa = found.get((f"step: {a}" if a in dict(STEPS) else a, "Planck"), {})
        fb = found.get((f"step: {b}" if b in dict(STEPS) else b, "Planck"), {})
        for feat, sign in signs.items():
            if feat not in fa or feat not in fb:
                lines.append(f"     —         {label}: {feat} not read in both columns")
                continue
            delta = fb[feat] - fa[feat]
            got = 0 if delta == 0.0 else (1 if delta > 0 else -1)
            word = {1: "up", -1: "down", 0: "unchanged"}
            agree = got == sign
            other_way += not agree
            lines.append(f"     {'AGREES   ' if agree else 'OTHER WAY'} {label}: {feat} "
                         f"{word[sign]} registered, {word[got]} found ({fa[feat]:.6g} -> "
                         f"{fb[feat]:.6g})")
    lines += ["", f"     {other_way} sign(s) the other way" + (
        ": each a finding about the construction, for adjudication before it is a result."
        if other_way else ".")]
    lines += ["", "     Read from: " + "; ".join(
        f"{c}: " + ", ".join(f"{Path(p).name} {s[:19]}" for p, s in v.items())
        for c, v in inputs.items())]
    return lines


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--replot", action="store_true")
    args = ap.parse_args()
    if not args.replot:
        features, curves, inputs = compute()
        _write(features, curves, inputs, _digest(__file__))
    found, inputs = read_record()
    lines = report(found, inputs)
    text = "\n".join(lines) + "\n"
    ROOT.joinpath(*TXT_REL).write_text(text, encoding="utf-8", newline="\n")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
