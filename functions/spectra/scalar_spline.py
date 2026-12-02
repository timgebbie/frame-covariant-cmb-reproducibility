r"""A `CubicSpline` read at one point at a time, at the cost of one bisection.

The transition (`transition`) is integrated one step at a time, and each
right-hand side reads $\kappa'(a)$, its slope and $\eta(a)$ at a single point.
`scipy`'s `CubicSpline.__call__` is built for arrays, and at one point its
overhead was half of a mode's run time. This evaluates the same piecewise
polynomial, with the same coefficients and the same extrapolation from the end
pieces, so the two agree to rounding (`tests/test_transition.py`).
"""

from __future__ import annotations

from bisect import bisect_right

from scipy.interpolate import CubicSpline

__all__ = ["ScalarSpline"]


class ScalarSpline:
    """`spline(x)` and `spline.derivative()(x)` at a float `x`, as floats."""

    def __init__(self, spline: CubicSpline):
        if spline.c.ndim != 2 or spline.c.shape[0] != 4:
            raise ValueError("a scalar cubic spline is expected")
        self._x = [float(v) for v in spline.x]
        self._c = [[float(v) for v in row] for row in spline.c]
        self._last = len(self._x) - 2

    def _piece(self, x: float) -> tuple[int, float]:
        i = min(max(bisect_right(self._x, x) - 1, 0), self._last)
        return i, x - self._x[i]

    def __call__(self, x: float) -> float:
        i, d = self._piece(x)
        c0, c1, c2, c3 = self._c
        return ((c0[i] * d + c1[i]) * d + c2[i]) * d + c3[i]

    def with_slope(self, x: float) -> tuple[float, float]:
        """The value and the first derivative at `x`."""
        i, d = self._piece(x)
        c0, c1, c2, c3 = self._c
        value = ((c0[i] * d + c1[i]) * d + c2[i]) * d + c3[i]
        slope = (3.0 * c0[i] * d + 2.0 * c1[i]) * d + c2[i]
        return value, slope
