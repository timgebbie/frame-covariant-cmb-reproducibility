"""The three backgrounds, one row of derived scales each. One definition.

`make_model_table.py` renders these rows into the model table and its notes;
D42, D44 and D45 take $r_s$ and $r_\\theta$ from them. The rows live apart from
the renderer so that a change to how the table is *read* --- a note, a
caption, a layout --- does not move the stamps of the diagnostics that only
*use* the scales (**T-216**), while a change here moves all four, as it must
(**T-211**).
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from functions.background.flrw import (  # noqa: E402
    CDM_MODEL,
    LCDM_MODEL,
    PLANCK_H,
    PLANCK_MODEL,
    PLANCK_N_S,
    PLANCK_OMEGA_B_H2,
)
from functions.spectra.acoustic import (  # noqa: E402
    baryon_photon_ratio,
    sound_horizon_from_zero,
)
from functions.spectra.decoupling import RecombinationHistory, diffusion_scale  # noqa: E402

#: `(label, Background, omega_b_h2, h, n_s)`. `h` and `n_s` are the values the
#: *figures* pass, which is the thing that matters for a shape comparison ---
#: `Background` itself carries `h0 = 1` for all three, the bundle working in
#: units of $c/H_0$.
MODELS = [
    ("CDM (Einstein-de Sitter)", CDM_MODEL, 0.0224, 0.5, 1.0),
    ("LCDM", LCDM_MODEL, 0.0224, 0.7, 1.0),
    ("PLANCK", PLANCK_MODEL, PLANCK_OMEGA_B_H2, PLANCK_H, PLANCK_N_S),
]


def row(label, bg, omega_b_h2, hubble_h, n_s):
    rec = RecombinationHistory.build(bg, omega_b_h2=omega_b_h2)
    eta_star = float(rec.eta_star)
    eta_rs, r_s_tab = sound_horizon_from_zero(bg, eta_star, omega_b_h2=omega_b_h2)
    r_s = float(np.interp(eta_star, eta_rs, r_s_tab))
    r_theta = float(bg.eta_0) - eta_star
    a_star = float(bg.a_of_eta(np.array([eta_star]))[0])
    k_d = diffusion_scale(rec, r_of_eta=np.zeros_like(rec.eta))
    return {
        "model": label,
        "Omega_m": bg.omega_m,
        "Omega_L": bg.omega_lambda,
        "Omega_r": bg.omega_r,
        "omega_b h^2": omega_b_h2,
        "h": hubble_h,
        "n_s": n_s,
        "eta_0": float(bg.eta_0),
        "eta_*": eta_star,
        "a_*": a_star,
        "z_*": 1.0 / a_star - 1.0,
        "R(eta_*)": float(baryon_photon_ratio(
            np.array([a_star]), omega_b_h2=omega_b_h2)[0]),
        "r_s": r_s,
        "r_theta": r_theta,
        "l_A": np.pi * r_theta / r_s,
        "k_D": float(k_d(eta_star)),
    }
