#!/usr/bin/env python3
"""
Plate VII — Band-Pass LES Brake, Taylor-Green Peak Taming, Reynolds Scaling,
Strain-Vorticity Alignment Geometry & Non-Abelian Holonomy Loop (P34EN)

Repository target: docs/EN/P34EN/code/protocolith_plate07_creative_atlas.py
Standalone 3D pseudo-spectral suite extending Plate VI (P33EN).
"""

import hashlib
import json
import math
import time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

B_CONST = 1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0))
THETA_B = math.asin(B_CONST)
SEED = 424242


class SpectralGrid3D:
    def __init__(self, n: int):
        self.n = n
        kx = np.fft.fftfreq(n, d=1.0 / n)
        ky = np.fft.fftfreq(n, d=1.0 / n)
        kz = np.fft.rfftfreq(n, d=1.0 / n)
        self.kx, self.ky, self.kz = np.meshgrid(kx, ky, kz, indexing="ij")
        self.k2 = self.kx**2 + self.ky**2 + self.kz**2
        self.k_mag = np.sqrt(self.k2)
        self.k2_inv = np.zeros_like(self.k2)
        nz = self.k2 > 0
        self.k2_inv[nz] = 1.0 / self.k2[nz]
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

    def leray(self, uh: np.ndarray) -> np.ndarray:
        kd = self.kx * uh[0] + self.ky * uh[1] + self.kz * uh[2]
        out = uh.copy()
        out[0] -= self.kx * kd * self.k2_inv
        out[1] -= self.ky * kd * self.k2_inv
        out[2] -= self.kz * kd * self.k2_inv
        out[:, 0, 0, 0] = 0.0
        return out

    def decompose_PQ(self, u: np.ndarray):
        uh = self.fft(u)
        uh_p = self.leray(uh)
        return self.ifft(uh_p), self.ifft(uh - uh_p)

    def curl(self, u: np.ndarray) -> np.ndarray:
        uh = self.fft(u)
        wh = np.empty_like(uh)
        wh[0] = 1j * (self.ky * uh[2] - self.kz * uh[1])
        wh[1] = 1j * (self.kz * uh[0] - self.kx * uh[2])
        wh[2] = 1j * (self.kx * uh[1] - self.ky * uh[0])
        return self.ifft(wh)

    def strain_tensor(self, u: np.ndarray) -> np.ndarray:
        uh = self.fft(u)
        ks = (self.kx, self.ky, self.kz)
        G = np.empty((3, 3, self.n, self.n, self.n), dtype=np.float64)
        for i in range(3):
            for j in range(3):
                G[i, j] = self.ifft_scalar(1j * ks[j] * uh[i])
        return 0.5 * (G + np.swapaxes(G, 0, 1))

    def rhs_hat(self, uh: np.ndarray, force_hat, nu: float) -> np.ndarray:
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
        nlh = self.leray(self.fft(nl) * self.dealias)
        if force_hat is not None:
            nlh += force_hat
        return nlh - nu * self.k2 * uh

    def rk4(self, uh: np.ndarray, dt: float, force_hat, nu: float) -> np.ndarray:
        k1 = self.rhs_hat(uh, force_hat, nu)
        k2 = self.rhs_hat(uh + 0.5 * dt * k1, force_hat, nu)
        k3 = self.rhs_hat(uh + 0.5 * dt * k2, force_hat, nu)
        k4 = self.rhs_hat(uh + dt * k3, force_hat, nu)
        return uh + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


def apply_B(grid: SpectralGrid3D, u: np.ndarray, theta: float) -> np.ndarray:
    w = grid.curl(u)
    wm = np.sqrt(w[0]**2 + w[1]**2 + w[2]**2)
    safe = np.where(wm > 1e-30, wm, 1.0)
    axis = np.where(wm > 1e-30, w / safe, 0.0)
    dot = u[0] * axis[0] + u[1] * axis[1] + u[2] * axis[2]
    u_par = axis * dot
    u_perp = u - u_par
    cross = np.empty_like(u)
    cross[0] = axis[1] * u_perp[2] - axis[2] * u_perp[1]
    cross[1] = axis[2] * u_perp[0] - axis[0] * u_perp[2]
    cross[2] = axis[0] * u_perp[1] - axis[1] * u_perp[0]
    th = np.where(wm > 1e-30, theta, 0.0)
    return u_perp * np.cos(th) + cross * np.sin(th) + u_par


