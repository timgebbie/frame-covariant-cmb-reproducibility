#!/usr/bin/env python3
r"""Generate the stamped CAMB lensing reference F12 draws beside the bundle's own.

    python scripts/make_lensing_reference.py                v1.6.0's set, the photons alone
    python scripts/make_lensing_reference.py --set v1.8.0   v1.8.0's, the neutrinos at N_eff = 3.044

Ring-fenced as `make_reference_spectra.py` is: CAMB is context code, not a dependency;
nothing under `functions/` imports it; this script is the only place it is called, it is not
in `run_all.py`, and it exits cleanly without CAMB. What enters the bundle is data with a
stamp, `reference/camb-lensing-v1.6.0.csv`: the unlensed and the lensed TT and the lensing
potential's $C^{\phi\phi}_L$, for criterion 5b's cosmology (Planck's parameters, the set's
massless neutrinos, $N_{\rm eff}=0$ or 3.044, no reionisation, helium at $Y_{He}=0.245$) with lensing on and linear, as the bundle computes
it: CAMB's all-orders correlation-function method, no nonlinear correction to $C^{\phi\phi}_L$.
At first order the bundle's $\Phi_A-\Phi_H$ is twice CAMB's Weyl potential, so its $\psi$ is
CAMB's $\phi$ (gate (t3)).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from functions.background.flrw import (  # noqa: E402
    N_EFF, PLANCK_A_S, PLANCK_H, PLANCK_N_S, PLANCK_OMEGA_B_H2, PLANCK_OMEGA_C_H2, PLANCK_Y_HE,
)

L_MAX = 2000
#: The matched sets (v1.8.0): the photons alone, and the released route's neutrinos.
SETS = {"v1.6.0": 0.0, "v1.8.0": N_EFF}


def main() -> int:
    ap = argparse.ArgumentParser(description="the comparator's matched lensing reference")
    ap.add_argument("--set", choices=sorted(SETS), default="v1.6.0", dest="version")
    VERSION = ap.parse_args().version
    n_eff = SETS[VERSION]
    try:
        import camb
    except ImportError as exc:
        print(f"CAMB is not installed ({exc}); the stamped reference/camb-lensing-{VERSION}.csv "
              "is what F12 draws without it.  pip install camb")
        return 0
    pars = camb.CAMBparams()
    pars.set_cosmology(H0=100.0 * PLANCK_H, ombh2=PLANCK_OMEGA_B_H2, omch2=PLANCK_OMEGA_C_H2,
                       tau=0.0, mnu=0.0, num_massive_neutrinos=0, nnu=n_eff, YHe=PLANCK_Y_HE)
    pars.InitPower.set_params(As=PLANCK_A_S, ns=PLANCK_N_S)
    pars.set_for_lmax(L_MAX + 500, lens_potential_accuracy=1)
    pars.NonLinear = camb.model.NonLinear_none
    pars.WantTensors = False
    results = camb.get_results(pars)
    unlensed = results.get_unlensed_scalar_cls(lmax=L_MAX, CMB_unit="muK", raw_cl=True)[:, 0]
    lensed = results.get_lensed_scalar_cls(lmax=L_MAX, CMB_unit="muK", raw_cl=True)[:, 0]
    phi = results.get_lens_potential_cls(lmax=L_MAX, raw_cl=True)[:, 0]
    path = ROOT / "reference" / f"camb-lensing-{VERSION}.csv"
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(f"# CAMB {camb.__version__}: TT unlensed and lensed (all orders, correlation "
                 "function), muK^2, raw C_l; C^phiphi raw. Planck's parameters, "
                 f"N_eff={n_eff:g} massless, no "
                 "reionisation, YHe=0.245, linear lensing potential.\n")
        fh.write("ell,cl_tt_unlensed_muK2,cl_tt_lensed_muK2,cl_phiphi\n")
        for l in range(2, L_MAX + 1):
            fh.write(f"{l},{unlensed[l]:.12e},{lensed[l]:.12e},{phi[l]:.12e}\n")
    print(f"wrote {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
