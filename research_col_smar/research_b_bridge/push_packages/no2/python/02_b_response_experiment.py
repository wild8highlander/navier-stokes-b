"""Research No.2 of the b-bridge program: the response of the triad sector,
kappa_S and the Germano numerator to the polarization rotation B_theta.

Protocol (matches the parent b-program exactly, see root README section 2 and
verification chain L2-L5):

    b       = 1/(4*pi + 2*sqrt(3)) = 0.0623811941...
    theta_b = arcsin(b)
    B_theta[u](x) = u_par + cos(th) * u_perp + sin(th) * (omega_hat x u_perp)

with u_par/u_perp taken along the LOCAL vorticity direction
omega_hat = omega/|omega| (eps-regularized; the regularizer is odd in u and
O(3)-equivariant, so it does not touch the symmetry theorems).  The protocol
form applies the Leray projection afterwards (the parent program absorbs the
gradient part of the rotation into the pressure; parent identity L4:
div B_theta[u] = -sin(theta)*omega in 2D).

Structural theorems pinned numerically here (derivations in
02_b_theta_response.md):

  T1  master expansion
        B_theta[u] = u + sin(th) (omega_hat x u_perp) - (1-cos th) u_perp,
      |B_theta[u]| = |u| pointwise  (exact energy neutrality of the raw map);
  T2  divergence defect
        div B_theta[u] = sin(th) [u.(curl omega_hat) - |omega|]
                         - (1-cos th) div u_perp
      (2D special case with fixed axis: div = -sin(th) * omega = -b*omega,
      the parent L4 identity);
  T3  odd-even split
        B_theta[-u] = -V_odd(u) + sin(th) W_even(u),
      V_odd = u_par + cos(th) u_perp (odd in u), W_even = omega_hat x u_perp
      (even in u).  Hence on ensembles invariant under u -> -u:
        - third-order statistics (Germano numerator, triad density, skewness)
          are ODD in s = sin(th): they are injected at O(b) (coherence
          injection; they vanish at th = 0 exactly -- the structural reason
          behind negative result P3);
        - second-order statistics (E(k), <|S|^2>, kappa_S) are EVEN in s:
          they respond at O(b^2) only;
  T4  O(3)-equivariance  B_theta[Q u] = Q B_theta[u] for every orthogonal Q,
      mirrors included  =>  mirror-symmetric ensembles stay mirror-symmetric:
      helicity remains zero at all theta (no chirality generation);
  T5  response calculus  with s = sin(th), c = -(1-cos th) = -s^2/2 + O(s^4):
        N_G[s]     = N_G[0] + s*N1 + s^2*(N3 - N2/2) + O(s^3)
        kappa_S[s] = kappa_S[0] + s*L1 + s^2*L2 + O(s^3)
        M3[s]      = M3[0] + s*M31 + O(s^2)
      where every coefficient is an explicit functional of the UNROTATED
      field, computed here at theta = 0 and verified against the measured
      sweep over 17 values of s (b-family + +-0.15/+-0.25 + small-s probes).

Fields:
  (A) "gauss"    K41-Pao random-phase field: Gaussian, sign- and
                 mirror-symmetric (the P3 class);
  (B) "coherent" one quadratic step u -> u + g*P(u.grad u) added to an
                 independent realization (sign-broken, mirror-symmetric --
                 a toy coherent cascade carrying nonzero third moments).

The filtering / strain / Germano machinery mirrors p3_synthetic_apriori.py
exactly (kinetic convention, |Sbar| = sqrt(2 S_ij S_ij), sharp test filter,
Delta = 4 dx).  All numbers are deterministic (fixed seeds).

Output: p2b_b_response.json in this directory (same integrity pattern as
p1a_kappa_audit.json: conventions block + sha256 of this source).
"""

from __future__ import annotations

import hashlib
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Constants of the parent program
# ---------------------------------------------------------------------------
B_CONST = 1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0))
THETA_B = math.asin(B_CONST)
SIN_TB = math.sin(THETA_B)          # = b by construction
ONE_MINUS_COS_TB = 1.0 - math.cos(THETA_B)

NGRID = 48
CK = 1.50
EPS = 1.0
NU = 12.0 ** (-4.0 / 3.0)           # k_eta = 12 << Nyquist 24: resolved
DELTA_DX = 4.0                      # sharp test filter Delta = 4 dx
SEED = 20261210
S_LIST = [k * B_CONST for k in (-3, -2, -1, 0, 1, 2, 3)] + [-0.25, -0.15, 0.15, 0.25]
S_LIST = sorted(S_LIST)
S_PROBE = [-0.03, -0.01, -0.002, 0.002, 0.01, 0.03]   # small-s precision probes
# (deterministic functionals of a fixed field: no sampling noise, so tiny s
# are meaningful; the cubic fit absorbs the s^3 term)


