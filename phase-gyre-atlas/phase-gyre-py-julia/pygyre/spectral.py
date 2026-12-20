# pygyre.spectral — spectral grid, FFT backends and shared operators.
#
# Two transform paths:
#   fft="full"  — archived complex FFTN on (3,N,N,N); bit-parity with
#                 dns_solver.js, used by the strict ledger verification.
#   fft="rfft"  — real-to-complex FFTN on (3,N,N,N//2+1): half the transform
#                 work and half the spectral memory. Mathematically identical
#                 for real fields — every operator below (Leray projection,
#                 curl, dealias) has real coefficients and acts componentwise,
#                 so Hermitian symmetry is preserved exactly. On the Nyquist
#                 kz-plane the stored frequency is −N/2 (numpy fftfreq),
#                 which is the Hermitian-preserving choice for i·k operators.
#
# Dealiasing:
#   dealias="cube"   — the archived sharp 2/3 cube |kx|,|ky|,|kz| <= N/3.
#   dealias="hou_li" — the exponential 36th-order Hou–Li filter
#                      σ(k) = exp(−36 (|k|/k_N)^36), k_N = N/2: isotropic
#                      attenuation near the cutoff, no cube-corner anisotropy;
#                      confined inside the archived cube support.
#
# Backends: numpy / scipy.fft (CPU, multi-worker) / cupy (single NVIDIA GPU).
# All pointwise math is written against the `xp` array namespace.

from __future__ import annotations

import math

import numpy as np

try:  # optional GPU namespace
    import cupy as cp
    import cupyx.scipy.fft as cpfft
    _HAS_CUPY = True
except Exception:  # pragma: no cover - cupy is optional
    cp = None
    cpfft = None
    _HAS_CUPY = False

try:  # optional threaded FFT
    import scipy.fft as scfft
    _HAS_SCIPY = True
except Exception:  # pragma: no cover
    scfft = None
    _HAS_SCIPY = False

THETA_B = math.asin(1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0)))
C_BKM = 3.2
TWO_PI = 2.0 * math.pi