def apply_bandpass_B(grid: SpectralGrid3D, u: np.ndarray, theta: float, k_cut: float) -> np.ndarray:
    """Applies B_theta ONLY to high-wavenumber modes k > k_cut, leaving large eddies untouched."""
    uh = grid.fft(u)
    lo_mask = (grid.k_mag <= k_cut)
    u_lo = grid.ifft(uh * lo_mask)
    u_hi = grid.ifft(uh * (~lo_mask))
    u_hi_rot = apply_B(grid, u_hi, theta)
    # Keep rotated high-k modes solenoidal and restricted to k > k_cut
    uh_hi_new = grid.leray(grid.fft(u_hi_rot)) * (~lo_mask) * grid.dealias
    return u_lo + grid.ifft(uh_hi_new)


def energy_and_enstrophy(grid: SpectralGrid3D, u: np.ndarray):
    w = grid.curl(u)
    E = 0.5 * float(np.mean(u[0]**2 + u[1]**2 + u[2]**2))
    Om = 0.5 * float(np.mean(w[0]**2 + w[1]**2 + w[2]**2))
    w_inf = float(np.max(np.sqrt(w[0]**2 + w[1]**2 + w[2]**2)))
    return E, Om, w_inf


def germano_F(grid: SpectralGrid3D, u: np.ndarray) -> float:
    S = grid.strain_tensor(u)
    F = 0.0
    for i in range(3):
        for j in range(3):
            F += float(np.mean(u[i] * u[j] * S[i, j]))
    return F


def make_forcing(grid: SpectralGrid3D) -> np.ndarray:
    n = grid.n
    x = np.linspace(0, 2 * math.pi, n, endpoint=False)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    f = np.zeros((3, n, n, n), dtype=np.float64)
    f[0] = 0.12 * np.sin(Y) * np.cos(Z) + 0.06 * np.sin(2 * Z)
    f[1] = 0.12 * np.sin(Z) * np.cos(X) + 0.06 * np.cos(2 * X)
    f[2] = 0.12 * np.sin(X) * np.cos(Y) + 0.06 * np.sin(2 * Y)
    return grid.leray(grid.fft(f)) * grid.dealias


def make_turbulent_state(n: int, nu: float, seed: int, steps: int = 180, dt: float = 0.015):
    rng = np.random.default_rng(seed)
    grid = SpectralGrid3D(n)
    x = np.linspace(0, 2 * math.pi, n, endpoint=False)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    u0 = np.zeros((3, n, n, n), dtype=np.float64)
    u0[0] = np.sin(X) * np.cos(Y) * np.cos(Z)
    u0[1] = -np.cos(X) * np.sin(Y) * np.cos(Z)
    pert = rng.normal(0, 0.25, size=u0.shape)
    u0 += grid.ifft(grid.leray(grid.fft(pert)) * grid.dealias)
    uh = grid.leray(grid.fft(u0))
    fh = make_forcing(grid)
    for _ in range(steps):
        uh = grid.rk4(uh, dt, fh, nu)
    return grid, grid.ifft(uh), fh


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def alignment_pdfs(grid: SpectralGrid3D, u: np.ndarray, bins: int = 20):
    """Computes PDFs of |w_hat . e_i| for principal eigenvectors e1 >= e2 >= e3 of S_ij."""
    w = grid.curl(u)
    wm = np.sqrt(w[0]**2 + w[1]**2 + w[2]**2)
    mask = wm > 0.2 * float(np.sqrt(np.mean(wm**2)))
    wn = np.moveaxis(w / np.where(wm > 1e-30, wm, 1.0), 0, -1)[mask]  # (M, 3)

    S = grid.strain_tensor(u)
    Sm = np.moveaxis(S, (0, 1), (-2, -1))[mask]  # (M, 3, 3)
    _, evecs = np.linalg.eigh(Sm)  # ascending: 0=compressive e3, 1=interm e2, 2=extensional e1

    c_e3 = np.abs(np.sum(wn * evecs[:, :, 0], axis=1))
    c_e2 = np.abs(np.sum(wn * evecs[:, :, 1], axis=1))
    c_e1 = np.abs(np.sum(wn * evecs[:, :, 2], axis=1))
    edges = np.linspace(0.0, 1.0, bins + 1)
    centers = 0.5 * (edges[:-1] + edges[1:])
    return {
        "centers": centers.tolist(),
        "e1": np.histogram(c_e1, bins=edges, density=True)[0].tolist(),
        "e2": np.histogram(c_e2, bins=edges, density=True)[0].tolist(),
        "e3": np.histogram(c_e3, bins=edges, density=True)[0].tolist(),
        "mean_abs_cos": {
            "e1": float(np.mean(c_e1)),
            "e2": float(np.mean(c_e2)),
            "e3": float(np.mean(c_e3)),
        },
    }