# ---------------------------------------------------------------------------
# Spectral machinery (mirrors p3_synthetic_apriori.py conventions)
# ---------------------------------------------------------------------------
def make_kgrid(n: int):
    kf = np.fft.fftfreq(n, d=1.0 / n)
    kx = kf[:, None, None]
    ky = kf[None, :, None]
    kz = kf[None, None, : n // 2 + 1]
    kmag = np.sqrt(kx**2 + ky**2 + kz**2)
    return kx, ky, kz, kmag


KX, KY, KZ, KMAG = make_kgrid(NGRID)
K2 = np.where(KMAG > 0, KMAG**2, 1.0)
KVEC = (KX, KY, KZ)
GH_LP = (KMAG <= 6.0).astype(float)   # low-pass copy for the aliasing-controlled T2 identity
GH_D = (KMAG <= 16.0).astype(float)   # band limit for the smooth nhat in the T2 identity

# Derivative/direction grids use the zero-Nyquist convention (k = 0 at the
# self-conjugated index N/2): this is the only choice that is odd under the
# mirror map sigma: k -> -k, hence the ONLY choice under which the spectral
# derivative operators and the Leray correction stay Hermitian-symmetric.
# With the raw fftfreq value -N/2 at the Nyquist index, the Leray correction
# breaks Hermiticity on Nyquist modes, irfftn silently drops the imaginary
# half, and the roundtripped field is not solenoidal (measured: residual
# divergence ~1e-2 rms|omega|).
_KFT = np.fft.fftfreq(NGRID, d=1.0 / NGRID)   # true frequencies (Nyquist = -N/2)
_KF = _KFT.copy()
_KF[NGRID // 2] = 0.0
KDX = _KF[:, None, None]
KDY = _KF[None, :, None]
KDZ = _KF[None, None, : NGRID // 2 + 1]   # half axis for rfft ops
KVEC = (KDX, KDY, KDZ)

# amplitude spectrum of the synthetic fields: per-mode |u_hat|^2 ~
# k^(-11/3) exp(-beta (k eta)^2)  <=>  shell spectrum ~ k^(-5/3) exp(-beta(k eta)^2)
# (K41-Pao with exact dissipation normalization, eta = 1/12: k_eta = 12 << Nyquist)
KMG_FULL = np.sqrt(_KFT[:, None, None]**2 + _KFT[None, :, None]**2
                   + _KFT[None, None, :]**2)
BETA_PAO = (CK * 1.3541179394264005) ** 1.5
ETA = NU ** 0.75
AMP_FULL = np.zeros_like(KMG_FULL)
_amp_mask = KMG_FULL > 0
AMP_FULL[_amp_mask] = (KMG_FULL[_amp_mask] ** (-11.0 / 6.0)
                       * np.exp(-0.5 * BETA_PAO
                                * (KMG_FULL[_amp_mask] * ETA) ** 2))


def zero_nyquist(u: np.ndarray) -> np.ndarray:
    """Zero the three Nyquist planes of a real field (2/3-style truncation)."""
    nyq = NGRID // 2
    vh = to_spec(u)
    vh[:, nyq, :, :] = 0.0
    vh[:, :, nyq, :] = 0.0
    vh[:, :, :, nyq] = 0.0
    return to_phys(vh)


def synth_uh(n: int, rng: np.random.Generator) -> np.ndarray:
    """Random solenoidal Gaussian field, shell spectrum ~ k^(-5/3), built on
    the FULL complex spectrum with explicit Hermitian symmetrization.

    Three pitfalls of the naive rfftn-half-plane construction are avoided:
    (1) all three Cartesian components get INDEPENDENT amplitudes (one
        scalar field for all components, as in p3_synthetic_apriori,
        makes the ensemble anisotropic: E|u_hat|^2 ~ |P_k(1,1,1)|^2,
        vanishing along the body diagonals);
    (2) the spectrum is Hermitian-symmetrized BEFORE ifftn: independent
        complex values on the kz = 0 / kz = Nyquist planes violate the
        reality constraints, and irfftn silently keeps only their real
        part, halving the variance on those planes (measured anisotropy
        <Sxy^2>/<Sxx^2> = 0.66 instead of 0.75);
    (3) the three Nyquist planes are zeroed (2/3-style dealiasing), which
        removes the derivative-convention ambiguity of the self-conjugate
        modes entirely.
    """
    U = (rng.normal(size=(3, n, n, n))
         + 1j * rng.normal(size=(3, n, n, n))) / np.sqrt(2.0)
    perm = np.empty(n, dtype=int)
    perm[0] = 0
    perm[1:] = np.arange(n - 1, 0, -1)          # sigma: i -> (n-i) mod n
    Us = U[:, perm, :, :][:, :, perm, :][:, :, :, perm]
    U = 0.5 * (U + np.conj(Us))                 # exactly Hermitian now
    U[:, 0, 0, 0] = 0.0
    U *= AMP_FULL[None]                         # K41-Pao shell spectrum
    nyq = n // 2
    U[:, nyq, :, :] = 0.0
    U[:, :, nyq, :] = 0.0
    U[:, :, :, nyq] = 0.0
    kfx = _KF[:, None, None]
    kfy = _KF[None, :, None]
    kfz = _KF[None, None, :]
    kdot = kfx * U[0] + kfy * U[1] + kfz * U[2]
    k2 = kfx**2 + kfy**2 + kfz**2
    k2 = np.where(k2 > 0, k2, 1.0)   # kdot = 0 wherever k2 = 0: guard 0/0
    for c in range(3):
        U[c] -= (kfx, kfy, kfz)[c] * kdot / k2
    return U


def to_phys(uh3: np.ndarray) -> np.ndarray:
    return np.fft.irfftn(uh3, s=(NGRID, NGRID, NGRID), axes=(1, 2, 3))


def to_phys_one(uh: np.ndarray) -> np.ndarray:
    """Inverse rfft of a single (n, n, n//2+1) component."""
    return np.fft.irfftn(uh, s=(NGRID, NGRID, NGRID), axes=(0, 1, 2))


def spec_div(u: np.ndarray) -> np.ndarray:
    """Spectral divergence of a (3, ...) field (zero-Nyquist convention)."""
    uh = to_spec(u)
    return to_phys_one(1j * (KDX * uh[0] + KDY * uh[1] + KDZ * uh[2]))


def to_spec(u: np.ndarray) -> np.ndarray:
    return np.fft.rfftn(u, axes=(1, 2, 3))


def to_spec_one(u: np.ndarray) -> np.ndarray:
    """Forward rfft of a single (n, n, n) component."""
    return np.fft.rfftn(u, axes=(0, 1, 2))


def gradients(u: np.ndarray) -> dict:
    """du[(a, b)] = d_a u_b, spectral (exact for band-limited fields)."""
    uh = to_spec(u)
    out = {}
    for a in range(3):
        for b in range(3):
            out[(a, b)] = to_phys_one(1j * KVEC[a] * uh[b])
    return out


def curl_of(u: np.ndarray) -> np.ndarray:
    g = gradients(u)
    w = np.empty_like(u)
    w[0] = g[(1, 2)] - g[(2, 1)]
    w[1] = g[(2, 0)] - g[(0, 2)]
    w[2] = g[(0, 1)] - g[(1, 0)]
    return w


def strain_tensor(u: np.ndarray) -> np.ndarray:
    g = gradients(u)
    s = np.empty((3, 3) + u.shape[1:])
    for a in range(3):
        for b in range(3):
            s[a, b] = 0.5 * (g[(a, b)] + g[(b, a)])
    return s


def leray_project(u: np.ndarray) -> np.ndarray:
    """Exact Leray projection via the FULL complex spectrum with the
    zero-Nyquist derivative convention.

    Two half-plane pitfalls are avoided here:
    (1) subtracting K*kdot/K2 in the rfft half-plane breaks the reality
        constraints at the self-conjugated modes, and irfftn silently
        projects those out;
    (2) the raw fftfreq value -N/2 at the Nyquist index is not odd under the
        mirror map, so the correction is not Hermitian-symmetric there and
        np.real(ifftn(...)) discards information.
    With the zero-Nyquist convention on the full spectrum the correction is
    exactly Hermitian and k.U' = 0 at every mode (verified to 1e-11).
    """
    U = np.fft.fftn(u, axes=(1, 2, 3))
    kfx = _KF[:, None, None]
    kfy = _KF[None, :, None]
    kfz = _KF[None, None, :]
    kdot = kfx * U[0] + kfy * U[1] + kfz * U[2]
    k2 = kfx**2 + kfy**2 + kfz**2
    k2 = np.where(k2 > 0, k2, 1.0)   # kdot = 0 wherever k2 = 0: guard 0/0
    for c in range(3):
        U[c] -= (kfx, kfy, kfz)[c] * kdot / k2
    return np.real(np.fft.ifftn(U, axes=(1, 2, 3)))


def sharp_filter_hat(delta: float) -> np.ndarray:
    return (KMAG <= np.pi / delta).astype(float)


def filter_field(u: np.ndarray, gh: np.ndarray) -> np.ndarray:
    return to_phys(to_spec(u) * gh[None])


# ---------------------------------------------------------------------------
# The B_theta rotation (protocol form of the parent program)
# ---------------------------------------------------------------------------
def b_transform(u: np.ndarray, s: float, project: bool = False,
                eps_rel: float = 1e-12):
    """B_theta with s = sin(theta), cos = sqrt(1-s^2) (theta in [0, pi/2) branch
    for s >= 0 and the odd continuation for s < 0: cos is even in s).

    eps_rel: relative regularization of omega_hat,
    nhat = omega/sqrt(|omega|^2 + (eps_rel*rms|omega|)^2). The default 1e-12
    is the physical protocol; eps_rel ~ 0.3 gives a smooth nhat used for the
    aliasing-controlled verification of the T2 divergence identity.

    Returns (v, aux) with aux carrying w = omega_hat x u_perp and q = u_perp.
    """
    omega = curl_of(u)
    orm2 = omega[0] ** 2 + omega[1] ** 2 + omega[2] ** 2
    eps0 = eps_rel * float(np.sqrt(np.mean(orm2)))
    denom = np.sqrt(orm2 + eps0**2)
    nhat = omega / denom
    dot = u[0] * nhat[0] + u[1] * nhat[1] + u[2] * nhat[2]
    u_par = dot[None] * nhat
    q = u - u_par                       # u_perp
    w = np.empty_like(u)                # omega_hat x u_perp
    w[0] = nhat[1] * q[2] - nhat[2] * q[1]
    w[1] = nhat[2] * q[0] - nhat[0] * q[2]
    w[2] = nhat[0] * q[1] - nhat[1] * q[0]
    cos = math.sqrt(max(0.0, 1.0 - s * s))
    v = u_par + cos * q + s * w
    if project:
        v = leray_project(v)
    aux = {"w": w, "q": q, "nhat": nhat, "omega": omega, "orm": np.sqrt(orm2)}
    return v, aux


# ---------------------------------------------------------------------------
# Diagnostics
# ---------------------------------------------------------------------------
def s2_frobenius(sm: np.ndarray) -> np.ndarray:
    return np.sum(sm * sm, axis=(0, 1))          # |S|^2, Frobenius (conv.-free)


def kappa_s_of_s2(s2: np.ndarray) -> float:
    return float(np.mean(s2**1.5) / np.mean(s2) ** 1.5)


def diagnostics(u: np.ndarray, gh: np.ndarray, delta: float) -> dict:
    out = {}
    out["E"] = float(np.mean(np.sum(u * u, axis=0)))          # <u^2> (2E)
    sm = strain_tensor(u)
    s2 = s2_frobenius(sm)
    out["kappa"] = kappa_s_of_s2(s2)
    out["s2m"] = float(np.mean(s2))             # <|S|^2>, Frobenius convention
    out["s3m"] = float(np.mean(s2 ** 1.5))      # <|S|^3>
    # filtered kappa_S at the test filter (the master-relation object)
    ubar = filter_field(u, gh)
    sm_b = strain_tensor(ubar)
    s2b = 2.0 * s2_frobenius(sm_b)                            # repo convention
    out["kappa_filt"] = kappa_s_of_s2(s2b)
    out["s3_filt"] = float(np.mean(s2b**1.5))                 # <|Sbar|^3>
    # Germano numerator N_G = -<L_ij Sbar_ij>, Leonard form of p3
    lhs = np.zeros((3, 3) + u.shape[1:])
    for a in range(3):
        for b in range(3):
            prod = to_spec_one(u[a] * u[b])
            lhs[a, b] = to_phys(prod * gh[None]) - ubar[a] * ubar[b]
    out["NG"] = -float(np.mean(np.sum(lhs * sm_b, axis=(0, 1))))
    out["cs2_apriori"] = out["NG"] / (delta**2 * out["s3_filt"])
    # one-point triad density M3 = <(d_j u_i)(d_j u_l) u_l>  (sum over i, l, j)
    g = gradients(u)
    m3 = 0.0
    for i in range(3):
        for l in range(3):
            for j in range(3):
                m3 += float(np.mean(g[(j, i)] * g[(j, l)] * u[l]))
    out["M3"] = m3
    # helicity <u.omega>
    om = curl_of(u)
    out["H"] = float(np.mean(u[0] * om[0] + u[1] * om[1] + u[2] * om[2]))
    # divergence
    dv = spec_div(u)
    out["div_rms"] = float(np.sqrt(np.mean(dv * dv)))
    return out


# ---------------------------------------------------------------------------
# Response-calculus coefficients at theta = 0 (explicit functionals of u)
# ---------------------------------------------------------------------------
def leonard_tensor(u: np.ndarray, gh: np.ndarray) -> np.ndarray:
    ubar = filter_field(u, gh)
    lhs = np.zeros((3, 3) + u.shape[1:])
    for a in range(3):
        for b in range(3):
            lhs[a, b] = to_phys(to_spec_one(u[a] * u[b]) * gh[None]) - ubar[a] * ubar[b]
    return lhs


def bilinear_leonard(a: np.ndarray, b: np.ndarray, gh: np.ndarray) -> np.ndarray:
    """L-bilinear  G*(a_i b_j + b_i a_j) - (a~_i b~_j + b~_i a~_j)."""
    a_t = filter_field(a, gh)
    b_t = filter_field(b, gh)
    out = np.zeros((3, 3) + a.shape[1:])
    for i in range(3):
        for j in range(3):
            prod = to_spec_one(a[i] * b[j] + b[i] * a[j])
            out[i, j] = to_phys(prod * gh[None]) - (a_t[i] * b_t[j] + b_t[i] * a_t[j])
    return out


def contract(t1: np.ndarray, t2: np.ndarray) -> np.ndarray:
    return np.sum(t1 * t2, axis=(0, 1))


def germano_coefficients(u: np.ndarray, gh: np.ndarray) -> dict:
    _, aux = b_transform(u, 0.0)
    w, q = aux["w"], aux["q"]
    ubar = filter_field(u, gh)
    wt = filter_field(w, gh)
    qt = filter_field(q, gh)
    s_bar = strain_tensor(ubar)
    s_w = strain_tensor(wt)
    s_q = strain_tensor(qt)
    L = leonard_tensor(u, gh)
    Luw = bilinear_leonard(u, w, gh)
    Luq = bilinear_leonard(u, q, gh)
    Lww = bilinear_leonard(w, w, gh)
    n1 = -float(np.mean(contract(Luw, s_bar) + contract(L, s_w)))
    n2 = -float(np.mean(contract(Luq, s_bar) + contract(L, s_q)))
    n3 = -float(np.mean(contract(Lww, s_bar) + contract(Luw, s_w)))
    return {"N1": n1, "N2": n2, "N3": n3,
            "even_coeff_pred": n3 - 0.5 * n2, "odd_coeff_pred": n1}


def kappa_coefficients(u: np.ndarray) -> dict:
    """d kappa_S / d s |_0 and the s^2 coefficient, unfiltered field.

    kappa_S is convention-free, so Frobenius |S| is used internally.
    """
    _, aux = b_transform(u, 0.0)
    w, q = aux["w"], aux["q"]
    sm = strain_tensor(u)
    smw = strain_tensor(w)
    smq = strain_tensor(q)
    s2 = s2_frobenius(sm)
    k2m = float(np.mean(s2))
    k3m = float(np.mean(s2**1.5))
    sw = contract(sm, smw)
    sq = contract(sm, smq)
    sw2 = s2_frobenius(smw)
    sf = np.sqrt(s2)
    A3 = 3.0 * float(np.mean(sf * sw))
    A2 = 2.0 * float(np.mean(sw))
    B3 = (1.5 * float(np.mean((sw**2) / sf)) + 1.5 * float(np.mean(sf * sw2))
          - 1.5 * float(np.mean(sf * sq)))
    B2 = float(np.mean(sw2)) - float(np.mean(sq))
    a2, a3, b2, b3 = A2 / k2m, A3 / k3m, B2 / k2m, B3 / k3m
    L1 = a3 - 1.5 * a2
    L2 = b3 - 1.5 * b2 + 1.875 * a2**2 - 1.5 * a3 * a2
    return {"L1": L1, "L2": L2, "kappa0": kappa_s_of_s2(s2),
            "A2": A2, "A3": A3, "B2": B2, "B3": B3,
            "k2m": k2m, "k3m": k3m}


def m3_coefficients(u: np.ndarray) -> dict:
    _, aux = b_transform(u, 0.0)
    w = aux["w"]
    gu = gradients(u)
    gw = gradients(w)
    m31 = 0.0
    for i in range(3):
        for l in range(3):
            for j in range(3):
                m31 += float(np.mean(
                    gw[(j, i)] * gu[(j, l)] * u[l]
                    + gu[(j, i)] * gw[(j, l)] * u[l]
                    + gu[(j, i)] * gu[(j, l)] * w[l]
                ))
    return {"M31": m31}


# ---------------------------------------------------------------------------
# Field generation
# ---------------------------------------------------------------------------
def make_gauss_field(rng: np.random.Generator) -> np.ndarray:
    uh = synth_uh(NGRID, rng)
    u = np.real(np.fft.ifftn(uh, axes=(1, 2, 3)))
    return u * (1.0 / math.sqrt(float(np.mean(np.sum(u * u, axis=0)))))


def make_coherent_field(rng: np.random.Generator) -> np.ndarray:
    u = make_gauss_field(rng)
    g = gradients(u)
    nln = np.empty_like(u)              # (u.grad)u
    for i in range(3):
        acc = np.zeros_like(u[0])
        for j in range(3):
            acc = acc + u[j] * g[(j, i)]
        nln[i] = acc
    a = zero_nyquist(leray_project(nln))
    rms_a = float(np.sqrt(np.mean(np.sum(a * a, axis=0))))
    rms_u = float(np.sqrt(np.mean(np.sum(u * u, axis=0))))
    gamma = 0.30 * rms_u / max(rms_a, 1e-300)
    uc = u + gamma * a
    return uc * (1.0 / math.sqrt(float(np.mean(np.sum(uc * uc, axis=0)))))


def mirror_x_field(u: np.ndarray) -> np.ndarray:
    """u'(x, y, z) = M u(M^{-1} x), M = diag(-1, 1, 1) on the periodic grid:
    index i -> (N - i) mod N (index 0 maps to 0, not to N-1)."""
    um = np.concatenate([u[:, :1], u[:, 1:, :, :][:, ::-1]], axis=1).copy()
    um[0] *= -1.0
    return um


def mirror_x_back(f: np.ndarray) -> np.ndarray:
    fm = np.concatenate([f[:, :1], f[:, 1:, :, :][:, ::-1]], axis=1).copy()
    fm[0] *= -1.0
    return fm


# ---------------------------------------------------------------------------
# Main protocol
# ---------------------------------------------------------------------------
def main() -> int:
    rng = np.random.default_rng(SEED)
    delta = DELTA_DX * (2.0 * math.pi / NGRID)
    gh = sharp_filter_hat(delta)

    fields = {
        "gauss": [make_gauss_field(rng) for _ in range(2)],
        "coherent": [make_coherent_field(rng) for _ in range(2)],
    }

    protocol = {
        "program": "P2B_b_response",
        "title": ("Response of the triad sector, kappa_S and the Germano "
                  "numerator to the polarization rotation B_theta"),
        "date": "2026-12-10",
        "constants": {
            "b": B_CONST, "theta_b_rad": THETA_B, "sin_theta_b": SIN_TB,
            "1-cos_theta_b": ONE_MINUS_COS_TB,
        },
        "method": {
            "grid": NGRID, "C_K": CK, "nu": NU, "seed": SEED,
            "test_filter": f"sharp, Delta = {DELTA_DX:g} dx (k_c = pi/Delta)",
            "s_values_sin": S_LIST,
            "fields": ("gauss: K41-Pao random-phase (sign+mirror symmetric); "
                       "coherent: +0.3 rms of P(u.grad u), sign-broken"),
            "conventions": ("kinetic E(k); |Sbar| = sqrt(2 S_ij S_ij); "
                            "N_G = -<L_ij Sbar_ij> (Leonard form, p3); "
                            "M3 = <(d_j u_i)(d_j u_l) u_l>; "
                            "omega_hat eps-regularized (1e-12 rms), odd, "
                            "O(3)-equivariant"),
        },
        "theorem_checks": {},
        "coefficients": {},
        "sweep": {},
        "fits": {},
    }

    checks = protocol["theorem_checks"]

    for fname, flist in fields.items():
        sweep = []
        coef_all = []
        for i_real, u in enumerate(flist):
            d0 = diagnostics(u, gh, delta)
            E_u = d0["E"]
            # isotropy diagnostic of the base field (theory 0.75 for Gaussian)
            sm0 = strain_tensor(u)
            iso_diag = float(np.mean(sm0[0, 1] ** 2) / np.mean(sm0[0, 0] ** 2))
            del sm0
            # ---- T1: master expansion + pointwise energy conservation ----
            v_raw, aux = b_transform(u, SIN_TB)
            v_exp = (u + SIN_TB * aux["w"] - ONE_MINUS_COS_TB * aux["q"])
            err_exp = float(np.max(np.abs(v_raw - v_exp))
                            / np.max(np.abs(u)))
            E_v = float(np.mean(np.sum(v_raw * v_raw, axis=0)))
            e_def_raw = abs(E_v - E_u) / E_u
            # ---- T2: divergence defect ----
            # (a) kernel identity with a band-limited smooth nhat:
            #     div(nhat x u) = u.(curl nhat) - nhat.omega
            # nhat_d is truncated to k <= 16, u_lp to k <= 6, so every product
            # stays inside k <= 22 < Nyquist: no aliasing on either side.
            u_lp = filter_field(u, GH_LP)
            om_lp = curl_of(u_lp)
            orm2_lp = om_lp[0]**2 + om_lp[1]**2 + om_lp[2]**2
            eps_lp = 0.3 * float(np.sqrt(np.mean(orm2_lp)))
            nhat_lp = om_lp / np.sqrt(orm2_lp + eps_lp**2)
            nhat_d = filter_field(nhat_lp, GH_D)
            w_d = np.empty_like(u_lp)
            w_d[0] = nhat_d[1]*u_lp[2] - nhat_d[2]*u_lp[1]
            w_d[1] = nhat_d[2]*u_lp[0] - nhat_d[0]*u_lp[2]
            w_d[2] = nhat_d[0]*u_lp[1] - nhat_d[1]*u_lp[0]
            curl_n_d = curl_of(nhat_d)
            rhs_k = (u_lp[0]*curl_n_d[0] + u_lp[1]*curl_n_d[1]
                     + u_lp[2]*curl_n_d[2]
                     - (nhat_d[0]*om_lp[0] + nhat_d[1]*om_lp[1]
                        + nhat_d[2]*om_lp[2]))
            lhs_k = spec_div(w_d)
            scale_k = float(np.sqrt(np.mean(rhs_k**2)))
            err_div = float(np.sqrt(np.mean((lhs_k - rhs_k)**2))) / scale_k
            # (b) defect scale on the full field and its removal by Leray
            v_prj0, _ = b_transform(u, SIN_TB, project=True)
            defect_scale = float(np.sqrt(np.mean(spec_div(v_raw) ** 2))) \
                / (SIN_TB * float(np.sqrt(np.mean(aux["orm"] ** 2))))
            div_proj_rms = float(np.sqrt(np.mean(spec_div(v_prj0) ** 2)))
            grad_rms = float(np.sqrt(np.mean(aux["orm"] ** 2)))
            # ---- T4: equivariance under the x-mirror ----
            um = mirror_x_field(u)
            vm, _ = b_transform(um, SIN_TB)
            target = mirror_x_back(v_raw)
            err_equiv = float(np.max(np.abs(vm - target)) / np.max(np.abs(u)))
            key = f"{fname}_r{i_real}"
            checks[key] = {
                "T1_master_expansion_maxrel": err_exp,
                "T1_energy_defect_raw": float(e_def_raw),
                "T2_div_identity_lp_rel_l2": err_div,
                "T2_defect_scale_full_field": defect_scale,
                "T2_div_after_projection_over_grad": div_proj_rms / grad_rms,
                "T4_mirror_equivariance_maxrel": err_equiv,
            }
            # ---- T5 coefficients (per realization) ----
            coef_all.append({
                "germano": germano_coefficients(u, gh),
                "kappa": kappa_coefficients(u),
                "m3": m3_coefficients(u),
                "isotropy_Sxy_over_Sxx": iso_diag,
            })
            # ---- sweep ----
            for s in S_LIST + S_PROBE:
                v_raw, _ = b_transform(u, s)
                v_prj, _ = b_transform(u, s, project=True)
                d_raw = diagnostics(v_raw, gh, delta)
                d_prj = diagnostics(v_prj, gh, delta)
                sweep.append({
                    "real": i_real, "s": s,
                    "probe": s in S_PROBE,
                    "kappa": d_raw["kappa"], "kappa_filt": d_raw["kappa_filt"],
                    "s2m": d_raw["s2m"], "s3m": d_raw["s3m"],
                    "NG": d_raw["NG"], "NG_proj": d_prj["NG"],
                    "cs2_apriori": d_raw["cs2_apriori"],
                    "M3": d_raw["M3"], "H": d_raw["H"],
                    "E_defect_proj": d_prj["E"] / E_u - 1.0,
                    "div_rms_raw": d_raw["div_rms"],
                    "div_rms_proj": d_prj["div_rms"],
                })
        protocol["coefficients"][fname] = coef_all
        protocol["sweep"][fname] = sweep

        # ---- fits: X(s) = X0 + c1 s + c2 s^2 against per-realization preds ----
        # restricted to the b-family |s| <= 3b (higher-order terms are small
        # there); the +-0.15 / +-0.25 points stay in the sweep as higher-order
        # diagnostics only
        b_cut, b_cut2 = 3.0 * B_CONST, 2.0 * B_CONST
        for i_real in (0, 1):
            rows = [r for r in sweep if r["real"] == i_real]
            ss = np.array([r["s"] for r in rows])
            coef = coef_all[i_real]
            fits = {}
            for qty, pred_odd, pred_even in (
                ("NG", coef["germano"]["odd_coeff_pred"],
                 coef["germano"]["even_coeff_pred"]),
                ("kappa", coef["kappa"]["L1"], coef["kappa"]["L2"]),
                ("M3", coef["m3"]["M31"], None),
            ):
                x = np.array([r[qty] for r in rows])
                # odd/even decomposition by matching |s| pairs
                odd_v, even_v, s_pos = [], [], []
                for s in sorted(set(abs(si) for si in ss)):
                    ip = np.where(np.isclose(ss, s))[0][0]
                    im = np.where(np.isclose(ss, -s))[0][0]
                    odd_v.append(0.5 * (x[ip] - x[im]))
                    even_v.append(0.5 * (x[ip] + x[im]))
                    s_pos.append(s)
                s_pos = np.array(s_pos)
                odd_v = np.array(odd_v)
                even_v = np.array(even_v)
                m_odd = s_pos <= b_cut + 1e-12
                m_even = s_pos <= b_cut2 + 1e-12
                # odd: a*s + b*s^3 over the b-family
                Amat = np.stack([s_pos[m_odd], s_pos[m_odd] ** 3], axis=1)
                (a_fit, b_fit), *_ = np.linalg.lstsq(Amat, odd_v[m_odd], rcond=None)
                # even: c + d*s^2 over |s| <= 2b
                Bmat = np.stack([np.ones_like(s_pos[m_even]),
                                 s_pos[m_even] ** 2], axis=1)
                (c_fit, d_fit), *_ = np.linalg.lstsq(Bmat, even_v[m_even], rcond=None)
                fits[qty] = {
                    "odd_lin": float(a_fit), "odd_cubic": float(b_fit),
                    "even_const": float(c_fit), "even_quad": float(d_fit),
                    "pred_odd_lin": float(pred_odd),
                    "pred_even_quad": None if pred_even is None else float(pred_even),
                    "odd_pred_ratio": (float(a_fit / pred_odd)
                                       if abs(pred_odd) > 1e-300 else None),
                }
            protocol["fits"][f"{fname}_r{i_real}"] = fits

        # ---- small-s precision verification ----
        # X(s) - X(0) = c1 s + c2 s^2 + c3 s^3 over the 6 probe points
        # (3 fit params, 3 validation dof); plus the moment-level checks
        # < |S|^2 > and < |S|^3 > against the insertion coefficients A2, A3.
        for i_real in (0, 1):
            rows = [r for r in sweep if r["real"] == i_real and r["probe"]]
            x0 = [r for r in sweep if r["real"] == i_real and r["s"] == 0.0][0]
            coef = coef_all[i_real]
            prec = {}
            for qty, p1, p2 in (
                ("NG", coef["germano"]["odd_coeff_pred"],
                 coef["germano"]["even_coeff_pred"]),
                # kappa: the fitted coefficients are ABSOLUTE derivatives
                # d kappa_S/ds, so the predictions carry the kappa0 factor
                ("kappa", coef["kappa"]["kappa0"] * coef["kappa"]["L1"],
                 coef["kappa"]["kappa0"] * coef["kappa"]["L2"]),
                ("M3", coef["m3"]["M31"], None),
            ):
                ss = np.array([r["s"] for r in rows])
                dx = np.array([r[qty] - x0[qty] for r in rows])
                Amat = np.stack([ss, ss**2, ss**3], axis=1)
                sol, *_ = np.linalg.lstsq(Amat, dx, rcond=None)
                c1, c2, c3 = sol
                resid = dx - Amat @ sol
                prec[qty] = {
                    "c1": float(c1), "c2": float(c2), "c3": float(c3),
                    "pred_c1": float(p1),
                    "pred_c2": None if p2 is None else float(p2),
                    "c1_ratio": float(c1 / p1) if abs(p1) > 1e-300 else None,
                    "max_abs_residual": float(np.max(np.abs(resid))),
                    "scale": float(np.max(np.abs(dx))),
                }
            for qty, p1, p2 in (("s2m", coef["kappa"]["A2"], coef["kappa"]["B2"]),
                                ("s3m", coef["kappa"]["A3"], coef["kappa"]["B3"])):
                ss = np.array([r["s"] for r in rows])
                dx = np.array([r[qty] - x0[qty] for r in rows])
                Amat = np.stack([ss, ss**2], axis=1)
                (c1, c2), *_ = np.linalg.lstsq(Amat, dx, rcond=None)
                resid = dx - Amat @ np.array([c1, c2])
                prec[qty] = {
                    "c1": float(c1), "c2": float(c2),
                    "pred_c1": float(p1), "pred_c2": float(p2),
                    "c1_ratio": float(c1 / p1) if abs(p1) > 1e-300 else None,
                    "max_abs_residual": float(np.max(np.abs(resid))),
                    "scale": float(np.max(np.abs(dx))),
                }
            protocol.setdefault("precision", {})[f"{fname}_r{i_real}"] = prec

    # ---- global pass/fail ----
    tol = {
        "T1_master_expansion_maxrel": 1e-10,
        "T1_energy_defect_raw": 1e-12,
        "T2_div_identity_lp_rel_l2": 1e-3,
        "T2_div_after_projection_over_grad": 1e-12,
        "T4_mirror_equivariance_maxrel": 1e-8,
    }
    passed = True
    for chk in protocol["theorem_checks"].values():
        for k, v in chk.items():
            if k in tol and v > tol[k]:
                passed = False
    protocol["all_pass"] = passed
    protocol["integrity"] = {
        "sha256_of_code": hashlib.sha256(
            open(os.path.abspath(__file__), "rb").read()
        ).hexdigest(),
    }

    out = os.path.join(HERE, "p2b_b_response.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(protocol, fh, indent=2, ensure_ascii=False, sort_keys=True)
        fh.write("\n")

    print(f"[P2-B] b = {B_CONST:.10f}, theta_b = {THETA_B:.10f} rad, "
          f"1-cos = {ONE_MINUS_COS_TB:.6e}")
    for k, v in checks.items():
        print(f"[P2-B] {k}: T1exp {v['T1_master_expansion_maxrel']:.1e}, "
              f"T1E {v['T1_energy_defect_raw']:.1e}, "
              f"T2id {v['T2_div_identity_lp_rel_l2']:.1e}, "
              f"T2def {v['T2_defect_scale_full_field']:.3f}, "
              f"T2proj {v['T2_div_after_projection_over_grad']:.1e}, "
              f"T4mir {v['T4_mirror_equivariance_maxrel']:.1e}")
    for fname in fields:
        for i_real in (0, 1):
            c = protocol["coefficients"][fname][i_real]
            f = protocol["fits"][f"{fname}_r{i_real}"]
            print(f"[P2-B] {fname} r{i_real}: iso {c['isotropy_Sxy_over_Sxx']:.3f} "
                  f"(th 0.75); N1 {c['germano']['N1']:.4e}, "
                  f"NGeven {c['germano']['even_coeff_pred']:.3e}; "
                  f"L1 {c['kappa']['L1']:.4e}, L2 {c['kappa']['L2']:.4e}, "
                  f"k0 {c['kappa']['kappa0']:.4f}; M31 {c['m3']['M31']:.4e}")
            print(f"[P2-B]   fit NG: odd {f['NG']['odd_lin']:.4e} "
                  f"(ratio {f['NG']['odd_pred_ratio']}), even {f['NG']['even_quad']:.3e} "
                  f"(pred {f['NG']['pred_even_quad']:.3e})")
            print(f"[P2-B]   fit kappa: odd {f['kappa']['odd_lin']:.3e} "
                  f"(pred {f['kappa']['pred_odd_lin']:.3e}), even {f['kappa']['even_quad']:.3e} "
                  f"(pred {f['kappa']['pred_even_quad']:.3e})")
            print(f"[P2-B]   fit M3: odd {f['M3']['odd_lin']:.4e} "
                  f"(ratio {f['M3']['odd_pred_ratio']})")
    print(f"[P2-B] theorem checks ALL_PASS = {passed}")
    for fname in fields:
        for i_real in (0, 1):
            p = protocol["precision"][f"{fname}_r{i_real}"]
            print(f"[P2-B] precision {fname} r{i_real}:")
            for qty in ("NG", "kappa", "M3", "s2m", "s3m"):
                q = p[qty]
                p2s = "" if q.get("pred_c2") is None \
                    else f" (pred {q['pred_c2']:+.3e})"
                print(f"[P2-B]   {qty:5s}: c1 {q['c1']:+.4e} "
                      f"(pred {q['pred_c1']:+.4e}, ratio {q['c1_ratio']}), "
                      f"c2 {q['c2']:+.3e}{p2s}, "
                      f"maxresid {q['max_abs_residual']:.1e} "
                      f"(scale {q['scale']:.1e})")
    print(f"[P2-B] wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
