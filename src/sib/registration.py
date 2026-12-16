"""Registration of a TEM series to its stage log.

Convention (verified on dev, amorphous cases, with free phase correlation): with the stage log converted to pixels
p_k = stage_nm[k] * 10 / pixel_A = (x_k, y_k), the frame k shifted by (dy, dx) = (y_k - y_j, x_k - x_j) lines up with
frame j. A shift (dy, dx) applied to an image moves its content by +dy rows and +dx columns.

The stage readout error is ~0.02 nm (README), i.e. 0.75 px for graphene (0.268 A px), 0.22 px for Au/Si/STO and
0.11 px for apoferritin. Anything measured beyond a few sigma of that is drift the log does not show.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.ndimage import gaussian_filter

STAGE_SIGMA_NM = 0.02


def stage_px(stage_nm: np.ndarray, pixel_A: float) -> np.ndarray:
    """(N, 2) array of (dy, dx) in pixels, relative to frame 0."""
    p = np.asarray(stage_nm, float) * 10.0 / pixel_A
    p = p - p[0]
    return p[:, ::-1].copy()


def fshift(a: np.ndarray, dy: float, dx: float) -> np.ndarray:
    """Sub-pixel shift through the Fourier domain (periodic; crop the wrapped border afterwards)."""
    ky = np.fft.fftfreq(a.shape[0])[:, None]
    kx = np.fft.fftfreq(a.shape[1])[None, :]
    return np.fft.ifft2(np.fft.fft2(a) * np.exp(-2j * np.pi * (ky * dy + kx * dx))).real


def _overlap_slices(n: int, d: int):
    """Slices of a (fixed) and b (moving, shifted by integer d) that overlap: a[i] ~ b[i - d]."""
    if d >= 0:
        return slice(d, n), slice(0, n - d)
    return slice(0, n + d), slice(-d, n)


def chi2_int(a: np.ndarray, b: np.ndarray, dy: int, dx: int, margin: int = 1) -> tuple[float, int]:
    """Poisson chi2 per pixel of a vs b moved by integer (dy, dx), with a fitted scale. Returns (chi2/px, npx)."""
    n0, n1 = a.shape
    sa0, sb0 = _overlap_slices(n0, dy)
    sa1, sb1 = _overlap_slices(n1, dx)
    A = a[sa0, sa1]
    B = b[sb0, sb1]
    if A.size < 400:
        return np.inf, 0
    if margin:
        A = A[margin:-margin, margin:-margin]
        B = B[margin:-margin, margin:-margin]
    s = A.mean() / max(B.mean(), 1e-9)
    r = A - s * B
    v = A.mean() + s * s * B.mean()
    return float((r * r).mean() / v), A.size


@dataclass
class PairReg:
    shift: np.ndarray        # (dy, dx) measured: shift b by this to match a
    logged: np.ndarray       # (dy, dx) predicted by the stage log
    chi2_best: float         # chi2/px at the measured shift (sub-pixel, Fourier)
    chi2_logged: float       # chi2/px at the logged shift (sub-pixel, Fourier)
    chi2_int_near: float     # best integer-grid chi2 within the readout tolerance of the log
    chi2_int_far: float      # best integer-grid chi2 anywhere in the search window
    far_shift: np.ndarray    # where the far optimum is

    @property
    def residual(self) -> np.ndarray:
        return self.shift - self.logged


def masked_chi2(a: np.ndarray, b_shifted: np.ndarray, crop: int, trim: float = 0.0, var_sigma: float = 2.0):
    """Per-pixel Poisson chi2 between a and an already shifted b on the central crop, with a fitted scale.

    trim: fraction of the largest z^2 values dropped (robust to isolated defect pixels).
    Returns (chi2/px, z map on the crop)."""
    A = a[crop:-crop, crop:-crop] if crop else a
    B = b_shifted[crop:-crop, crop:-crop] if crop else b_shifted
    s = A.mean() / max(B.mean(), 1e-9)
    var = gaussian_filter(A, var_sigma) + s * s * gaussian_filter(np.clip(B, 0, None), var_sigma)
    z = (A - s * B) / np.sqrt(np.maximum(var, 1.0))
    z2 = (z * z).ravel()
    if trim > 0:
        k = int(len(z2) * (1 - trim))
        z2 = np.partition(z2, k)[:k]
    return float(z2.mean()), z


def register_pair(a: np.ndarray, b: np.ndarray, logged: np.ndarray, pixel_A: float, search_px: int = 12,
                  sub_range: float = 1.0, sub_step: float = 0.1, crop: int | None = None) -> PairReg:
    """Find the shift of b that best matches a, near the stage-log prediction and anywhere within search_px.

    1. Integer grid within +-search_px of round(logged): chi2 with a fitted scale.
    2. The near optimum is the best integer shift within max(1, 3 sigma_stage) px of the log.
    3. Sub-pixel refinement of the near optimum with Fourier shifts on a grid of sub_step.
    """
    logged = np.asarray(logged, float)
    tol = max(1.0, 3 * STAGE_SIGMA_NM * 10 / pixel_A)
    c0 = np.round(logged).astype(int)
    best_near, best_far = (np.inf, c0), (np.inf, c0)
    for dy in range(c0[0] - search_px, c0[0] + search_px + 1):
        for dx in range(c0[1] - search_px, c0[1] + search_px + 1):
            v, _ = chi2_int(a, b, dy, dx)
            if v < best_far[0]:
                best_far = (v, np.array([dy, dx]))
            if np.hypot(dy - logged[0], dx - logged[1]) <= tol + 0.71 and v < best_near[0]:
                best_near = (v, np.array([dy, dx]))
    if crop is None:
        crop = int(np.ceil(np.abs(logged).max())) + search_px // 2 + 3
        crop = min(crop, a.shape[0] // 2 - 10)
    start = best_near[1].astype(float)
    best = (np.inf, start)
    grid = np.arange(-sub_range, sub_range + 1e-9, sub_step * 2.5)
    for ddy in grid:
        for ddx in grid:
            s = start + (ddy, ddx)
            v, _ = masked_chi2(a, fshift(b, *s), crop)
            if v < best[0]:
                best = (v, s)
    start = best[1]
    grid = np.arange(-sub_step * 2, sub_step * 2 + 1e-9, sub_step)
    for ddy in grid:
        for ddx in grid:
            s = start + (ddy, ddx)
            v, _ = masked_chi2(a, fshift(b, *s), crop)
            if v < best[0]:
                best = (v, s)
    chi_log, _ = masked_chi2(a, fshift(b, *logged), crop)
    return PairReg(shift=best[1], logged=logged, chi2_best=best[0], chi2_logged=chi_log,
                   chi2_int_near=best_near[0], chi2_int_far=best_far[0], far_shift=best_far[1])