def estimate_memory(N: int, dtype=np.float64, fft: str = "full") -> dict:
    """Rough per-run working-set estimate (the stepper holds ~8 spectra)."""
    cd = 16 if np.dtype(dtype) == np.float64 else 8
    rd = 8 if np.dtype(dtype) == np.float64 else 4
    spec = 3 * N * N * (N if fft == "full" else N // 2 + 1) * cd
    phys = 3 * N * N * N * rd
    fields = 8 * spec + 3 * phys
    gib = fields / 2**30
    return {
        "spectral_field_gib": spec / 2**30,
        "physical_field_gib": phys / 2**30,
        "working_set_gib": gib,
        "recommendation": (
            "fits comfortably" if gib < 2 else
            "use --dtype float32" if gib < 4 else
            "float32 + checkpoints, or the GPU backend"
        ),
    }


class GyreGrid:
    """Spectral grid N³ with periodic box [0, 2π)³ and pinned constants."""

    def __init__(self, N: int, dtype=np.float64, backend: str = "auto",
                 fft: str = "full", dealias: str = "cube"):
        if N & (N - 1):
            raise ValueError("N must be a power of two (the archived FFT family)")
        if fft not in ("full", "rfft"):
            raise ValueError("fft must be 'full' or 'rfft'")
        if dealias not in ("cube", "hou_li"):
            raise ValueError("dealias must be 'cube' or 'hou_li'")
        self.N = int(N)
        self.N3 = N * N * N
        self.fft_mode = fft
        self.dealias_mode = dealias
        self.backend = self._pick_backend(backend)
        self.xp = cp if self.backend == "cupy" else np
        self.dtype = self.xp.dtype(dtype)
        self.cdtype = np.complex128 if np.dtype(self.dtype) == np.float64 else np.complex64

        k1 = np.fft.fftfreq(N, d=1.0 / N)  # integers 0..N/2-1, -N/2..-1
        kmax = N / 3.0
        self.kmax = kmax
        kh = N // 2 + 1 if fft == "rfft" else N
        kz_ax = k1[:kh]  # rfft stored frequencies 0..N/2-1, then −N/2 (Hermitian-safe)

        kx = np.broadcast_to(k1[:, None, None], (N, N, kh))
        ky = np.broadcast_to(k1[None, :, None], (N, N, kh))
        kz = np.broadcast_to(kz_ax[None, None, :], (N, N, kh))
        self.kx = self.xp.asarray(kx)
        self.ky = self.xp.asarray(ky)
        self.kz = self.xp.asarray(kz)
        self.k2 = (self.kx**2 + self.ky**2 + self.kz**2).astype(self.dtype)
        self.kmag = self.xp.sqrt(self.k2)
        self.kvec = self.xp.stack([self.kx, self.ky, self.kz])  # preallocated (3,…)

        cube = (
            (self.xp.abs(self.kx) <= kmax)
            & (self.xp.abs(self.ky) <= kmax)
            & (self.xp.abs(self.kz) <= kmax)
        )
        if dealias == "cube":
            mask = cube
        else:
            kn = N / 2.0
            mask = self.xp.where(cube, self.xp.exp(-36.0 * (self.kmag / kn) ** 36), 0.0)
        self.dealias = mask
        self._dealias_f = mask.astype(self.cdtype)

    # ------------------------------------------------------------- backends
    @staticmethod
    def _pick_backend(backend: str) -> str:
        if backend == "cupy":
            if not _HAS_CUPY:
                raise RuntimeError("backend='cupy' requested but cupy is not installed")
            return "cupy"
        return "cpu"

    def _workers(self):
        return -1 if (self.backend == "cpu" and _HAS_SCIPY) else None

    def spectral_shape(self):
        return (3, self.N, self.N) + ((self.N // 2 + 1,) if self.fft_mode == "rfft" else (self.N,))

    def spectral_zeros(self):
        return self.xp.zeros(self.spectral_shape(), dtype=self.cdtype)

    def mk3(self):
        return self.spectral_zeros()

    def copy3(self, f):
        return f.copy()

    # ----------------------------------------------------------------- FFT
    def fftn3(self, f_phys):
        """Real physical -> spectral. Accepts batched (3,·) or single (·)
        fields. In rfft mode a complex container is accepted (its data is
        real by construction) and converted."""
        if self.fft_mode == "rfft" and f_phys.dtype.kind == "c":
            f_phys = f_phys.real
        axes = (1, 2, 3) if f_phys.ndim == 4 else (0, 1, 2)
        if self.backend == "cupy":
            if self.fft_mode == "rfft":
                return cpfft.rfftn(f_phys, axes=axes)
            return cpfft.fftn(f_phys, axes=axes)
        if _HAS_SCIPY:
            if self.fft_mode == "rfft":
                return scfft.rfftn(f_phys, axes=axes, workers=self._workers())
            return scfft.fftn(f_phys, axes=axes, workers=self._workers())
        if self.fft_mode == "rfft":
            return np.fft.rfftn(f_phys, axes=axes)
        return np.fft.fftn(f_phys, axes=axes)

    def ifftn3(self, f_hat):
        """Spectral -> real physical (1/N³ inverse, as archived). Accepts
        batched (3,·) or single (·) fields."""
        axes = (1, 2, 3) if f_hat.ndim == 4 else (0, 1, 2)
        s = (self.N, self.N, self.N)
        if self.backend == "cupy":
            if self.fft_mode == "rfft":
                return cpfft.irfftn(f_hat, s=s, axes=axes)
            return cpfft.ifftn(f_hat, axes=axes).real
        if _HAS_SCIPY:
            if self.fft_mode == "rfft":
                return scfft.irfftn(f_hat, s=s, axes=axes, workers=self._workers())
            return scfft.ifftn(f_hat, axes=axes, workers=self._workers()).real
        if self.fft_mode == "rfft":
            return np.fft.irfftn(f_hat, s=s, axes=axes)
        return np.fft.ifftn(f_hat, axes=axes).real

    # ----------------------------------------------------------- operators
    def dealias_inplace(self, f_hat):
        f_hat *= self._dealias_f
        return f_hat

    def project_solenoidal(self, f_hat):
        """Leray: û ← û − k (k·û)/k²; the k=0 mode is zeroed (as archived)."""
        kdotf = self.kvec[0] * f_hat[0] + self.kvec[1] * f_hat[1] + self.kvec[2] * f_hat[2]
        inv = self.xp.where(self.k2 == 0, 1.0, 1.0 / self.xp.maximum(self.k2, 1e-300))
        f_hat -= self.kvec * (kdotf * inv)[None]
        f_hat[:, 0, 0, 0] = 0
        return f_hat

    def curl_hat(self, u_hat):
        """ω̂ = i k × û  (exact spectral curl, Hermitian-symmetry preserving)."""
        kx, ky, kz = self.kx, self.ky, self.kz
        ux, uy, uz = u_hat[0], u_hat[1], u_hat[2]
        w_hat = self.xp.empty_like(u_hat)
        w_hat[0] = 1j * (ky * uz - kz * uy)
        w_hat[1] = 1j * (kz * ux - kx * uz)
        w_hat[2] = 1j * (kx * uy - ky * ux)
        return w_hat

    def visc_half(self, nu: float, dt: float):
        """Exact integrating factor exp(−ν k² dt) (the archive's viscHalf)."""
        return self.xp.exp(-(nu * self.k2 * dt)).astype(self.cdtype)

    # ------------------------------------------------------- shell spectrum
    def energy_spectrum(self, u_hat):
        """E(k), k = 1..N/2 — archived formula E(k) = (0.5/N⁶) Σ_{round|k̂|=k} |û|².
        rfft-aware: only the kz=0 plane is stored once; every other stored kz
        (interior pairs and the ±Nyquist pair) represents two full-spectrum
        planes (weight 2)."""
        p2 = (self.xp.abs(u_hat[0]) ** 2 + self.xp.abs(u_hat[1]) ** 2
              + self.xp.abs(u_hat[2]) ** 2)
        if self.fft_mode == "rfft":
            p2 = p2 * self.xp.where(self.kz == 0, 1.0, 2.0)
        norm = 0.5 / float(self.N) ** 6
        kmax_half = self.N >> 1
        kbin = self.xp.round(self.kmag).astype(np.int64)
        if self.backend == "cupy":
            p2 = cp.asnumpy(p2)
            kbin = cp.asnumpy(kbin)
        sums = np.bincount(np.asarray(kbin).ravel(), weights=np.asarray(p2).ravel().real)
        ks = list(range(1, kmax_half + 1))
        ek = [float(sums[k]) * norm if k < len(sums) else 0.0 for k in ks]
        return ks, ek
