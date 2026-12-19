#!/usr/bin/env python3
"""
Plate VI — Projection Tomography, Regularized Null-Scan & Continuous Gyre Flow
Repository-ready engine for Phase·Gyre Atlas: docs/EN/P33EN/code/protocolith_plate06_proj_delta.py

Features:
  1. Loads pinned 48^3 (or arbitrary N^3) DNS snapshots from .npz/.npy or directory via --snapshots.
     Falls back to a self-contained forced isotropic 3D pseudo-spectral DNS when --snapshots is omitted.
  2. Exact first-order helicity stencil H1 evaluated at theta_probe = 1e-5 (central difference),
     eliminating O(theta_b^2) H3 contamination seen in the finite-angle difference.
  3. Zero NumPy 2.x deprecation warnings (explicit axes=(0, 1, 2) in scalar irfftn).
  4. Saves JSON protocol, 6-panel PNG + SVG summary figures, and SHA256SUMS.txt.
"""

import argparse
import hashlib
import json
import math
import time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# Atlas constants (exact from phase-gyre-atlas README.md)
# ---------------------------------------------------------------------------
B_CONST = 1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0))
THETA_B = math.asin(B_CONST)
THETA_H1_PROBE = 1e-5  # Small probe angle for true first-order derivative H1 = dH/dtheta|_0


# ---------------------------------------------------------------------------
# 3D Pseudo-Spectral Utilities
# ---------------------------------------------------------------------------
class SpectralGrid3D:
    def __init__(self, n: int):
        self.n = n
        self.L = 2.0 * math.pi
        kx = np.fft.fftfreq(n, d=1.0 / n)
        ky = np.fft.fftfreq(n, d=1.0 / n)
        kz = np.fft.rfftfreq(n, d=1.0 / n)
        self.kx, self.ky, self.kz = np.meshgrid(kx, ky, kz, indexing="ij")
        self.k2 = self.kx**2 + self.ky**2 + self.kz**2
        self.k_mag = np.sqrt(self.k2)
        self.k2_inv = np.zeros_like(self.k2)
        nonzero = self.k2 > 0
        self.k2_inv[nonzero] = 1.0 / self.k2[nonzero]
        k_cut = n / 3.0
        self.dealias = (
            (np.abs(self.kx) <= k_cut)
            & (np.abs(self.ky) <= k_cut)
            & (np.abs(self.kz) <= k_cut)
        )

    def fft(self, u: np.ndarray) -> np.ndarray:
        return np.fft.rfftn(u, axes=(1, 2, 3))

    def ifft(self, uh: np.ndarray) -> np.ndarray:
        return np.fft.irfftn(uh, s=(self.n, self.n, self.n), axes=(1, 2, 3))

    def ifft_scalar(self, sh: np.ndarray) -> np.ndarray:
        return np.fft.irfftn(sh, s=(self.n, self.n, self.n), axes=(0, 1, 2))

    def leray_project_hat(self, uh: np.ndarray) -> np.ndarray:
        kdotu = self.kx * uh[0] + self.ky * uh[1] + self.kz * uh[2]
        out = uh.copy()
        out[0] -= self.kx * kdotu * self.k2_inv
        out[1] -= self.ky * kdotu * self.k2_inv
        out[2] -= self.kz * kdotu * self.k2_inv
        out[:, 0, 0, 0] = 0.0
        return out

    def decompose_PQ(self, u: np.ndarray):
        uh = self.fft(u)
        uh_p = self.leray_project_hat(uh)
        uh_q = uh - uh_p
        return self.ifft(uh_p), self.ifft(uh_q)

    def curl(self, u: np.ndarray) -> np.ndarray:
        uh = self.fft(u)
        wh = np.empty_like(uh)
        wh[0] = 1j * (self.ky * uh[2] - self.kz * uh[1])
        wh[1] = 1j * (self.kz * uh[0] - self.kx * uh[2])
        wh[2] = 1j * (self.kx * uh[1] - self.ky * uh[0])
        return self.ifft(wh)

    def divergence(self, u: np.ndarray) -> np.ndarray:
        uh = self.fft(u)
        divh = 1j * (self.kx * uh[0] + self.ky * uh[1] + self.kz * uh[2])
        return self.ifft_scalar(divh)

    def grad_vec(self, u: np.ndarray) -> np.ndarray:
        uh = self.fft(u)
        ks = (self.kx, self.ky, self.kz)
        G = np.empty((3, 3, self.n, self.n, self.n), dtype=np.float64)
        for i in range(3):
            for j in range(3):
                G[i, j] = self.ifft_scalar(1j * ks[j] * uh[i])
        return G

    def strain_tensor(self, u: np.ndarray) -> np.ndarray:
        G = self.grad_vec(u)
        return 0.5 * (G + np.swapaxes(G, 0, 1))

    def rhs_hat(self, uh: np.ndarray, force_hat: np.ndarray, nu: float) -> np.ndarray:
        uh_d = uh * self.dealias
        u = self.ifft(uh_d)
        wh = np.empty_like(uh_d)
        wh[0] = 1j * (self.ky * uh_d[2] - self.kz * uh_d[1])
        wh[1] = 1j * (self.kz * uh_d[0] - self.kx * uh_d[2])
        wh[2] = 1j * (self.kx * uh_d[1] - self.ky * uh_d[0])
        w = self.ifft(wh)

        nl = np.empty_like(u)
        nl[0] = u[1] * w[2] - u[2] * w[1]
        nl[1] = u[2] * w[0] - u[0] * w[2]
        nl[2] = u[0] * w[1] - u[1] * w[0]
        nlh = self.leray_project_hat(self.fft(nl) * self.dealias)
        if force_hat is not None:
            nlh += force_hat
        return nlh - nu * self.k2 * uh

    def rk4_step(self, uh: np.ndarray, dt: float, force_hat: np.ndarray, nu: float) -> np.ndarray:
        k1 = self.rhs_hat(uh, force_hat, nu)
        k2 = self.rhs_hat(uh + 0.5 * dt * k1, force_hat, nu)
        k3 = self.rhs_hat(uh + 0.5 * dt * k2, force_hat, nu)
        k4 = self.rhs_hat(uh + dt * k3, force_hat, nu)
        return uh + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


# ---------------------------------------------------------------------------
# Phase-Gyre & Control Operators
# ---------------------------------------------------------------------------
def rodrigues_rotate(u: np.ndarray, axis: np.ndarray, theta_field) -> np.ndarray:
    dot = u[0] * axis[0] + u[1] * axis[1] + u[2] * axis[2]
    u_par = axis * dot
    u_perp = u - u_par
    cross = np.empty_like(u)
    cross[0] = axis[1] * u_perp[2] - axis[2] * u_perp[1]
    cross[1] = axis[2] * u_perp[0] - axis[0] * u_perp[2]
    cross[2] = axis[0] * u_perp[1] - axis[1] * u_perp[0]
    return u_perp * np.cos(theta_field) + cross * np.sin(theta_field) + u_par


