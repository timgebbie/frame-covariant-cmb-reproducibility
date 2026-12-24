r"""Where the photons leave the constraints: decided over a period, not at an instant.

After $\eta_*$ the solved potential carries the photons' hierarchy in its
constraints until their term is negligible, and then drops it
(sec:a3-construction). Their share of the momentum constraint is

.. math::

    s(\eta)=\frac{\tfrac43W_\gamma\sqrt{\tau_1^2+3\tau_0^2}/k}
    {|\mathcal H\Phi_A|+|W_cv_c/k|+|W_bv_b/k|+\tfrac43W_\gamma|\tau_1|/k},

and the photons leave once it is below `PHOTON_EXIT_FRACTION`.

**Why a period and not an instant (T-217, sec:release-v151).** $s$ oscillates
at the free-streaming frequency, and its troughs are narrow and deep. Up to
v1.5.0 the photons left at the first instant $s$ crossed the fraction. On the
Planck background at $k=900$ that is a trough at $\eta=0.113$ in which $s$ is
below the fraction for less than 1% of a period, while its mean over the
period is 34 times the fraction. An event is found from the sign of $s-f$ at
the integrator's step ends, so whether a step landed in the trough decided
the exit: at $k=910$ the steps passed over it and the photons left at
$\eta=0.234$, and between $k=899$ and $901$ the exit fell at $0.113$ or near
$0.22$ by the last bit, moving the transfer by $1.2\times10^{-4}$ of its
maximum.

**The criterion.** The photons leave at the first $\eta$ at which the share's
mean over the coming period is below the fraction,

.. math::

    \bar s(\eta)=\frac{k}{2\pi}\int_\eta^{\eta+2\pi/k}s(\eta')\,\mathrm d\eta'<f .

A period's mean does not see the phase at $\eta$. It is the trapezoid rule on
`SAMPLES_PER_PERIOD` samples per period, uniform in $\eta$ from where the exit
opens, read from the integrator's own dense output; between two samples the
crossing is interpolated linearly, so no step of the integrator can move the
exit, and where $\bar s$ crosses the fraction once the exit is continuous in
$k$: from $k=899$ to $901$ it moves smoothly from $0.3764$ to $0.3758$. A
window that would run past the end of the integration is cut there.

**What a period's mean does not remove.** $\bar s$ keeps a slower modulation,
by up to a factor of two over a few periods once $k\Delta\eta$ is far above
the hierarchy's `ell_max`. Where one of its minima touches the fraction the
exit moves to the next crossing: on $860\le k\le920$ at steps of $0.2$ it does
so at three places, by up to $0.050$ in $\eta$ (at $k=880.5$). A longer window,
flat over two periods or tapered over four, moves where this happens and not
whether it does: a stopping rule taken at a threshold has such points wherever
the quantity it reads is not monotonic. They are bounded by what the
criterion states: on either side of each, the transfer is within $1.6\times10^{-5}$
of its maximum of the run that keeps the photons.

**What it states.** Against a run that keeps the photons in the constraints to
$\eta_0$ (`fraction=0`), the transfer moves by less than `EXIT_TOLERANCE` of
the mode's largest transfer (score (ii)). On the solved potential's sample
$k=30$ to $1400$, including $850$ to $920$ and both sides of each move above,
it moves by at most $1.6\times10^{-5}$; up to v1.5.0 it moved by up to
$2.0\times10^{-4}$, at $k=899.5$.

The integration is SciPy's DOP853 stepped as `solve_ivp` steps it, one step
at a time, so that it can stop a period past the exit rather than at
$\eta_0$; the solution it returns reads like `solve_ivp`'s.

**Only a whole period decides (T-222, v1.7.0).** Where the period $2\pi/k$ from
$\eta$ runs past $\eta_0$, the mean over it is not defined: the window would end
in the future. No exit is decided there, and the photons stay in the
constraints to $\eta_0$. That is exact, and it is score (ii)'s own reference.
Until v1.6.0 a window cut short by $\eta_0$ was averaged over what was left of
it; for modes from $k\simeq2$ to 5 that put the exit where a part-period mean
fell below the fraction, and score (ii) failed on two of them.
"""

from __future__ import annotations

import math
from types import SimpleNamespace
from typing import Callable, Sequence

import numpy as np
from scipy.integrate import DOP853, OdeSolution

__all__ = [
    "EXIT_TOLERANCE",
    "PHOTON_EXIT_FRACTION",
    "SAMPLES_PER_PERIOD",
    "integrate_to_exit",
]

#: The supplement's stated fraction (sec:a3-construction): the photons leave the
#: constraints once their share of the momentum constraint, as a mean over one
#: period $2\pi/k$, is below it.
PHOTON_EXIT_FRACTION = 1e-4

#: The tolerance the criterion states (sec:release-v151, score (ii)): against
#: photons kept in the constraints to $\eta_0$, the transfer moves by less than
#: this share of the mode's largest transfer.
EXIT_TOLERANCE = 1e-4

#: Samples of the share per period $2\pi/k$ in the trapezoid rule for its mean.
SAMPLES_PER_PERIOD = 64