def main():
    t0 = time.time()
    out_root = Path("artifacts/file_generation/ttl=63d/intermediate/P34EN")
    res_dir = out_root / "results"
    gfx_dir = out_root / "graphics"
    res_dir.mkdir(parents=True, exist_ok=True)
    gfx_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Experiment A: Band-Pass High-k LES Brake (32^3)
    # ------------------------------------------------------------------
    print("[1/5] Experiment A: Band-pass LES brake (k > k_c)...")
    grid32, u_turb, fh32 = make_turbulent_state(32, nu=0.0035, seed=SEED, steps=200, dt=0.015)
    E0, Om0, _ = energy_and_enstrophy(grid32, u_turb)
    k_cuts = [1.5, 3.0, 5.0, 7.0, 9.0]
    bandpass_res = []
    for kc in k_cuts:
        up = apply_bandpass_B(grid32, u_turb, +THETA_B, kc)
        um = apply_bandpass_B(grid32, u_turb, -THETA_B, kc)
        Ep, Omp, _ = energy_and_enstrophy(grid32, up)
        Em, Omm, _ = energy_and_enstrophy(grid32, um)
        deps_odd_pct = 100.0 * (0.5 * (Omp - Omm)) / Om0
        dE_pct = 100.0 * (0.5 * (Ep + Em) - E0) / E0
        bandpass_res.append({
            "k_cut": kc,
            "deps_odd_pct": float(deps_odd_pct),
            "dE_even_pct": float(dE_pct),
            "Om_plus_over_Om0": float(Omp / Om0),
            "Om_minus_over_Om0": float(Omm / Om0),
        })

    # Also test chronic band-pass kicking (every 5 steps, k_c=4.0, theta=theta_b/2) vs control
    uh_ctrl = grid32.fft(u_turb)
    uh_les = grid32.fft(u_turb)
    les_log = {"t": [], "E_ratio": [], "Om_ratio": []}
    for step in range(121):
        if step % 10 == 0:
            uc, ul = grid32.ifft(uh_ctrl), grid32.ifft(uh_les)
            Ec, Omc, _ = energy_and_enstrophy(grid32, uc)
            El, Oml, _ = energy_and_enstrophy(grid32, ul)
            les_log["t"].append(step)
            les_log["E_ratio"].append(El / Ec)
            les_log["Om_ratio"].append(Oml / Omc)
        if step < 120:
            uh_ctrl = grid32.rk4(uh_ctrl, 0.015, fh32, 0.0035)
            uh_les = grid32.rk4(uh_les, 0.015, fh32, 0.0035)
            if (step + 1) % 5 == 0:
                u_tmp = apply_bandpass_B(grid32, grid32.ifft(uh_les), +0.5 * THETA_B, k_cut=4.0)
                uh_les = grid32.leray(grid32.fft(u_tmp)) * grid32.dealias

    # ------------------------------------------------------------------
    # Experiment B: Taylor-Green Vortex Peak Enstrophy Taming (32^3, nu=0.002)
    # ------------------------------------------------------------------
    print("[2/5] Experiment B: Taylor-Green vortex peak enstrophy stress test...")
    x = np.linspace(0, 2 * math.pi, 32, endpoint=False)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    u_tg = np.zeros((3, 32, 32, 32), dtype=np.float64)
    u_tg[0] = np.sin(X) * np.cos(Y) * np.cos(Z)
    u_tg[1] = -np.cos(X) * np.sin(Y) * np.cos(Z)
    nu_tg = 0.002
    dt_tg = 0.025
    n_tg = 280  # t_end = 7.0 (covers peak stretching well)

    tg_modes = {
        "ctrl": grid32.fft(u_tg),
        "kick_p_t3": grid32.fft(u_tg),
        "kick_m_t3": grid32.fft(u_tg),
        "adaptive": grid32.fft(u_tg),
    }
    tg_log = {k: {"t": [], "Omega": [], "w_inf": []} for k in tg_modes}
    prev_om_adapt = None
    adapt_kicks = 0
    for step in range(n_tg + 1):
        t_cur = step * dt_tg
        if step % 8 == 0:
            for k, uh in tg_modes.items():
                _, Om, w_inf = energy_and_enstrophy(grid32, grid32.ifft(uh))
                tg_log[k]["t"].append(round(t_cur, 3))
                tg_log[k]["Omega"].append(Om)
                tg_log[k]["w_inf"].append(w_inf)
        if step < n_tg:
            for k in list(tg_modes.keys()):
                tg_modes[k] = grid32.rk4(tg_modes[k], dt_tg, None, nu_tg)
            # Mid-flight surgical kicks at t = 3.0 (step 120)
            if step == 119:
                u_p = apply_B(grid32, grid32.ifft(tg_modes["kick_p_t3"]), +THETA_B)
                u_m = apply_B(grid32, grid32.ifft(tg_modes["kick_m_t3"]), -THETA_B)
                tg_modes["kick_p_t3"] = grid32.leray(grid32.fft(u_p)) * grid32.dealias
                tg_modes["kick_m_t3"] = grid32.leray(grid32.fft(u_m)) * grid32.dealias
            # Adaptive brake: kicks +theta_b/4 every 10 steps ONLY while dOmega/dt > 0
            if (step + 1) % 10 == 0:
                u_a = grid32.ifft(tg_modes["adaptive"])
                _, om_a, _ = energy_and_enstrophy(grid32, u_a)
                if prev_om_adapt is not None and om_a > prev_om_adapt:
                    u_a = apply_B(grid32, u_a, +0.25 * THETA_B)
                    tg_modes["adaptive"] = grid32.leray(grid32.fft(u_a)) * grid32.dealias
                    adapt_kicks += 1
                prev_om_adapt = om_a

    tg_peaks = {k: {"Omega_peak": float(max(v["Omega"])), "w_inf_peak": float(max(v["w_inf"]))}
                for k, v in tg_log.items()}

    # ------------------------------------------------------------------
    # Experiment C: Resolution & Reynolds Number Scaling (16^3 -> 24^3 -> 32^3 -> 48^3)
    # ------------------------------------------------------------------
    print("[3/5] Experiment C: Reynolds / resolution scaling (16^3, 24^3, 32^3, 48^3)...")
    scaling_cfg = [
        (16, 0.012, 140),
        (24, 0.006, 160),
        (32, 0.0035, 180),
        (48, 0.0020, 140),
    ]
    scaling_res = []
    for nn, nu_s, sp_steps in scaling_cfg:
        gs, us, _ = make_turbulent_state(nn, nu=nu_s, seed=SEED, steps=sp_steps, dt=0.015)
        Es, Oms, _ = energy_and_enstrophy(gs, us)
        eps_s = 2.0 * nu_s * Oms
        u_rms = math.sqrt(2.0 * Es / 3.0)
        lam = math.sqrt(15.0 * nu_s * u_rms**2 / max(eps_s, 1e-12))
        Re_l = u_rms * lam / nu_s

        vp = apply_B(gs, us, +THETA_B)
        vm = apply_B(gs, us, -THETA_B)
        vp_p, _ = gs.decompose_PQ(vp)
        vm_p, _ = gs.decompose_PQ(vm)

        _, Omp, _ = energy_and_enstrophy(gs, vp)
        _, Omm, _ = energy_and_enstrophy(gs, vm)
        om1_om0 = ((Omp - Omm) / (2.0 * THETA_B)) / Oms
        deps_odd_pct = 100.0 * (0.5 * (Omp - Omm)) / Oms

        dF_raw = abs(0.5 * (germano_F(gs, vp) - germano_F(gs, vm)))
        dF_sol = abs(0.5 * (germano_F(gs, vp_p) - germano_F(gs, vm_p)))
        q_share = (dF_raw - dF_sol) / max(dF_raw, 1e-30)

        scaling_res.append({
            "grid": nn,
            "nu": nu_s,
            "Re_lambda": round(Re_l, 2),
            "Omega1_over_Omega0": float(om1_om0),
            "deps_odd_pct": float(deps_odd_pct),
            "q_share_germano": float(q_share),
        })
        print(f"      N={nn:2d}, Re_lambda={Re_l:5.1f} | Om1/Om0={om1_om0:+.4f}, deps={deps_odd_pct:+.3f}%, Q-share={100*q_share:.2f}%")

    # Power-law fit |Omega1/Omega0| ~ Re_lambda^alpha
    log_re = np.log([r["Re_lambda"] for r in scaling_res])
    log_om = np.log([abs(r["Omega1_over_Omega0"]) for r in scaling_res])
    slope_re, intercept_re = np.polyfit(log_re, log_om, 1)

    # ------------------------------------------------------------------
    # Experiment D: Strain-Vorticity Alignment Geometry (Ashurst PDF)
    # ------------------------------------------------------------------
    print("[4/5] Experiment D: Strain-vorticity alignment PDFs...")
    u_bp = apply_B(grid32, u_turb, +THETA_B)
    u_bm = apply_B(grid32, u_turb, -THETA_B)
    align_ctrl = alignment_pdfs(grid32, u_turb, bins=18)
    align_p = alignment_pdfs(grid32, u_bp, bins=18)
    align_m = alignment_pdfs(grid32, u_bm, bins=18)

    # ------------------------------------------------------------------
    # Experiment E: Non-Abelian Holonomy Loop (B_{-theta} o B_{+theta} - I)
    # ------------------------------------------------------------------
    print("[5/5] Experiment E: Non-Abelian holonomy loop irreversibility...")
    hol_thetas = [0.005, 0.01, 0.02, 0.04, THETA_B, 0.1, 0.2, 0.4]
    u_norm = float(np.sqrt(np.mean(u_turb**2)))
    hol_res = []
    for th in hol_thetas:
        fwd = apply_B(grid32, u_turb, +th)
        back = apply_B(grid32, fwd, -th)
        err = float(np.sqrt(np.mean((back - u_turb)**2))) / u_norm
        # 4-corner commutator loop: P B_{-th} P B_{+th} vs unprojected
        fwd_p, _ = grid32.decompose_PQ(fwd)
        back_p, _ = grid32.decompose_PQ(apply_B(grid32, fwd_p, -th))
        err_p = float(np.sqrt(np.mean((back_p - u_turb)**2))) / u_norm
        hol_res.append({"theta": float(th), "holonomy_err": err, "holonomy_err_proj": err_p})

    slope_hol, _ = np.polyfit(np.log(hol_thetas), np.log([r["holonomy_err"] for r in hol_res]), 1)

    # ------------------------------------------------------------------
    # Save JSON Protocol
    # ------------------------------------------------------------------
    protocol = {
        "protocol_id": "creative-atlas-p34en.protocol.json",
        "plate": "VII — Band-Pass LES Brake, Taylor-Green Peak Taming, Re_lambda Scaling, Alignment & Holonomy",
        "upstream_folder": "docs/EN/P34EN/",
        "timestamp_utc": "2026-12-18",
        "constants": {"b": B_CONST, "theta_b_rad": THETA_B, "theta_b_deg": math.degrees(THETA_B)},
        "exp_A_bandpass_les": bandpass_res,
        "exp_A_chronic_les_120": les_log,
        "exp_B_taylor_green": {"peaks": tg_peaks, "adaptive_kicks": adapt_kicks, "log": tg_log},
        "exp_C_reynolds_scaling": {
            "runs": scaling_res,
            "power_law_exponent_alpha": float(slope_re),
        },
        "exp_D_alignment_pdfs": {
            "ctrl": align_ctrl,
            "B_plus": align_p,
            "B_minus": align_m,
        },
        "exp_E_holonomy_loop": {
            "data": hol_res,
            "power_law_slope": float(slope_hol),
        },
        "runtime_sec": round(time.time() - t0, 2),
    }

    json_path = res_dir / "creative-atlas-p34en.protocol.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(protocol, f, indent=2, ensure_ascii=False)

    # ------------------------------------------------------------------
    # 6-Panel Creative Atlas Visualization (PNG + SVG)
    # ------------------------------------------------------------------
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "axes.edgecolor": "#444",
    })
    fig, axes = plt.subplots(2, 3, figsize=(16.0, 9.4), dpi=160)
    fig.patch.set_facecolor("#fbfbfd")
    c_blue, c_red, c_teal, c_amber, c_slate = "#1f4e79", "#c0392b", "#16807b", "#d97706", "#5c6b7a"

    # A1: Band-pass k_cut sweep
    ax = axes[0, 0]
    kcs = [r["k_cut"] for r in bandpass_res]
    deps_bp = [r["deps_odd_pct"] for r in bandpass_res]
    ax.bar([str(k) for k in kcs], deps_bp, color=c_teal, width=0.58, edgecolor="#222", lw=0.6)
    ax.axhline(0, color="#555", lw=0.8)
    ax.set_title(r"A. Band-Pass LES Brake ($k > k_c$)", fontsize=11, fontweight="bold")
    ax.set_xlabel(r"Cutoff wavenumber $k_c$")
    ax.set_ylabel(r"$\Delta_{\mathrm{odd}}\varepsilon / \varepsilon_0$, %")
    for idx_b, val in enumerate(deps_bp):
        va = "top" if val < 0 else "bottom"
        off = -0.04 if val < 0 else 0.04
        ax.text(idx_b, val + off, f"{val:+.2f}%", ha="center", va=va, fontsize=8)

    # A2: Chronic LES 120 steps
    ax = axes[0, 1]
    ax.plot(les_log["t"], [100 * (v - 1) for v in les_log["E_ratio"]], "o-", color=c_blue, lw=2.1, ms=4, label=r"Energy $\Delta E / E_c$ (%)")
    ax.plot(les_log["t"], [100 * (v - 1) for v in les_log["Om_ratio"]], "s--", color=c_red, lw=2.0, ms=4, label=r"Enstrophy $\Delta \Omega / \Omega_c$ (%)")
    ax.axhline(0, color="#666", lw=0.8)
    ax.set_title(r"B. Chronic High-$k$ Gyre Kick ($k_c=4$, every 5 steps)", fontsize=11, fontweight="bold")
    ax.set_xlabel(r"Step $t/\Delta t$")
    ax.set_ylabel("Change vs unperturbed DNS, %")
    ax.legend(fontsize=8.5, frameon=False)

    # B: Taylor-Green peak enstrophy taming
    ax = axes[0, 2]
    ax.plot(tg_log["ctrl"]["t"], tg_log["ctrl"]["Omega"], "-", color=c_slate, lw=2.2, label="Control (no kick)")
    ax.plot(tg_log["kick_p_t3"]["t"], tg_log["kick_p_t3"]["Omega"], "--", color=c_blue, lw=1.9, label=r"Kick $+\theta_b$ at $t=3$")
    ax.plot(tg_log["kick_m_t3"]["t"], tg_log["kick_m_t3"]["Omega"], ":", color=c_red, lw=1.9, label=r"Kick $-\theta_b$ at $t=3$")
    ax.plot(tg_log["adaptive"]["t"], tg_log["adaptive"]["Omega"], "-.", color=c_teal, lw=2.0, label=f"Adaptive brake ({adapt_kicks} kicks)")
    ax.axvline(3.0, color=c_amber, ls=":", lw=1.2, alpha=0.8)
    ax.set_title(r"C. Taylor–Green Peak Enstrophy ($\nu=0.002$)", fontsize=11, fontweight="bold")
    ax.set_xlabel("Time $t$")
    ax.set_ylabel(r"Enstrophy $\Omega(t)$")
    ax.legend(fontsize=8, frameon=False)

    # C: Reynolds scaling
    ax = axes[1, 0]
    res_l = [r["Re_lambda"] for r in scaling_res]
    om1_abs = [abs(r["Omega1_over_Omega0"]) for r in scaling_res]
    q_sh = [100 * r["q_share_germano"] for r in scaling_res]
    ax.loglog(res_l, om1_abs, "o-", color=c_blue, lw=2.2, ms=7, label=rf"$|\Omega_1/\Omega_0| \propto Re_\lambda^{{{slope_re:+.2f}}}$")
    for r in scaling_res:
        ax.annotate(f"{r['grid']}³", (r["Re_lambda"], abs(r["Omega1_over_Omega0"])),
                    textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5)
    ax.set_title(r"D. Reynolds Scaling ($16^3 \to 48^3$)", fontsize=11, fontweight="bold")
    ax.set_xlabel(r"$Re_\lambda$")
    ax.set_ylabel(r"$|\Omega_1 / \Omega_0|$")
    ax.legend(fontsize=8.5, frameon=False)
    ax.text(0.05, 0.12, "Q-share Germano:\n" + ", ".join(f"{r['grid']}³:{100*r['q_share_germano']:.1f}%" for r in scaling_res),
            transform=ax.transAxes, fontsize=7.8, bbox=dict(boxstyle="round,pad=0.3", fc="#eef4fa", ec="#c5d6e8"))

    # D: Ashurst Alignment PDF
    ax = axes[1, 1]
    ctr = align_ctrl["centers"]
    ax.plot(ctr, align_ctrl["e2"], "-", color=c_slate, lw=2.2, label=r"Control $|\hat{\omega}\cdot\hat{e}_2|$")
    ax.plot(ctr, align_p["e2"], "--", color=c_blue, lw=1.9, label=r"$B_{+\theta_b}$ $|\hat{\omega}\cdot\hat{e}_2|$")
    ax.plot(ctr, align_m["e2"], ":", color=c_red, lw=1.9, label=r"$B_{-\theta_b}$ $|\hat{\omega}\cdot\hat{e}_2|$")
    ax.plot(ctr, align_ctrl["e3"], "-.", color=c_amber, lw=1.6, alpha=0.85, label=r"Control $|\hat{\omega}\cdot\hat{e}_3|$ (comp.)")
    ax.set_title(r"E. Vortex-Stretching Alignment PDF ($S_{ij}$)", fontsize=11, fontweight="bold")
    ax.set_xlabel(r"$|\hat{\omega} \cdot \hat{e}_i|$")
    ax.set_ylabel("PDF")
    ax.legend(fontsize=8, frameon=False)

    # E: Non-Abelian Holonomy Loop
    ax = axes[1, 2]
    ths = [r["theta"] for r in hol_res]
    errs = [r["holonomy_err"] for r in hol_res]
    errs_p = [r["holonomy_err_proj"] for r in hol_res]
    ax.loglog(ths, errs, "o-", color=c_blue, lw=2.2, ms=6.5, label=rf"$B_{{ -\theta }} B_{{ +\theta }} - I$ (slope={slope_hol:.2f})")
    ax.loglog(ths, errs_p, "s--", color=c_teal, lw=1.9, ms=5.5, label=r"Projected $\mathbb{P}B_{-\theta}\mathbb{P}B_{+\theta} - I$")
    ax.axvline(THETA_B, color=c_amber, ls=":", lw=1.6, label=rf"$\theta_b = {THETA_B:.4f}$ rad")
    ax.set_title(r"F. Non-Abelian Holonomy Irreversibility", fontsize=11, fontweight="bold")
    ax.set_xlabel(r"Angle $\theta$, rad")
    ax.set_ylabel(r"Loop error $\|u' - u\|_2 / \|u\|_2$")
    ax.legend(fontsize=8, frameon=False)

    fig.suptitle(
        f"Plate VII · Creative Atlas: Band-Pass LES, Taylor–Green Taming, Reλ Scaling, Alignment & Holonomy (P34EN · {protocol['runtime_sec']:.1f}s)",
        fontsize=12.5, fontweight="bold", y=0.985, color="#1a202c"
    )
    fig.tight_layout(rect=[0, 0, 1, 0.955])
    png_path = gfx_dir / "plate07_creative_atlas_summary.png"
    svg_path = gfx_dir / "plate07_creative_atlas_summary.svg"
    fig.savefig(png_path, bbox_inches="tight")
    fig.savefig(svg_path, bbox_inches="tight")
    plt.close(fig)

    sums_path = res_dir / "SHA256SUMS.txt"
    with open(sums_path, "w", encoding="utf-8") as sf:
        for fp in (json_path, png_path, svg_path):
            sf.write(f"{sha256_file(fp)}  {fp.relative_to(out_root)}\n")

    print("\n=== PLATE VII COMPLETE (P34EN) ===")
    print(f"Runtime: {protocol['runtime_sec']:.2f} s")
    print(f"Band-pass deps_odd_pct: {[round(r['deps_odd_pct'], 3) for r in bandpass_res]}")
    print(f"Chronic LES t=120: E_ratio={les_log['E_ratio'][-1]:.5f}, Om_ratio={les_log['Om_ratio'][-1]:.5f}")
    print(f"Taylor-Green peaks: {tg_peaks}")
    print(f"Re_lambda scaling exponent alpha: {slope_re:+.3f}")
    print(f"Alignment mean |w.e2|: ctrl={align_ctrl['mean_abs_cos']['e2']:.4f}, B+={align_p['mean_abs_cos']['e2']:.4f}, B-={align_m['mean_abs_cos']['e2']:.4f}")
    print(f"Holonomy loop slope: {slope_hol:.3f}")


if __name__ == "__main__":
    main()
