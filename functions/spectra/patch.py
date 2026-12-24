r"""A flat patch of sky simulated from the bundle's own spectra, and remapped exactly.

The key figure's panel (d) and v1.7.0's record of the observer's own frame (D54) draw the same
patch: a Gaussian realisation of $C_\ell$ on an $N\times N$ grid of side `side` radians, in the
flat-sky limit, its Fourier amplitudes $\sqrt{C_\ell/\Delta^2}/N$ with $\Delta$ the pixel. A
remapping moves each pixel to where its light came from and interpolates there, cubic and
periodic: the deflection by $\nabla\psi$, or the aberration between two four-velocities at the
receiver (Paper 1 v1.2.5, Sec. VI B), each applied as a map and not expanded in its size.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import map_coordinates


@dataclass(frozen=True)
class Patch:
    """The grid: `n` pixels a side, `side` radians across."""

    n: int
    side: float

    @property
    def pixel(self) -> float:
        return self.side / self.n

    @property
    def wavenumbers(self) -> tuple[np.ndarray, np.ndarray]:
        """$(\\ell_x, \\ell_y)$ on the FFT's grid."""
        kx = np.fft.fftfreq(self.n, d=self.pixel) * 2.0 * math.pi
        return tuple(np.meshgrid(kx, kx, indexing="ij"))

    @property
    def multipole(self) -> np.ndarray:
        lx, ly = self.wavenumbers
        return np.hypot(lx, ly)


def gaussian_field(patch: Patch, cl_of_l: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """A realisation's Fourier amplitudes for $C_\\ell$ given at every integer $\\ell$ from 0 (zero
    above its last)."""
    amp = np.sqrt(np.interp(patch.multipole, np.arange(cl_of_l.size), cl_of_l, right=0.0)
                  / patch.pixel**2 / patch.n**2)
    return amp * np.fft.fft2(rng.standard_normal((patch.n, patch.n)))


def real_map(field_k: np.ndarray) -> np.ndarray:
    return np.real(np.fft.ifft2(field_k))


def deflection(patch: Patch, psi_k: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """$\\nabla\\psi$ in pixels, from $\\psi$'s Fourier amplitudes."""
    lx, ly = patch.wavenumbers
    return (np.real(np.fft.ifft2(1j * lx * psi_k)) / patch.pixel,
            np.real(np.fft.ifft2(1j * ly * psi_k)) / patch.pixel)


def remapped(values: np.ndarray, rows: np.ndarray, columns: np.ndarray) -> np.ndarray:
    """`values` read at the pixel coordinates `(rows, columns)`: cubic, periodic."""
    return map_coordinates(values, [rows, columns], order=3, mode="grid-wrap")


def lensed(values: np.ndarray, patch: Patch, psi_k: np.ndarray) -> np.ndarray:
    """The patch remapped by the deflection $\\nabla\\psi$, to all orders in it."""
    ax, ay = deflection(patch, psi_k)
    ii, jj = np.meshgrid(np.arange(patch.n), np.arange(patch.n), indexing="ij")
    return remapped(values, ii + ax, jj + ay)


def aberration_map(patch: Patch, *, beta: float, angle: float, centred: bool = False
                   ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    r"""Where each observed pixel's light came from, in the threading's pixel coordinates, and the
    Doppler factor there, for an observer moving at `beta` with the patch's centre `angle` radians
    from the motion. The patch lies on the tangent plane at its centre (gnomonic). Each observed
    direction $\mathbf n'$ is carried back to the threading's by the exact aberration,
    $\cos\theta=(\cos\theta'-\beta)/(1-\beta\cos\theta')$ at fixed azimuth about the motion
    (Paper 1 v1.2.5, Sec. VI B), and projected onto the same plane; the Doppler factor is
    $\mathcal D=\gamma(1-v_ae^a)=\gamma(1+\beta\cos\theta)$ for light arriving from $\mathbf n$.
    `centred` points the observed patch at the image of the threading's centre: the aberration's
    bulk shift, $\beta\sin\theta$, is a translation of the whole patch and is left out, so only the
    local remapping, the change of scale and its gradient across the patch, is applied."""
    n, pixel = patch.n, patch.pixel
    gamma = 1.0 / math.sqrt(1.0 - beta * beta)
    centre = np.array([math.sin(angle), 0.0, math.cos(angle)])   # the motion along z
    e1 = np.array([math.cos(angle), 0.0, -math.sin(angle)])
    e2 = np.array([0.0, 1.0, 0.0])
    offsets = (np.arange(n) - 0.5 * (n - 1)) * pixel
    x, y = np.meshgrid(offsets, offsets, indexing="ij")
    seen = centre[:, None, None] + x[None] * e1[:, None, None] + y[None] * e2[:, None, None]
    seen /= np.linalg.norm(seen, axis=0)
    cos_seen = seen[2]
    cos_from = (cos_seen - beta) / (1.0 - beta * cos_seen)
    sin_seen = np.sqrt(np.maximum(0.0, 1.0 - cos_seen**2))
    sin_from = np.sqrt(np.maximum(0.0, 1.0 - cos_from**2))
    scale = np.divide(sin_from, sin_seen, out=np.ones_like(sin_seen), where=sin_seen > 0.0)
    came = np.stack([seen[0] * scale, seen[1] * scale, cos_from])
    toward = np.tensordot(centre, came, axes=1)
    rows = np.tensordot(e1, came, axes=1) / toward / pixel + 0.5 * (n - 1)
    columns = np.tensordot(e2, came, axes=1) / toward / pixel + 0.5 * (n - 1)
    if centred:
        c = n // 2
        rows, columns = rows - (rows[c, c] - c), columns - (columns[c, c] - c)
    return rows, columns, gamma * (1.0 + beta * cos_from)


def aberrated(values: np.ndarray, patch: Patch, *, beta: float, angle: float,
              centred: bool = False) -> tuple[np.ndarray, np.ndarray]:
    r"""The patch as an observer moving at `beta` sees it, its centre `angle` radians from the
    motion: $T_C(\mathbf e_C)=\mathcal D\,T_N(\mathbf e_N)$ (`aberration_map`), applied as a
    remapping and not expanded in $\beta\ell$. `values` is $\delta T/T$ in the threading's frame.
    Returns ($\delta T/T$ observed, $\mathcal D$); the dipole, $\mathcal D-1$, is left in."""
    rows, columns, doppler = aberration_map(patch, beta=beta, angle=angle, centred=centred)
    return doppler * (1.0 + remapped(values, rows, columns)) - 1.0, doppler
