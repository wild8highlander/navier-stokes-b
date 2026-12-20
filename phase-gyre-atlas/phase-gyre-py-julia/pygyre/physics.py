# pygyre.physics — realistic-physics extensions shared by the engines:
#
#   * ShellForcing   — white-in-time random forcing confined to an integer
#                      shell band ksq_lo <= k² <= ksq_hi (large-scale stirring,
#                      the standard route to statistically steady turbulence).
#                      Randomness comes from splitmix64 uint64 arithmetic and
#                      unit-modulus normalisation by an IEEE-exact sqrt, so
#                      Python and Julia draw IDENTICAL amplitudes bit-for-bit
#                      (no transcendentals in the draw path).
#   * Ekman drag     — μ(k) = μ0 for |k| <= ke (integer k² compare): a
#                      large-scale absorber standing in for bottom Ekman
#                      pumping; enters the exact integrating factor.
#   * Boussinesq     — buoyancy b: momentum gets + b ẑ, scalar
#                      ∂b/∂t = −u·∇b − N² w + κ∇²b. N² = 0 is the strictly
#                      passive-tracer limit. Total energy
#                      E_tot = E + ⟨b²⟩/(2N²) closes exactly against
#                      viscous + Ekman + scalar dissipation and the forcing
#                      power — the accuracy read-out of the new family.
#
# Integer-exactness rules: the random stream, the mode list, the shell band
# and the Ekman mask use only uint64 +/×/xor/shift, exact float divisions by
# powers of two and correctly-rounded sqrt — bitwise identical in numpy,
# scipy, FFTW and openlibm. Everything downstream (FFT ulps) is then absorbed
# by the archived rounding, exactly like the pinned ledger parity.

from __future__ import annotations

import math

import numpy as np

MASK64 = (1 << 64) - 1
GOLDEN = 0x9E3779B97F4A7C15
MIX1 = 0xBF58476D1CE4E5B9
MIX2 = 0x94D049BB133111EB


def splitmix64_next(state: int):
    """One splitmix64 draw: returns (next_state, z). Pure uint64 arithmetic."""
    state = (state + GOLDEN) & MASK64
    z = state
    z = ((z ^ (z >> 30)) * MIX1) & MASK64
    z = ((z ^ (z >> 27)) * MIX2) & MASK64
    z = z ^ (z >> 31)
    return state, z & MASK64


def unit01(z: int) -> float:
    """Uniform [0,1) from the high 53 bits — an exact division by 2^53."""
    return (z >> 11) * 2.0 ** -53


def k2_of(kx: int, ky: int, kz: int) -> int:
    return kx * kx + ky * ky + kz * kz


