# pygyre.diagnostics — Q–R invariants, strain alignment, spectra.
#
# Ports of dns_solver.js computeQR / energySpectrum / alignE2, vectorized.
# Note on align_e2: the JS port receives *physical* fields at the call site
# and re-uses the spectral gradient trick of computeQR on them (a porting
# quirk); here the alignment is computed correctly from the *spectral*
# velocity (G_ij = Re(ifft(i k_j û_i)) = ∂u_i/∂x_j), which reproduces the
# archive's alignment statistics (mean |cos(ω̂, e₂)| over |ω| > 0.2·ω_rms).

from __future__ import annotations

import numpy as np


def compute_qr(grid, u_hat):
    """Q = −½ tr(A²), R = −det A with A_ij = ∂u_i/∂x_j (velocity gradient)."""
    xp = grid.xp
    A = xp.empty((3, 3, grid.N, grid.N, grid.N), dtype=grid.dtype)
    kvec = xp.stack([grid.kx, grid.ky, grid.kz])
    for i in range(3):
        for j in range(3):
            g_hat = 1j * kvec[j] * u_hat[i]
            A[i, j] = grid.ifftn3(g_hat[None].astype(grid.cdtype))[0]
    tr_a2 = xp.sum(A * xp.swapaxes(A, 0, 1), axis=(0, 1))
    Q = -0.5 * tr_a2
    det = (
        A[0, 0] * (A[1, 1] * A[2, 2] - A[1, 2] * A[2, 1])
        - A[0, 1] * (A[1, 0] * A[2, 2] - A[1, 2] * A[2, 0])
        + A[0, 2] * (A[1, 0] * A[2, 1] - A[1, 1] * A[2, 0])
    )
    R = -det
    return Q, R


def qr_fractions(Q, R):
    """Archived invariant fractions: Q>0, vortex stretching (Q>0, R<0),
    strain stretching (Q<0, R>0) and the Vieillefosse tail D = 27R²/4+Q³ > 0."""
    xp = grid_xp_of(Q)
    D = 6.75 * R * R + Q**3
    return {
        "frac_Q_pos": float(xp.count_nonzero(Q > 0)) / Q.size,
        "frac_vortex_stretch": float(xp.count_nonzero((Q > 0) & (R < 0))) / Q.size,
        "frac_strain_stretch": float(xp.count_nonzero((Q < 0) & (R > 0))) / Q.size,
        "D_pos_frac": float(xp.count_nonzero(D > 0)) / Q.size,
    }


def grid_xp_of(arr):
    mod = arr.__class__.__module__ or ""
    if "cupy" in mod:
        import cupy

        return cupy.get_array_module(arr)
    return np


def sym_eig3(a00, a01, a02, a11, a12, a22):
    """Closed-form eigenvalues of a symmetric 3×3 (analytic, as the archive)."""
    xp = grid_xp_of(a00)
    p1 = a01 * a01 + a02 * a02 + a12 * a12
    q = (a00 + a11 + a22) / 3.0
    small = p1 == 0
    p2 = (a00 - q) ** 2 + (a11 - q) ** 2 + (a22 - q) ** 2 + 2 * p1
    p = xp.sqrt(p2 / 6.0)
    p_safe = xp.maximum(p, 1e-300)  # degenerate diagonal cells handled by `small` below
    b00 = (a00 - q) / p_safe
    b11 = (a11 - q) / p_safe
    b22 = (a22 - q) / p_safe
    b01 = a01 / p_safe
    b02 = a02 / p_safe
    b12 = a12 / p_safe
    det = (
        b00 * (b11 * b22 - b12 * b12)
        - b01 * (b01 * b22 - b12 * b02)
        + b02 * (b01 * b12 - b11 * b02)
    )
    det_clamped = xp.clip(det / 2.0, -1.0, 1.0)
    phi = xp.arccos(det_clamped) / 3.0
    e1 = q + 2 * p * xp.cos(phi)
    e3 = q + 2 * p * xp.cos(phi + 2.0 * np.pi / 3.0)
    e2 = 3 * q - e1 - e3
    # degenerate diagonal case: sorted diagonal
    stack = xp.stack([a00, a11, a22])
    d_sort = xp.sort(stack, axis=0)
    e1 = xp.where(small, d_sort[2], e1)
    e2 = xp.where(small, d_sort[1], e2)
    e3 = xp.where(small, d_sort[0], e3)
    return e1, e2, e3


def align_e2(grid, u_hat):
    """Mean |cos(ω̂, e₂)| over cells with |ω| > 0.2·ω_rms (strain-sheet alignment).

    The intermediate strain eigenvector e₂ is obtained from the null space of
    (S − λ₂ I) via cross products of rows, matching the archive's eigVec.
    """
    xp = grid.xp
    kvec = xp.stack([grid.kx, grid.ky, grid.kz])
    G = xp.empty((3, 3, grid.N, grid.N, grid.N), dtype=grid.dtype)
    for i in range(3):
        for j in range(3):
            g_hat = 1j * kvec[j] * u_hat[i]
            G[i, j] = grid.ifftn3(g_hat[None].astype(grid.cdtype))[0]

    w_r = grid.ifftn3(grid.curl_hat(u_hat))
    w2 = xp.sum(w_r * w_r, axis=0)
    wrms = xp.sqrt(xp.mean(w2))
    thr = 0.2 * wrms
    mask = xp.sqrt(w2) > thr
    n_sel = int(xp.count_nonzero(mask))
    if n_sel == 0:
        return None

    S00 = G[0, 0]
    S11 = G[1, 1]
    S22 = G[2, 2]
    S01 = 0.5 * (G[0, 1] + G[1, 0])
    S02 = 0.5 * (G[0, 2] + G[2, 0])
    S12 = 0.5 * (G[1, 2] + G[2, 1])

    e1, e2, _ = sym_eig3(S00, S01, S02, S11, S12, S22)

    # eigenvector of the middle eigenvalue: rows of (S − λ₂I)
    r0 = xp.stack([S00 - e2, S01, S02])
    r1 = xp.stack([S01, S11 - e2, S12])
    r2 = xp.stack([S02, S12, S22 - e2])
    cands = xp.stack(
        [
            xp.cross(r0, r1, axis=0),
            xp.cross(r0, r2, axis=0),
            xp.cross(r1, r2, axis=0),
        ]
    )
    norms = xp.sqrt(xp.sum(cands * cands, axis=(1, -3, -2, -1), keepdims=True))
    norms = xp.maximum(norms, 1e-12)
    unit = cands / xp.maximum(norms, 1e-30)
    norm0 = xp.sqrt(xp.sum(unit[0] ** 2, axis=0))
    norm1 = xp.sqrt(xp.sum(unit[1] ** 2, axis=0))
    # unit[2] is the unconditional fallback branch of the where below, so a
    # separate norm2 diagnostic would never be consulted.
    evec = xp.where((norm0 > 1e-12)[None], unit[0], xp.where((norm1 > 1e-12)[None], unit[1], unit[2]))

    wm = xp.sqrt(w2)
    wn = w_r / xp.maximum(wm, 1e-30)[None]
    cos_abs = xp.abs(xp.sum(wn * evec, axis=0))
    total = float(xp.sum(xp.where(mask, cos_abs, 0.0)))
    return total / n_sel