class _Run:
    """One segment's steps: the step ends, the states there and the interpolants."""

    def __init__(self, index, x, y):
        self.index = index
        self.ts, self.ys, self.interps = [float(x)], [np.array(y, dtype=float)], []

    def add(self, t, y, interp):
        self.ts.append(float(t))
        self.ys.append(np.array(y, dtype=float))
        self.interps.append(interp)

    def cut(self, x):
        """Keep the run to `x` and nothing after it; False if nothing is left."""
        ts = self.ts
        if x <= ts[0]:
            return False
        m = min(int(np.searchsorted(ts, x, side="left")), len(ts) - 1)
        if x < ts[m] or m == len(ts) - 1:
            y = self.interps[m - 1](x)
            self.ts, self.ys = ts[:m] + [float(x)], self.ys[:m] + [np.asarray(y, dtype=float)]
            self.interps = self.interps[:m]
        else:       # on a step's end
            self.ts, self.ys, self.interps = ts[:m + 1], self.ys[:m + 1], self.interps[:m]
        return True

    def solution(self, status):
        return SimpleNamespace(t=np.array(self.ts), y=np.column_stack(self.ys),
                               sol=OdeSolution(self.ts, self.interps), status=status,
                               success=True)


def integrate_to_exit(
    segments: Sequence[tuple[Callable, float]],
    x0: float,
    y0,
    *,
    share: Callable[[np.ndarray, np.ndarray], np.ndarray],
    eta_of_x: Callable[[float], float],
    x_of_eta: Callable[[np.ndarray], np.ndarray],
    k: float,
    fraction: float,
    rtol: float,
    atol: float,
):
    r"""Integrate $\mathrm dy/\mathrm dx$ through `segments` until the photons leave.

    `segments` is a sequence of `(rhs, x_stop)` integrated in turn from `x0`,
    each from where the last ended; the exit opens at `x0`. `share(x, Y)` is
    the photons' share $s$ at the points `x`, with `Y` the states there as
    columns. `fraction <= 0` keeps the photons to the end: the control.

    Returns `(runs, x_exit)`. `runs` lists `(index, x_start, x_reached,
    solution)` for each segment reached, the last cut at the exit; `x_exit` is
    the exit in $x=\ln a$, or None where the photons stay to the end.
    """
    deciding = fraction > 0.0
    n = SAMPLES_PER_PERIOD
    step = 2.0 * math.pi / float(k) / n
    eta_open = float(eta_of_x(x0))
    eta_last = float(eta_of_x(segments[-1][1]))
    j_last = int(math.floor((eta_last - eta_open) / step))
    shares = np.empty(0)
    tested, prev = 0, None
    runs: list[_Run] = []
    x, y = float(x0), np.asarray(y0, dtype=float)
    eta_exit = None

    def sample(run, upto):
        """The share at the samples not yet read, to index `upto`, from `run`."""
        nonlocal shares
        j = np.arange(shares.size, upto + 1)
        if j.size == 0:
            return
        xs = np.asarray(x_of_eta(eta_open + j * step), dtype=float)
        first = max(0, min(int(np.searchsorted(run.ts, xs[0])) - 1, len(run.interps) - 1))
        sol = OdeSolution(run.ts[first:], run.interps[first:])
        shares = np.concatenate((shares, np.asarray(share(xs, sol(xs)), dtype=float)))

    def window_mean(j):
        w = shares[j:j + n + 1]
        return float((w.sum() - 0.5 * (w[0] + w[-1])) / n)

    for index, (rhs, x_stop) in enumerate(segments):
        if x >= x_stop:
            continue
        solver = DOP853(rhs, x, y, x_stop, rtol=rtol, atol=atol)
        run = _Run(index, x, y)
        runs.append(run)
        while solver.status == "running":
            message = solver.step()
            if solver.status == "failed":
                raise RuntimeError(f"the solve failed at k={k}: {message}")
            run.add(solver.t, solver.y, solver.dense_output())
            if not deciding:
                continue
            done = solver.status == "finished"
            final = done and index == len(segments) - 1
            eta_t = eta_last if final else float(eta_of_x(solver.t))
            have = min(j_last, int(math.floor((eta_t - eta_open) / step)))
            # Read the share a period at a time, and everything at a segment's end.
            if have - shares.size + 1 < n and not done:
                continue
            sample(run, have)
            # Only a whole period is a period's mean (T-222): a window that runs
            # past the end decides nothing, and the photons stay to eta_0.
            while tested + n <= min(j_last, shares.size - 1):
                mean = window_mean(tested)
                if mean < fraction:
                    eta_exit = (eta_open if prev is None else
                                eta_open + step * (tested - 1 + (prev - fraction) / (prev - mean)))
                    break
                prev, tested = mean, tested + 1
            if eta_exit is not None:
                break
        if eta_exit is not None:
            break
        x, y = float(solver.t), np.asarray(solver.y, dtype=float)

    if eta_exit is None:
        return [(r.index, r.ts[0], r.ts[-1], r.solution(0)) for r in runs], None
    x_exit = float(np.asarray(x_of_eta(np.array([eta_exit])), dtype=float)[0])
    x_exit = max(x_exit, float(x0))
    kept = []
    for r in runs:
        if r.ts[0] >= x_exit:
            break
        if r.ts[-1] <= x_exit:
            kept.append((r.index, r.ts[0], r.ts[-1], r.solution(0)))
            continue
        if r.cut(x_exit):
            kept.append((r.index, r.ts[0], r.ts[-1], r.solution(1)))
        break
    return kept, x_exit