class ShellForcing:
    """Deterministic white-in-time shell forcing on stored spectral cells.

    The cell list is canonical (kz ascending, then ky, then kx) and identical
    in both engines; each draw consumes the same splitmix64 stream, so
    forcing_hat(step) matches bit-for-bit across languages.
    """

    def __init__(self, grid, ksq_lo: int = 4, ksq_hi: int = 18,
                 amp: float = 1.0, seed: int = 20260101):
        if not (0 <= ksq_lo <= ksq_hi):
            raise ValueError("need 0 <= ksq_lo <= ksq_hi (integer k² band)")
        self.grid = grid
        self.ksq_lo = int(ksq_lo)
        self.ksq_hi = int(ksq_hi)
        self.amp = float(amp)
        self.seed = int(seed) & MASK64
        self.shape = grid.spectral_shape()  # (3, N, N, kh)
        kh = self.shape[3]
        N = grid.N
        k1 = np.fft.fftfreq(N, d=1.0 / N)
        # stored kz axis: 0..N/2 in rfft layout; 0..N-1 for full (kz kept as
        # fftfreq order, i.e. 0..N/2-1 then negatives — the canonical list
        # only visits kz >= 0 cells and mirrors into the negatives)
        cells = []
        for kzi in range(kh if grid.fft_mode == "rfft" else N // 2 + 1):
            kz = int(k1[kzi])
            for kyj in range(N):
                ky = int(k1[kyj])
                for kxi in range(N):
                    kx = int(k1[kxi])
                    k2 = kx * kx + ky * ky + kz * kz
                    if not (self.ksq_lo <= k2 <= self.ksq_hi and k2 > 0):
                        continue
                    if grid.fft_mode == "rfft" and (kz == 0 or kz == -(N // 2)):
                        # stored kz=0 and kz=Nyquist planes must be
                        # conj-symmetric themselves: keep one canonical
                        # representative per ±(kx,ky) pair
                        if not (kx > 0 or (kx == 0 and ky > 0)):
                            continue
                    cells.append((kxi, kyj, kzi, kx, ky, kz))
        self.cells = cells
        self.nmodes = len(cells)

    # ------------------------------------------------------------------ draw
    def forcing_hat(self, step: int):
        """Divergence-free real forcing at `step`, normalised so that the
        physical rms of the force field equals `amp` (the control knob,
        O(0.1–1) in flow units). Hermitian symmetric; identical numbers in
        Python and Julia up to the ulps of the shared sqrt of a real sum."""
        grid = self.grid
        xp = grid.xp
        state = (self.seed ^ ((int(step) + 1) * GOLDEN)) & MASK64
        f = grid.spectral_zeros()
        for (kxi, kyj, kzi, kx, ky, kz) in self.cells:
            state, z1 = splitmix64_next(state)
            state, z2 = splitmix64_next(state)
            state, z3 = splitmix64_next(state)
            a = 2.0 * unit01(z1) - 1.0
            b = 2.0 * unit01(z2) - 1.0
            c = 2.0 * unit01(z3) - 1.0
            # Leray projection of the real draw (kz component included)
            kdot = kx * a + ky * b + kz * c
            k2 = k2_of(kx, ky, kz)
            inv = 1.0 / k2
            fx = a - kx * kdot * inv
            fy = b - ky * kdot * inv
            fz = c - kz * kdot * inv
            f[0, kxi, kyj, kzi] = complex(fx, 0.0)
            f[1, kxi, kyj, kzi] = complex(fy, 0.0)
            f[2, kxi, kyj, kzi] = complex(fz, 0.0)
            if grid.fft_mode == "rfft" and (kz == 0 or kz == -(grid.N // 2)):
                # complete the self-conjugate plane: write the in-plane mirror
                mx = (-kxi) % grid.N
                my = (-kyj) % grid.N
                f[0, mx, my, kzi] = complex(fx, 0.0)
                f[1, mx, my, kzi] = complex(fy, 0.0)
                f[2, mx, my, kzi] = complex(fz, 0.0)
            if grid.fft_mode == "full":
                # Hermitian mirror cell (−kx,−ky,−kz): conj of a real vector
                # is the same real vector
                mx = (-kxi) % grid.N
                my = (-kyj) % grid.N
                mz = (-kzi) % grid.N
                f[0, mx, my, mz] = complex(fx, 0.0)
                f[1, mx, my, mz] = complex(fy, 0.0)
                f[2, mx, my, mz] = complex(fz, 0.0)
        if grid.fft_mode == "full":
            f[:, 0, 0, 0] = 0
        # rescale: ⟨|f|²⟩ = amp²  (Parseval: rms = √s·scale/N³ → scale = amp·N³/√s)
        s = float(xp.sum(plane_weights(grid) * (xp.abs(f[0]) ** 2
                                                + xp.abs(f[1]) ** 2
                                                + xp.abs(f[2]) ** 2)))
        if s > 0:
            f *= self.amp * grid.N ** 3 / math.sqrt(s)
        return f

    # ------------------------------------------------------- budget helpers
    def ekman_mask(self, mu0: float, ke: int):
        """μ(k) = μ0 for k² <= ke² (integer compare) — the Ekman absorber."""
        grid, xp = self.grid, self.grid.xp
        k2 = grid.k2
        return xp.where(k2 <= float(ke * ke), float(mu0), 0.0)


def ekman_mask(grid, mu0: float, ke: int):
    """Module-level Ekman absorber: μ(k) = μ0 for integer k² <= ke², else 0."""
    return grid.xp.where(grid.k2 <= float(ke * ke), float(mu0), 0.0)


def plane_weights(grid):
    """Weights so that Σ w|û|²/N⁶ = ⟨|u|²⟩ for stored spectra.
    rfft: the full spectrum holds TWO planes for every kz except 0 — the
    interior ±kz pairs and the ±Nyquist pair — so those stored cells count
    twice; only the kz=0 plane is unique (weight 1)."""
    xp = grid.xp
    if grid.fft_mode == "rfft":
        return xp.where(grid.kz == 0, 1.0, 2.0)
    return xp.ones_like(grid.k2)


def spectral_field_norm(grid, f_hat, w=None):
    """⟨|f|²⟩ = Σ w|f̂|²/N⁶ over the stored spectrum."""
    if w is None:
        w = plane_weights(grid)
    s = float(grid.xp.sum(w * (grid.xp.abs(f_hat[0]) ** 2
                                + grid.xp.abs(f_hat[1]) ** 2
                                + grid.xp.abs(f_hat[2]) ** 2)))
    return s / grid.N ** 6


def random_velocity_hat(grid, seed: int, ksq_hi: int = 9, amp: float = 1.0):
    """Deterministic turbulent initial condition: random divergence-free
    velocity on k² <= ksq_hi, unit-normalised to ⟨|u|²⟩ = amp². The draw is
    the same portable splitmix64 stream as ShellForcing, so random ICs are
    identical across engines (no transcendentals)."""
    xp = grid.xp
    N = grid.N
    u = grid.spectral_zeros()
    kh = grid.spectral_shape()[3]
    cells = []
    for kzi in range(kh if grid.fft_mode == "rfft" else N // 2 + 1):
        kz = int(np.fft.fftfreq(N, d=1.0 / N)[kzi])
        k1 = np.fft.fftfreq(N, d=1.0 / N)
        for kyj in range(N):
            ky = int(k1[kyj])
            for kxi in range(N):
                kx = int(k1[kxi])
                if not (0 < kx * kx + ky * ky + kz * kz <= ksq_hi):
                    continue
                if grid.fft_mode == "rfft" and (kz == 0 or kz == -(N // 2)):
                    # one canonical representative per ±(kx,ky) pair on the
                    # stored kz=0 / kz=Nyquist planes (see ShellForcing)
                    if not (kx > 0 or (kx == 0 and ky > 0)):
                        continue
                cells.append((kxi, kyj, kzi, kx, ky, kz))
    state = seed & MASK64
    for (kxi, kyj, kzi, kx, ky, kz) in cells:
        state, z1 = splitmix64_next(state)
        state, z2 = splitmix64_next(state)
        state, z3 = splitmix64_next(state)
        a = 2.0 * unit01(z1) - 1.0
        b = 2.0 * unit01(z2) - 1.0
        c = 2.0 * unit01(z3) - 1.0
        kdot = kx * a + ky * b + kz * c
        inv = 1.0 / (kx * kx + ky * ky + kz * kz)
        u[0, kxi, kyj, kzi] = complex(a - kx * kdot * inv, 0.0)
        u[1, kxi, kyj, kzi] = complex(b - ky * kdot * inv, 0.0)
        u[2, kxi, kyj, kzi] = complex(c - kz * kdot * inv, 0.0)
        if grid.fft_mode == "rfft" and (kz == 0 or kz == -(N // 2)):
            # complete the self-conjugate plane (in-plane mirror)
            mx, my = (-kxi) % N, (-kyj) % N
            u[0, mx, my, kzi] = complex(a - kx * kdot * inv, 0.0)
            u[1, mx, my, kzi] = complex(b - ky * kdot * inv, 0.0)
            u[2, mx, my, kzi] = complex(c - kz * kdot * inv, 0.0)
        if grid.fft_mode == "full":
            mx, my, mz = (-kxi) % N, (-kyj) % N, (-kzi) % N
            u[0, mx, my, mz] = complex(a - kx * kdot * inv, 0.0)
            u[1, mx, my, mz] = complex(b - ky * kdot * inv, 0.0)
            u[2, mx, my, mz] = complex(c - kz * kdot * inv, 0.0)
    if grid.fft_mode == "full":
        u[:, 0, 0, 0] = 0
    nrm = spectral_field_norm(grid, u)
    if nrm > 0:
        u *= amp / math.sqrt(nrm)
    return grid.project_solenoidal(u)


def fit_slope(ks, ek, k_lo: float = 4.0, k_hi: float = 14.0):
    """Least-squares log-log slope −α of E(k) over the band k∈[k_lo,k_hi].
    Returns (alpha, n_points) — the realism read-out (α≈5/3 Kolmogorov)."""
    xs, ys = [], []
    for k, e in zip(ks, ek):
        if k_lo <= k <= k_hi and e > 0:
            xs.append(math.log(k))
            ys.append(math.log(e))
    n = len(xs)
    if n < 4:
        return float("nan"), n
    mx = sum(xs) / n
    my = sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    return -sxy / sxx, n