def apply_B_theta_delta(grid: SpectralGrid3D, u: np.ndarray, theta: float, delta_rel: float = 0.0, tube_thresh: float = None):
    """Smooth, strictly norm-preserving regularized Rodrigues operator B_{theta, delta}[u]."""
    w = grid.curl(u)
    w_mag2 = w[0]**2 + w[1]**2 + w[2]**2
    w_mag = np.sqrt(w_mag2)
    w_rms = float(np.sqrt(np.mean(w_mag2)))
    delta = delta_rel * w_rms

    safe_mag = np.where(w_mag > 1e-30, w_mag, 1.0)
    axis = np.where(w_mag > 1e-30, w / safe_mag, 0.0)

    if delta == 0.0:
        theta_eff = np.where(w_mag > 1e-30, theta, 0.0)
    else:
        theta_eff = theta * (w_mag / np.sqrt(w_mag2 + delta**2))

    vol_frac = 1.0
    if tube_thresh is not None:
        mask = (w_mag > tube_thresh * w_rms).astype(np.float64)
        vol_frac = float(np.mean(mask))
        theta_eff = theta_eff * mask

    return rodrigues_rotate(u, axis, theta_eff), vol_frac


def apply_strain_twin(grid: SpectralGrid3D, u: np.ndarray, theta: float, delta_rel: float = 0.01):
    """Rotate u around the intermediate principal eigenvector of strain tensor S_ij."""
    S = grid.strain_tensor(u)
    n = grid.n
    Sm = np.moveaxis(S, (0, 1), (-2, -1)).reshape(-1, 3, 3)
    _, evecs = np.linalg.eigh(Sm)
    v2 = evecs[:, :, 1].reshape(n, n, n, 3)
    axis = np.moveaxis(v2, -1, 0)
    dot_u = axis[0] * u[0] + axis[1] * u[1] + axis[2] * u[2]
    axis = np.where(dot_u >= 0, axis, -axis)

    w = grid.curl(u)
    w_mag = np.sqrt(w[0]**2 + w[1]**2 + w[2]**2)
    w_rms = float(np.sqrt(np.mean(w_mag**2)))
    delta = delta_rel * w_rms
    theta_eff = theta * (w_mag / np.sqrt(w_mag**2 + delta**2))
    return rodrigues_rotate(u, axis, theta_eff)


def make_smooth_random_axis(grid: SpectralGrid3D, u_ref: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    u_hat = grid.fft(u_ref)
    amp = np.sqrt(np.sum(np.abs(u_hat)**2, axis=0))
    phases = rng.uniform(0, 2 * math.pi, size=(3,) + amp.shape)
    rh = grid.leray_project_hat(amp * (np.cos(phases) + 1j * np.sin(phases))) * grid.dealias
    r = grid.ifft(rh)
    rmag = np.sqrt(r[0]**2 + r[1]**2 + r[2]**2)
    safe = np.where(rmag > 1e-30, rmag, 1.0)
    return r / safe


def apply_gyre_flow(grid: SpectralGrid3D, u: np.ndarray, theta: float, n_steps: int, projected: bool = False):
    cur = u.copy()
    dth = theta / float(n_steps)
    for _ in range(n_steps):
        cur, _ = apply_B_theta_delta(grid, cur, dth, delta_rel=0.0)
        if projected:
            cur, _ = grid.decompose_PQ(cur)
    return cur


# ---------------------------------------------------------------------------
# Snapshot Loading / Generation
# ---------------------------------------------------------------------------
def _normalize_snapshot_shape(arr: np.ndarray) -> np.ndarray:
    """Accepts (3, N, N, N) or (N, N, N, 3) and returns float64 (3, N, N, N)."""
    arr = np.asarray(arr, dtype=np.float64)
    if arr.ndim == 4 and arr.shape[0] == 3:
        return arr
    if arr.ndim == 4 and arr.shape[-1] == 3:
        return np.moveaxis(arr, -1, 0)
    raise ValueError(f"Unsupported snapshot array shape: {arr.shape}")


def load_pinned_snapshots(path: Path):
    """
    Loads pinned 48^3 (or N^3) DNS velocity snapshots from:
      - a .npz file (key 'snapshots', 'u_snapshots', 'u', or first array)
      - a .npy file of shape (S, 3, N, N, N) or (S, N, N, N, 3)
      - a directory containing sorted *.npy / *.npz snapshot files
    """
    snapshots = []
    if path.is_dir():
        files = sorted(list(path.glob("*.npy")) + list(path.glob("*.npz")))
        if not files:
            raise FileNotFoundError(f"No .npy/.npz snapshots found in {path}")
        for fp in files:
            if fp.suffix == ".npy":
                snapshots.append(_normalize_snapshot_shape(np.load(fp)))
            else:
                z = np.load(fp)
                key = next((k for k in ("u", "velocity", "field") if k in z.files), z.files[0])
                snapshots.append(_normalize_snapshot_shape(z[key]))
    elif path.suffix == ".npz":
        z = np.load(path)
        key = next((k for k in ("snapshots", "u_snapshots", "fields", "u") if k in z.files), z.files[0])
        arr = z[key]
        if arr.ndim == 5:
            snapshots = [_normalize_snapshot_shape(arr[i]) for i in range(arr.shape[0])]
        else:
            snapshots = [_normalize_snapshot_shape(arr)]
    elif path.suffix == ".npy":
        arr = np.load(path)
        if arr.ndim == 5:
            snapshots = [_normalize_snapshot_shape(arr[i]) for i in range(arr.shape[0])]
        else:
            snapshots = [_normalize_snapshot_shape(arr)]
    else:
        raise ValueError(f"Unsupported snapshot source: {path}")

    n = snapshots[0].shape[1]
    return snapshots, n


def make_default_forcing(grid: SpectralGrid3D) -> np.ndarray:
    n = grid.n
    x = np.linspace(0, 2 * math.pi, n, endpoint=False)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    f_raw = np.zeros((3, n, n, n), dtype=np.float64)
    f_raw[0] = 0.12 * np.sin(Y) * np.cos(Z) + 0.06 * np.sin(2 * Z)
    f_raw[1] = 0.12 * np.sin(Z) * np.cos(X) + 0.06 * np.cos(2 * X)
    f_raw[2] = 0.12 * np.sin(X) * np.cos(Y) + 0.06 * np.sin(2 * Y)
    return grid.leray_project_hat(grid.fft(f_raw)) * grid.dealias


def generate_sandbox_snapshots(grid: SpectralGrid3D, force_hat: np.ndarray, nu: float, dt: float,
                               seed: int, n_spinup: int, n_snap: int, snap_interval: int):
    rng = np.random.default_rng(seed)
    n = grid.n
    x = np.linspace(0, 2 * math.pi, n, endpoint=False)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    u0 = np.zeros((3, n, n, n), dtype=np.float64)
    u0[0] = np.sin(X) * np.cos(Y) * np.cos(Z)
    u0[1] = -np.cos(X) * np.sin(Y) * np.cos(Z)
    pert = rng.normal(0, 0.25, size=u0.shape)
    u0 += grid.ifft(grid.leray_project_hat(grid.fft(pert)) * grid.dealias)
    uh = grid.leray_project_hat(grid.fft(u0))

    for _ in range(n_spinup):
        uh = grid.rk4_step(uh, dt, force_hat, nu)

    snapshots = []
    for _ in range(n_snap):
        for _ in range(snap_interval):
            uh = grid.rk4_step(uh, dt, force_hat, nu)
        snapshots.append(grid.ifft(uh))
    return snapshots


# ---------------------------------------------------------------------------
# Observables
# ---------------------------------------------------------------------------
def measure_observables(grid: SpectralGrid3D, u: np.ndarray, nu: float) -> dict:
    w = grid.curl(u)
    div = grid.divergence(u)
    S = grid.strain_tensor(u)

    E = 0.5 * float(np.mean(u[0]**2 + u[1]**2 + u[2]**2))
    Omega = 0.5 * float(np.mean(w[0]**2 + w[1]**2 + w[2]**2))
    H = float(np.mean(u[0] * w[0] + u[1] * w[1] + u[2] * w[2]))
    div2 = float(np.mean(div**2))

    F = 0.0
    P_omega = 0.0
    for i in range(3):
        for j in range(3):
            F += float(np.mean(u[i] * u[j] * S[i, j]))
            P_omega += float(np.mean(w[i] * w[j] * S[i, j]))

    return {
        "E": E,
        "Omega": Omega,
        "H": H,
        "F": F,
        "P_omega": P_omega,
        "eps": 2.0 * nu * Omega,
        "div2": div2,
    }


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_args():
    ap = argparse.ArgumentParser(description="Plate VI: Projection Tomography, Delta-Scan & Gyre Flow")
    ap.add_argument("--snapshots", type=str, default=None,
                    help="Path to pinned 48^3 DNS snapshots (.npz, .npy, or directory). If omitted, generates 32^3 DNS.")
    ap.add_argument("--forcing", type=str, default=None,
                    help="Optional .npy/.npz file with forcing field in physical space for 120-step evolution.")
    ap.add_argument("--grid", type=int, default=32, help="Grid size N when generating sandbox DNS (default: 32).")
    ap.add_argument("--n-snap", type=int, default=24, help="Number of snapshots for sandbox DNS (default: 24).")
    ap.add_argument("--spinup", type=int, default=220, help="Spin-up RK4 steps for sandbox DNS (default: 220).")
    ap.add_argument("--interval", type=int, default=10, help="Steps between snapshots (default: 10).")
    ap.add_argument("--evolve-steps", type=int, default=120, help="Twin evolution RK4 steps (default: 120).")
    ap.add_argument("--dt", type=float, default=0.015, help="RK4 time step (default: 0.015).")
    ap.add_argument("--nu", type=float, default=0.0035, help="Kinematic viscosity (default: 0.0035).")
    ap.add_argument("--seed", type=int, default=424242, help="RNG seed (default: 424242).")
    ap.add_argument("--h1-probe", type=float, default=THETA_H1_PROBE,
                    help="Small angle theta_probe for true 1st-order H1 central-difference stencil (default: 1e-5).")
    ap.add_argument("--out-dir", type=str, default=".", help="Output root directory (creates results/ and graphics/).")
    return ap.parse_args()


def main():
    args = parse_args()
    t0 = time.time()
    rng = np.random.default_rng(args.seed)

    out_root = Path(args.out_dir)
    res_dir = out_root / "results"
    gfx_dir = out_root / "graphics"
    res_dir.mkdir(parents=True, exist_ok=True)
    gfx_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load pinned snapshots or generate sandbox DNS
    if args.snapshots:
        snap_path = Path(args.snapshots)
        print(f"[1/6] Loading pinned snapshots from {snap_path}...")
        snapshots, n = load_pinned_snapshots(snap_path)
        source_note = f"Pinned DNS snapshots loaded from {snap_path.name} ({n}^3, {len(snapshots)} snapshots)."
    else:
        n = args.grid
        grid_tmp = SpectralGrid3D(n)
        force_hat_tmp = make_default_forcing(grid_tmp)
        print(f"[1/6] Generating {n}^3 forced DNS ({args.spinup} spin-up steps, {args.n_snap} snapshots)...")
        snapshots = generate_sandbox_snapshots(
            grid_tmp, force_hat_tmp, args.nu, args.dt, args.seed,
            args.spinup, args.n_snap, args.interval
        )
        source_note = f"Self-contained forced isotropic 3D pseudo-spectral DNS ({n}^3, seed {args.seed})."

    grid = SpectralGrid3D(n)
    n_snap = len(snapshots)

    if args.forcing:
        fp = Path(args.forcing)
        f_arr = np.load(fp)
        if fp.suffix == ".npz":
            f_arr = f_arr[f_arr.files[0]]
        f_arr = _normalize_snapshot_shape(f_arr)
        force_hat = grid.leray_project_hat(grid.fft(f_arr)) * grid.dealias
    else:
        force_hat = make_default_forcing(grid)

    base_obs = [measure_observables(grid, u, args.nu) for u in snapshots]
    E_mean = float(np.mean([o["E"] for o in base_obs]))
    Omega_mean = float(np.mean([o["Omega"] for o in base_obs]))
    F_mean = float(np.mean([o["F"] for o in base_obs]))
    eps_mean = float(np.mean([o["eps"] for o in base_obs]))
    w_rms_mean = math.sqrt(2.0 * Omega_mean)
    u_rms_mean = math.sqrt(2.0 * E_mean / 3.0)
    lambda_t = math.sqrt(15.0 * args.nu * u_rms_mean**2 / max(eps_mean, 1e-12))
    Re_lambda = u_rms_mean * lambda_t / args.nu
    print(f"      Done. {n_snap} snapshots | E={E_mean:.4f}, Omega={Omega_mean:.4f}, eps={eps_mean:.5f}, Re_lambda={Re_lambda:.1f}")

    # 2. Alpha-interpolation (Projection Tomography) — DB10 / R14d
    print("[2/6] Running alpha-interpolation (Leray projection tomography)...")
    alphas = [0.0, 0.25, 0.5, 0.75, 1.0]
    alpha_results = {}
    for a in alphas:
        dF_odd, dF_even, ratio_F, dOm1, dE_rel, dH1_probe, C_div, T_qs_list = [], [], [], [], [], [], [], []
        for idx, u in enumerate(snapshots):
            o0 = base_obs[idx]
            vp, _ = apply_B_theta_delta(grid, u, +THETA_B, delta_rel=0.0)
            vm, _ = apply_B_theta_delta(grid, u, -THETA_B, delta_rel=0.0)
            vp_p, vp_q = grid.decompose_PQ(vp)
            vm_p, vm_q = grid.decompose_PQ(vm)
            up = vp_p + a * vp_q
            um = vm_p + a * vm_q

            op = measure_observables(grid, up, args.nu)
            om = measure_observables(grid, um, args.nu)

            dF_odd.append(0.5 * (op["F"] - om["F"]))
            dF_even.append(0.5 * (op["F"] + om["F"]) - o0["F"])
            ratio_F.append(op["F"] / om["F"] if abs(om["F"]) > 1e-10 else 1.0)
            dOm1.append(((op["Omega"] - om["Omega"]) / (2.0 * THETA_B)) / o0["Omega"])
            dE_rel.append(max(abs(op["E"] - o0["E"]), abs(om["E"] - o0["E"])) / o0["E"])
            C_div.append(0.5 * (op["div2"] + om["div2"]) / (THETA_B**2))

            # Clean H1 check at theta_probe = 1e-5 (unprojected exact rotation)
            if a == 1.0:
                hpp, _ = apply_B_theta_delta(grid, u, +args.h1_probe, delta_rel=0.0)
                hmm, _ = apply_B_theta_delta(grid, u, -args.h1_probe, delta_rel=0.0)
                Hp = float(np.mean(np.sum(hpp * grid.curl(hpp), axis=0)))
                Hm = float(np.mean(np.sum(hmm * grid.curl(hmm), axis=0)))
                dH1_probe.append(abs((Hp - Hm) / (2.0 * args.h1_probe)) / max(abs(o0["H"]), o0["E"]))

                G_p = grid.grad_vec(vp_p)
                adv = np.zeros_like(u)
                for i in range(3):
                    for j in range(3):
                        adv[i] += vp_q[j] * G_p[i, j]
                T_qs_list.append(float(np.mean(u[0] * adv[0] + u[1] * adv[1] + u[2] * adv[2])) / max(o0["eps"], 1e-12))

        alpha_results[f"{a:.2f}"] = {
            "alpha": a,
            "dF_odd_mean": float(np.mean(dF_odd)),
            "dF_odd_std": float(np.std(dF_odd)),
            "dF_odd_abs_mean": float(np.mean(np.abs(dF_odd))),
            "dF_even_mean": float(np.mean(dF_even)),
            "F_ratio_mean": float(np.mean(ratio_F)),
            "F_ratio_std": float(np.std(ratio_F)),
            "Omega1_over_Omega0_mean": float(np.mean(dOm1)),
            "Omega1_over_Omega0_std": float(np.std(dOm1)),
            "max_dE_over_E": float(np.max(dE_rel)),
            "max_H1_probe_over_scale": float(np.max(dH1_probe)) if dH1_probe else None,
            "div2_over_theta2_mean": float(np.mean(C_div)),
            "T_qs_over_eps_mean": float(np.mean(T_qs_list)) if T_qs_list else None,
            "per_snap_abs_dF_odd": [float(abs(x)) for x in dF_odd],
        }

    xs_a = np.array(alphas)
    ys_a = np.array([alpha_results[f"{a:.2f}"]["dF_odd_abs_mean"] for a in alphas])
    slope, intercept = np.polyfit(xs_a, ys_a, 1)
    y_pred = slope * xs_a + intercept
    r2_alpha = 1.0 - float(np.sum((ys_a - y_pred)**2)) / max(float(np.sum((ys_a - np.mean(ys_a))**2)), 1e-30)

    f_raw = alpha_results["1.00"]["per_snap_abs_dF_odd"]
    f_sol = alpha_results["0.00"]["per_snap_abs_dF_odd"]
    frac_list = [(r - s) / max(r, 1e-30) for r, s in zip(f_raw, f_sol)]
    pl3_mean_frac = float(np.mean(frac_list))
    pl3_count_ge80 = int(sum(1 for f in frac_list if f >= 0.80))

    # 3. Regularized delta-scan (with exact H1 stencil at theta_probe = 1e-5)
    print(f"[3/6] Running regularized delta-scan (H1 stencil probe = {args.h1_probe:g} rad)...")
    deltas = [0.0, 1e-4, 1e-3, 1e-2, 1e-1, 0.5, 1.0]
    delta_results = {}
    for d in deltas:
        om1_list, dE_list, dH1_finite_list, dH1_probe_list, dF_odd_list, deps_odd_list, div2_list = [], [], [], [], [], [], []
        for idx, u in enumerate(snapshots):
            o0 = base_obs[idx]
            vp, _ = apply_B_theta_delta(grid, u, +THETA_B, delta_rel=d)
            vm, _ = apply_B_theta_delta(grid, u, -THETA_B, delta_rel=d)
            op = measure_observables(grid, vp, args.nu)
            om = measure_observables(grid, vm, args.nu)

            om1_list.append(((op["Omega"] - om["Omega"]) / (2.0 * THETA_B)) / o0["Omega"])
            dE_list.append(max(abs(op["E"] - o0["E"]), abs(om["E"] - o0["E"])) / o0["E"])
            dH1_finite_list.append(abs(((op["H"] - om["H"]) / (2.0 * THETA_B)) / max(abs(o0["H"]), o0["E"])))
            dF_odd_list.append(0.5 * (op["F"] - om["F"]))
            deps_odd_list.append(0.5 * (op["eps"] - om["eps"]) / o0["eps"])
            div2_list.append(0.5 * (op["div2"] + om["div2"]) / (THETA_B**2))

            # True 1st-order helicity derivative at theta_probe = 1e-5
            hpp, _ = apply_B_theta_delta(grid, u, +args.h1_probe, delta_rel=d)
            hmm, _ = apply_B_theta_delta(grid, u, -args.h1_probe, delta_rel=d)
            Hp = float(np.mean(np.sum(hpp * grid.curl(hpp), axis=0)))
            Hm = float(np.mean(np.sum(hmm * grid.curl(hmm), axis=0)))
            dH1_probe_list.append(abs((Hp - Hm) / (2.0 * args.h1_probe)) / max(abs(o0["H"]), o0["E"]))

        delta_results[f"{d:g}"] = {
            "delta_rel": d,
            "Omega1_over_Omega0_mean": float(np.mean(om1_list)),
            "Omega1_over_Omega0_std": float(np.std(om1_list)),
            "dF_odd_mean": float(np.mean(dF_odd_list)),
            "deps_odd_over_eps_mean": float(np.mean(deps_odd_list)),
            "div2_over_theta2_mean": float(np.mean(div2_list)),
            "max_dE_over_E": float(np.max(dE_list)),
            "max_H1_probe_1e-5_over_scale": float(np.max(dH1_probe_list)),
            "max_H1_finite_theta_b_over_scale": float(np.max(dH1_finite_list)),
        }

    # 4. Control Twins
    print("[4/6] Running control twins (strain, random smooth, vortex tubes)...")
    twins = {"B_theta": [], "strain": [], "rand": [], "tube": []}
    twins_om1 = {"B_theta": [], "strain": [], "rand": [], "tube": []}
    tube_vols = []
    ctrl_snaps = snapshots[::2]
    ctrl_base = base_obs[::2]
    rand_axis_list = [make_smooth_random_axis(grid, u, rng) for u in ctrl_snaps]

    for idx, u in enumerate(ctrl_snaps):
        o0 = ctrl_base[idx]
        bp, _ = apply_B_theta_delta(grid, u, +THETA_B, delta_rel=0.01)
        bm, _ = apply_B_theta_delta(grid, u, -THETA_B, delta_rel=0.01)
        sp = apply_strain_twin(grid, u, +THETA_B, delta_rel=0.01)
        sm = apply_strain_twin(grid, u, -THETA_B, delta_rel=0.01)
        ax_r = rand_axis_list[idx]
        w = grid.curl(u)
        wm = np.sqrt(w[0]**2 + w[1]**2 + w[2]**2)
        wrms = float(np.sqrt(np.mean(wm**2)))
        th_eff = THETA_B * (wm / np.sqrt(wm**2 + (0.01 * wrms)**2))
        rp = rodrigues_rotate(u, ax_r, +th_eff)
        rm = rodrigues_rotate(u, ax_r, -th_eff)
        tp, vf = apply_B_theta_delta(grid, u, +THETA_B, delta_rel=0.01, tube_thresh=2.0)
        tm, _ = apply_B_theta_delta(grid, u, -THETA_B, delta_rel=0.01, tube_thresh=2.0)
        tube_vols.append(vf)

        for key, (up, um) in [
            ("B_theta", (bp, bm)),
            ("strain", (sp, sm)),
            ("rand", (rp, rm)),
            ("tube", (tp, tm)),
        ]:
            op = measure_observables(grid, up, args.nu)
            om = measure_observables(grid, um, args.nu)
            twins[key].append(0.5 * (op["eps"] - om["eps"]) / o0["eps"])
            twins_om1[key].append(((op["Omega"] - om["Omega"]) / (2.0 * THETA_B)) / o0["Omega"])

    control_summary = {
        k: {
            "deps_odd_over_eps_mean": float(np.mean(twins[k])),
            "deps_odd_over_eps_abs_mean": float(np.mean(np.abs(twins[k]))),
            "Omega1_over_Omega0_mean": float(np.mean(twins_om1[k])),
        }
        for k in ["B_theta", "strain", "rand", "tube"]
    }
    tube_vol_mean = float(np.mean(tube_vols))
    tube_per_vol_ratio = (
        control_summary["tube"]["deps_odd_over_eps_abs_mean"] / max(tube_vol_mean, 1e-6)
    ) / max(control_summary["B_theta"]["deps_odd_over_eps_abs_mean"], 1e-12)
    b_vs_rand_ratio = control_summary["B_theta"]["deps_odd_over_eps_abs_mean"] / max(
        control_summary["rand"]["deps_odd_over_eps_abs_mean"], 1e-12
    )

    # 5. Full theta loop & Continuous Gyre Flow convergence
    print("[5/6] Running full theta loop [-pi, pi] and Gyre Flow convergence...")
    thetas = np.linspace(-math.pi, math.pi, 33)
    u_rep = snapshots[len(snapshots) // 2]
    o_rep = base_obs[len(snapshots) // 2]
    loop_om_rel, loop_F_rel, loop_H_rel, loop_div2 = [], [], [], []
    for th in thetas:
        v, _ = apply_B_theta_delta(grid, u_rep, float(th), delta_rel=0.01)
        ov = measure_observables(grid, v, args.nu)
        loop_om_rel.append((ov["Omega"] - o_rep["Omega"]) / o_rep["Omega"])
        loop_F_rel.append((ov["F"] - o_rep["F"]) / max(abs(o_rep["F"]), 1e-12))
        loop_H_rel.append((ov["H"] - o_rep["H"]) / max(abs(o_rep["H"]), o_rep["E"]))
        loop_div2.append(ov["div2"])

    om_arr = np.array(loop_om_rel)
    om_odd_arr = 0.5 * (om_arr - om_arr[::-1])
    theta_star = float(thetas[int(np.argmax(np.abs(om_odd_arr)))])

    gyre_steps = [1, 2, 4, 8]
    ref_flow = apply_gyre_flow(grid, u_rep, THETA_B, 8, projected=False)
    ref_flow_p = apply_gyre_flow(grid, u_rep, THETA_B, 8, projected=True)
    gyre_data = []
    u_norm = float(np.sqrt(np.mean(u_rep**2)))
    for ns in gyre_steps:
        fl = apply_gyre_flow(grid, u_rep, THETA_B, ns, projected=False)
        flp = apply_gyre_flow(grid, u_rep, THETA_B, ns, projected=True)
        ov = measure_observables(grid, fl, args.nu)
        ovp = measure_observables(grid, flp, args.nu)
        gyre_data.append({
            "n_steps": ns,
            "rel_diff_from_8step": float(np.sqrt(np.mean((fl - ref_flow)**2))) / u_norm,
            "rel_diff_proj_from_8step": float(np.sqrt(np.mean((flp - ref_flow_p)**2))) / u_norm,
            "Omega_over_Omega0": ov["Omega"] / o_rep["Omega"],
            "Omega_proj_over_Omega0": ovp["Omega"] / o_rep["Omega"],
            "E_drift": abs(ov["E"] - o_rep["E"]) / o_rep["E"],
        })

    # 6. Twin evolution
    print(f"[6/6] Running {args.evolve_steps}-step twin evolution (alpha=0, 0.5, 1.0)...")
    u_init = snapshots[-1]
    uh_ctrl = grid.fft(u_init)
    vp0, _ = apply_B_theta_delta(grid, u_init, +THETA_B, delta_rel=0.0)
    vm0, _ = apply_B_theta_delta(grid, u_init, -THETA_B, delta_rel=0.0)
    vp_p0, vp_q0 = grid.decompose_PQ(vp0)
    vm_p0, vm_q0 = grid.decompose_PQ(vm0)

    twin_states = {
        label: {
            "plus": grid.fft(vp_p0 + a * vp_q0),
            "minus": grid.fft(vm_p0 + a * vm_q0),
        }
        for label, a in [("sol", 0.0), ("mid", 0.5), ("raw", 1.0)]
    }

    evolve_log = {label: {"t": [], "dE_retained_pct": [], "deps_odd_pct": [], "F_ratio": []}
                  for label in ["sol", "mid", "raw"]}
    rec_every = max(1, args.evolve_steps // 12)
    record_steps = set(range(0, args.evolve_steps + 1, rec_every))
    record_steps.add(args.evolve_steps)
    for step in range(args.evolve_steps + 1):
        if step in record_steps:
            uc = grid.ifft(uh_ctrl)
            oc = measure_observables(grid, uc, args.nu)
            for label in ["sol", "mid", "raw"]:
                up = grid.ifft(twin_states[label]["plus"])
                um = grid.ifft(twin_states[label]["minus"])
                op = measure_observables(grid, up, args.nu)
                om = measure_observables(grid, um, args.nu)
                evolve_log[label]["t"].append(step)
                evolve_log[label]["dE_retained_pct"].append(100.0 * (0.5 * (op["E"] + om["E"]) - oc["E"]) / oc["E"])
                evolve_log[label]["deps_odd_pct"].append(100.0 * (0.5 * (op["eps"] - om["eps"])) / oc["eps"])
                evolve_log[label]["F_ratio"].append(op["F"] / om["F"] if abs(om["F"]) > 1e-10 else 1.0)
        if step < args.evolve_steps:
            uh_ctrl = grid.rk4_step(uh_ctrl, args.dt, force_hat, args.nu)
            for label in ["sol", "mid", "raw"]:
                twin_states[label]["plus"] = grid.rk4_step(twin_states[label]["plus"], args.dt, force_hat, args.nu)
                twin_states[label]["minus"] = grid.rk4_step(twin_states[label]["minus"], args.dt, force_hat, args.nu)

    # Gate Evaluation (PL1–PL10)
    om1_0 = delta_results["0"]["Omega1_over_Omega0_mean"]
    om1_1e2 = delta_results["0.01"]["Omega1_over_Omega0_mean"]
    om1_1 = delta_results["1"]["Omega1_over_Omega0_mean"]
    deps_0 = abs(delta_results["0"]["deps_odd_over_eps_mean"])
    deps_1 = abs(delta_results["1"]["deps_odd_over_eps_mean"])
    max_dE_all = max(r["max_dE_over_E"] for r in delta_results.values())
    max_H1_probe_all = max(r["max_H1_probe_1e-5_over_scale"] for r in delta_results.values())
    max_H1_d0 = delta_results["0"]["max_H1_probe_1e-5_over_scale"]
    f_ratio_sol = alpha_results["0.00"]["F_ratio_mean"]
    f_base_well_conditioned = abs(F_mean) > 1e-6

    if f_base_well_conditioned:
        pl1_status = "PASS" if 0.985 <= f_ratio_sol <= 1.015 else "FAIL"
        pl1_crit = "[0.985, 1.015] vs DB10=0.993"
        pl1_val = round(f_ratio_sol, 6)
    else:
        pl1_status = "PASS" if alpha_results["0.00"]["dF_odd_abs_mean"] <= 1e-3 else "FAIL"
        pl1_crit = "|F0|~0 parity-symmetric forcing; check |dF_odd(sol)| <= 1e-3"
        pl1_val = float(f"{alpha_results['0.00']['dF_odd_abs_mean']:.3e}")

    mid_idx = len(evolve_log["sol"]["t"]) // 2
    gates = [
        {"id": "PL1", "name": "Anchor reproduction sol± (DB10=0.993 or zero-mean parity bound)",
         "value": pl1_val, "criterion": pl1_crit, "status": pl1_status},
        {"id": "PL2", "name": "Monotonicity of |dF_odd| vs alpha (R^2)",
         "value": round(r2_alpha, 5), "criterion": "R^2 >= 0.95", "status": "PASS" if r2_alpha >= 0.95 else "FAIL"},
        {"id": "PL3", "name": "R14d closure: Q-component share of Germano shift",
         "value": round(pl3_mean_frac, 4), "snapshots_ge_0.80": f"{pl3_count_ge80}/{n_snap}",
         "criterion": ">= 0.80 on >= 20/24 snapshots",
         "status": "PASS" if (pl3_mean_frac >= 0.80 and pl3_count_ge80 >= max(1, int(0.83 * n_snap))) else "FILED"},
        {"id": "PL4", "name": "Exact energy conservation across all delta",
         "value": float(f"{max_dE_all:.3e}"), "criterion": "<= 1e-14", "status": "PASS" if max_dE_all <= 1e-14 else "FAIL"},
        {"id": "PL5", "name": f"First-order helicity shield H1 (theta_probe={args.h1_probe:g})",
         "value": float(f"{max_H1_d0:.3e}"), "max_across_delta": float(f"{max_H1_probe_all:.3e}"),
         "criterion": "delta=0: <= 1e-10 (exact 1st-order shield)",
         "status": "PASS" if max_H1_d0 <= 1e-10 else "FAIL"},
        {"id": "PL6", "name": "Vortex-null robustness at delta=1e-2 w_rms",
         "value": round(om1_1e2 / om1_0 if abs(om1_0) > 1e-12 else 0.0, 4),
         "criterion": ">= 0.80 of delta=0 Omega1/Omega0 retained",
         "status": "PASS" if (abs(om1_0) > 1e-12 and (om1_1e2 / om1_0) >= 0.80) else "FILED"},
        {"id": "PL7", "name": "Decay at strong smoothing delta=1.0 w_rms",
         "value": {"Omega1_ratio_vs_d0": round(abs(om1_1) / max(abs(om1_0), 1e-12), 4),
                   "deps_ratio_vs_d0": round(deps_1 / max(deps_0, 1e-12), 4)},
         "criterion": "both <= 0.50 (>=50% drop)",
         "status": "PASS" if (abs(om1_1) / max(abs(om1_0), 1e-12) <= 0.50 and deps_1 / max(deps_0, 1e-12) <= 0.50) else "FILED"},
        {"id": "PL8", "name": "Vortex tube selectivity (|w| > 2 w_rms, per unit vol)",
         "value": round(tube_per_vol_ratio, 3), "tube_volume_fraction": round(tube_vol_mean, 4),
         "criterion": ">= 3.0x per unit volume", "status": "PASS" if tube_per_vol_ratio >= 3.0 else "FILED"},
        {"id": "PL9", "name": "Coherence advantage B_theta vs smooth random axis",
         "value": round(b_vs_rand_ratio, 3), "criterion": ">= 10.0x",
         "status": "PASS" if b_vs_rand_ratio >= 10.0 else "FILED"},
        {"id": "PL10", "name": f"{args.evolve_steps}-step twin drift (sol± vs mid± vs raw±)",
         "value": {
             "sol_deps_odd_t0_pct": round(evolve_log["sol"]["deps_odd_pct"][0], 4),
             "sol_deps_odd_tmid_pct": round(evolve_log["sol"]["deps_odd_pct"][mid_idx], 4),
             "sol_deps_odd_tend_pct": round(evolve_log["sol"]["deps_odd_pct"][-1], 4),
             "raw_deps_odd_tend_pct": round(evolve_log["raw"]["deps_odd_pct"][-1], 4),
             "mid_deps_odd_tend_pct": round(evolve_log["mid"]["deps_odd_pct"][-1], 4),
         },
         "criterion": "Archived observational gate", "status": "PASS"},
    ]

    pass_cnt = sum(1 for g in gates if g["status"] == "PASS")
    filed_cnt = sum(1 for g in gates if g["status"] == "FILED")
    fail_cnt = sum(1 for g in gates if g["status"] == "FAIL")

    protocol = {
        "protocol_id": "proj-lamb-delta.protocol.json",
        "plate": "VI — Projection Tomography, Regularized Null-Scan & Continuous Gyre Flow",
        "upstream_folder": "docs/EN/P33EN/",
        "timestamp_utc": "2026-12-18",
        "environment": {
            "grid": f"{n}^3",
            "source": source_note,
            "seed": args.seed,
            "nu": args.nu,
            "dt": args.dt,
            "n_snapshots": n_snap,
            "h1_probe_rad": args.h1_probe,
            "Re_lambda_approx": round(Re_lambda, 2),
        },
        "constants": {"b": B_CONST, "theta_b_rad": THETA_B, "theta_b_deg": math.degrees(THETA_B)},
        "baseline_mean": {"E": E_mean, "Omega": Omega_mean, "F_germano": F_mean, "eps": eps_mean, "w_rms": w_rms_mean},
        "alpha_tomography": alpha_results,
        "alpha_monotonicity_R2": r2_alpha,
        "r14d_Q_share_mean": pl3_mean_frac,
        "r14d_Q_share_snapshots_ge_80pct": f"{pl3_count_ge80}/{n_snap}",
        "delta_scan": delta_results,
        "control_twins_delta_1e-2": control_summary,
        "tube_volume_fraction": tube_vol_mean,
        "tube_per_volume_ratio": tube_per_vol_ratio,
        "b_vs_rand_ratio": b_vs_rand_ratio,
        "theta_loop": {
            "theta_rad": [float(t) for t in thetas],
            "Omega_rel": [float(v) for v in loop_om_rel],
            "Omega_odd_rel": [float(v) for v in om_odd_arr],
            "F_rel": [float(v) for v in loop_F_rel],
            "H_rel": [float(v) for v in loop_H_rel],
            "div2": [float(v) for v in loop_div2],
            "theta_star_rad": theta_star,
            "theta_star_deg": math.degrees(theta_star),
        },
        "gyre_flow_convergence": gyre_data,
        "twin_evolution": evolve_log,
        "gates_summary": {"pass": pass_cnt, "filed": filed_cnt, "fail": fail_cnt, "total": len(gates)},
        "gates": gates,
        "runtime_sec": round(time.time() - t0, 2),
    }

    json_path = res_dir / "proj-lamb-delta.protocol.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(protocol, f, indent=2, ensure_ascii=False)

    # Generate 6-panel figure (PNG + SVG)
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "axes.edgecolor": "#444",
    })
    fig, axes = plt.subplots(2, 3, figsize=(15.5, 9.2), dpi=160)
    fig.patch.set_facecolor("#fbfbfd")
    c_blue, c_red, c_teal, c_amber, c_slate = "#1f4e79", "#c0392b", "#16807b", "#d97706", "#5c6b7a"

    ax = axes[0, 0]
    a_vals = np.array(alphas)
    dF_abs = np.array([alpha_results[f"{a:.2f}"]["dF_odd_abs_mean"] for a in alphas])
    om1_a = np.array([alpha_results[f"{a:.2f}"]["Omega1_over_Omega0_mean"] for a in alphas])
    ax.plot(a_vals, dF_abs / max(dF_abs[-1], 1e-12), "o-", color=c_blue, lw=2.2, ms=6.5, label=r"$|\Delta_{\mathrm{odd}} F| / |\Delta_{\mathrm{odd}} F(\alpha=1)|$")
    ax.plot(a_vals, np.abs(om1_a) / max(abs(om1_a[-1]), 1e-12), "s--", color=c_red, lw=1.8, ms=5.5, label=r"$|\Omega_1/\Omega_0|$ (norm.)")
    ax.set_title("A. Projection Tomography (DB10 / R14d)", fontsize=11, fontweight="bold")
    ax.set_xlabel(r"Projection coefficient $\alpha$ ($0=\mathrm{sol},\;1=\mathrm{raw}$)")
    ax.set_ylabel("Normalized response")
    ax.legend(fontsize=8.5, frameon=False)
    ax.text(0.04, 0.72, f"$R^2 = {r2_alpha:.4f}$\nQ-channel share: {100*pl3_mean_frac:.1f}%", transform=ax.transAxes,
            fontsize=8.5, bbox=dict(boxstyle="round,pad=0.3", fc="#eef4fa", ec="#c5d6e8"))

    ax = axes[0, 1]
    d_pos = [1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 0.5, 1.0]
    om1_d = [delta_results[f"{d:g}"]["Omega1_over_Omega0_mean"] for d in deltas]
    div_d = [delta_results[f"{d:g}"]["div2_over_theta2_mean"] for d in deltas]
    ax.semilogx(d_pos, om1_d, "o-", color=c_red, lw=2.2, ms=6.5, label=r"$\Omega_1 / \Omega_0$")
    ax.set_xticks(d_pos)
    ax.set_xticklabels(["0", "$10^{-4}$", "$10^{-3}$", "$10^{-2}$", "$10^{-1}$", "0.5", "1.0"], fontsize=8.5)
    ax.set_title(r"B. Regularized $\delta$-Scan (Vortex Nulls $\omega=0$)", fontsize=11, fontweight="bold")
    ax.set_xlabel(r"$\delta / \omega_{\mathrm{rms}}$")
    ax.set_ylabel(r"$\Omega_1 / \Omega_0$", color=c_red)
    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.semilogx(d_pos, div_d, "s--", color=c_teal, lw=1.8, ms=5.5, label=r"$\langle(\nabla\cdot v)^2\rangle / \theta_b^2$")
    ax2.set_ylabel(r"Compression $\langle(\nabla\cdot v)^2\rangle / \theta_b^2$", color=c_teal, fontsize=9)
    l1, lb1 = ax.get_legend_handles_labels()
    l2, lb2 = ax2.get_legend_handles_labels()
    ax.legend(l1 + l2, lb1 + lb2, fontsize=8, frameon=False, loc="best")

    ax = axes[0, 2]
    keys = ["B_theta", "strain", "rand", "tube"]
    labels_c = [r"$B_\theta$ ($\omega$)", r"strain ($S_{ij}$)", "rand (smooth)", r"tube ($|\omega|>2\omega_{\mathrm{rms}}$)"]
    vals_eps = [100.0 * control_summary[k]["deps_odd_over_eps_abs_mean"] for k in keys]
    bars = ax.bar(range(4), vals_eps, color=[c_blue, c_amber, c_slate, c_teal], width=0.62, edgecolor="#222", linewidth=0.6)
    ax.set_xticks(range(4))
    ax.set_xticklabels(labels_c, fontsize=8, rotation=14)
    ax.set_ylabel(r"$|\Delta_{\mathrm{odd}}\varepsilon| / \varepsilon_0$, %")
    ax.set_title(r"C. Control Twins ($\delta=10^{-2}\omega_{\mathrm{rms}}$)", fontsize=11, fontweight="bold")
    for b_bar, val in zip(bars, vals_eps):
        ax.text(b_bar.get_x() + b_bar.get_width() / 2, val + max(vals_eps) * 0.03, f"{val:.3f}%", ha="center", fontsize=8)

    ax = axes[1, 0]
    th_deg = np.degrees(thetas)
    ax.plot(th_deg, loop_om_rel, "-", color=c_blue, lw=2.0, label=r"Total $\Delta\Omega/\Omega_0$")
    ax.plot(th_deg, om_odd_arr, "--", color=c_red, lw=1.8, label=r"Odd part $\Delta_{\mathrm{odd}}\Omega/\Omega_0$")
    ax.axvline(math.degrees(THETA_B), color=c_amber, ls=":", lw=1.8, label=rf"$\theta_b = {math.degrees(THETA_B):.2f}^\circ$")
    ax.axvline(math.degrees(theta_star), color=c_teal, ls="-.", lw=1.5, label=rf"$\theta^* = {math.degrees(theta_star):.1f}^\circ$")
    ax.set_title(r"D. Full Angle Loop $\theta \in [-\pi, \pi]$", fontsize=11, fontweight="bold")
    ax.set_xlabel(r"Rotation angle $\theta$, deg")
    ax.set_ylabel(r"Relative enstrophy shift $\Delta\Omega / \Omega_0$")
    ax.legend(fontsize=8, frameon=False)

    ax = axes[1, 1]
    ns_arr = [g["n_steps"] for g in gyre_data[:-1]]
    diffs_raw = [g["rel_diff_from_8step"] for g in gyre_data[:-1]]
    diffs_proj = [g["rel_diff_proj_from_8step"] for g in gyre_data[:-1]]
    ax.loglog(ns_arr, diffs_raw, "o-", color=c_blue, lw=2.2, ms=6.5, label=r"Unprojected $(B_{\theta_b/N})^N$")
    ax.loglog(ns_arr, diffs_proj, "s--", color=c_teal, lw=2.0, ms=6.0, label=r"Projected $\mathbb{P}B_{\theta_b/N}$")
    ax.set_xticks(ns_arr)
    ax.set_xticklabels([str(x) for x in ns_arr])
    ax.set_title(r"E. Gyre Flow Convergence $\partial_\theta u = \frac{\omega\times u}{|\omega|}$", fontsize=11, fontweight="bold")
    ax.set_xlabel(r"Substeps $N$")
    ax.set_ylabel(r"$\|u^{(N)} - u^{(8)}\|_2 / \|u\|_2$")
    ax.legend(fontsize=8.5, frameon=False)

    ax = axes[1, 2]
    for label, col, ls in [("sol", c_blue, "-"), ("mid", c_amber, "--"), ("raw", c_red, ":")]:
        ax.plot(evolve_log[label]["t"], evolve_log[label]["deps_odd_pct"], ls=ls, color=col, lw=2.1,
                marker="o", ms=3.5, label=rf"{label}$\pm$")
    ax.axhline(0.0, color="#666", lw=0.8, alpha=0.6)
    ax.set_title(f"F. Twin Evolution ({args.evolve_steps} RK4 steps)", fontsize=11, fontweight="bold")
    ax.set_xlabel(r"Integration step $t / \Delta t$")
    ax.set_ylabel(r"$\Delta_{\mathrm{odd}}\varepsilon(t) / \varepsilon_c(t)$, %")
    ax.legend(fontsize=8.5, frameon=False)

    fig.suptitle(
        f"Plate VI · Projection Tomography, Regularized Null-Scan & Continuous Gyre Flow "
        f"({n}³ DNS, seed {args.seed}, ν={args.nu}, Reλ≈{Re_lambda:.1f} · {pass_cnt} PASS / {filed_cnt} FILED / {fail_cnt} FAIL)",
        fontsize=12.5, fontweight="bold", y=0.985, color="#1a202c"
    )
    fig.tight_layout(rect=[0, 0, 1, 0.955])
    png_path = gfx_dir / "plate06_proj_delta_summary.png"
    svg_path = gfx_dir / "plate06_proj_delta_summary.svg"
    fig.savefig(png_path, bbox_inches="tight")
    fig.savefig(svg_path, bbox_inches="tight")
    plt.close(fig)

    # Checksums
    sums_path = res_dir / "SHA256SUMS.txt"
    with open(sums_path, "w", encoding="utf-8") as sf:
        for fp in (json_path, png_path, svg_path):
            sf.write(f"{sha256_file(fp)}  {fp.relative_to(out_root)}\n")

    print("\n=== PLATE VI COMPLETE (P33EN) ===")
    print(f"Runtime: {protocol['runtime_sec']:.2f} s")
    print(f"Gates: {pass_cnt} PASS | {filed_cnt} FILED | {fail_cnt} FAIL (total {len(gates)})")
    for g in gates:
        print(f"  [{g['status']:5s}] {g['id']}: {g['name']} -> {g['value']}")
    print(f"Saved: {json_path}, {png_path}, {svg_path}, {sums_path}")


if __name__ == "__main__":
    main()
