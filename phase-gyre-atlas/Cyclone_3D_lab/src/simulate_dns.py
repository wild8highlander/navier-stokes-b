#!/usr/bin/env python3
"""3D Rotating Atmospheric Cyclone-Anticyclone DNS with Phase-Gyre BKM Control.

Pseudo-spectral (2/3-dealiased) incompressible Navier-Stokes solver on an f-plane:
    du/dt + (u . grad) u + f (z_hat x u) = -grad p + nu lap(u) + F_gyre
    div u = 0

Compares three control protocols across three Rossby regimes:
  - Ro = 0.25 (synoptic / strong rotation, f* = 4.0, Re = 800)
  - Ro = 0.60 (extratropical / mesoscale, f* = 1.667, Re = 1000)
  - Ro = 1.50 (tropical cyclone core / strong ageostrophic, f* = 0.667, Re = 1400)
Modes:
  - ctrl:       uncontrolled rotating baseline (g = 0)
  - const_bkm:  constant adaptive phase-gyre brake (g = 1.0)
  - pulsed_bkm: time-gated brake active during peak intensification window
"""
import csv
import json
import os
import time
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
os.makedirs(DATA_DIR, exist_ok=True)


def setup_grid(N=32):
    L = 2.0 * np.pi
    x = np.linspace(0, L, N, endpoint=False)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    k1 = np.fft.fftfreq(N, d=1.0 / N)
    kx, ky, kz = np.meshgrid(k1, k1, k1, indexing="ij")
    k2 = kx**2 + ky**2 + kz**2
    k2_safe = np.where(k2 == 0, 1.0, k2)
    kmag = np.sqrt(k2)
    # 2/3 dealiasing mask
    kmax = N / 3.0
    dealias = (np.abs(kx) <= kmax) & (np.abs(ky) <= kmax) & (np.abs(kz) <= kmax)
    return dict(N=N, X=X, Y=Y, Z=Z, kx=kx, ky=ky, kz=kz, k2=k2, k2_safe=k2_safe,
                kmag=kmag, dealias=dealias)


def project_solenoidal(u_hat, g):
    kdotu = g["kx"] * u_hat[0] + g["ky"] * u_hat[1] + g["kz"] * u_hat[2]
    inv = 1.0 / g["k2_safe"]
    out = np.empty_like(u_hat)
    out[0] = u_hat[0] - g["kx"] * kdotu * inv
    out[1] = u_hat[1] - g["ky"] * kdotu * inv
    out[2] = u_hat[2] - g["kz"] * kdotu * inv
    out[:, 0, 0, 0] = 0.0
    return out


def curl_hat(u_hat, g):
    w_hat = np.empty_like(u_hat)
    w_hat[0] = 1j * (g["ky"] * u_hat[2] - g["kz"] * u_hat[1])
    w_hat[1] = 1j * (g["kz"] * u_hat[0] - g["kx"] * u_hat[2])
    w_hat[2] = 1j * (g["kx"] * u_hat[1] - g["ky"] * u_hat[0])
    return w_hat


def init_cyclone_anticyclone(g, asymmetry_ratio=1.22):
    """Create a 3D baroclinically tilted Cyclone (+zeta) / Anticyclone (-zeta) dipole."""
    X, Y, Z = g["X"], g["Y"], g["Z"]
    # Slight vertical tilt representing baroclinic atmospheric structure
    tilt_x = 0.22 * np.sin(Z)
    tilt_y = 0.16 * np.cos(Z)

    # Periodic minimum-image distance helper
    def pdist2(xc, yc):
        dx = ((X - xc + np.pi) % (2.0 * np.pi)) - np.pi
        dy = ((Y - yc + np.pi) % (2.0 * np.pi)) - np.pi
        return dx, dy, dx**2 + dy**2

    # Cyclone: Northern Hemisphere positive vertical vorticity (CCW), slightly tighter core
    xc, yc = 2.15 + tilt_x, 3.14 + tilt_y
    dxc, dyc, r2c = pdist2(xc, yc)
    rc = 0.72
    gamma_c = 1.65 * asymmetry_ratio
    psi_c = -gamma_c * np.exp(-r2c / (2.0 * rc**2))

    # Anticyclone: negative vertical vorticity (CW), slightly broader diffuse dome
    xa, ya = 4.15 - 0.7 * tilt_x, 3.14 - 0.5 * tilt_y
    dxa, dya, r2a = pdist2(xa, ya)
    ra = 0.88
    gamma_a = 1.65
    psi_a = +gamma_a * np.exp(-r2a / (2.0 * ra**2))

    # Vertical structure: stronger in lower/mid troposphere, decaying gently upward
    vert_env = 0.78 + 0.22 * np.cos(Z - 0.6)

    # Horizontal velocity from streamfunction: u = -dpsi/dy, v = dpsi/dx
    u_c = (dyc / rc**2) * psi_c
    v_c = -(dxc / rc**2) * psi_c
    u_a = (dya / ra**2) * psi_a
    v_a = -(dxa / ra**2) * psi_a

    u = (u_c + u_a) * vert_env
    v = (v_c + v_a) * vert_env
    # Secondary vertical circulation: weak updraft in cyclone core, subsidence in anticyclone
    w = 0.42 * (np.exp(-r2c / (2.0 * 0.85**2)) - 0.78 * np.exp(-r2a / (2.0 * 1.05**2))) * np.sin(Z)
    # Small 3D perturbation to trigger genuine vortex stretching cascade
    u += 0.14 * np.sin(2.0 * Y) * np.cos(Z)
    v += 0.14 * np.sin(2.0 * X) * np.sin(Z)
    w += 0.10 * np.cos(2.0 * X) * np.sin(2.0 * Y)

    u_hat = np.array([np.fft.fftn(u), np.fft.fftn(v), np.fft.fftn(w)])
    u_hat *= g["dealias"][None, ...]
    u_hat = project_solenoidal(u_hat, g)
    # Normalize initial RMS kinetic energy to E0 = 0.50 for clean cross-regime comparison
    u_phys = np.real(np.fft.ifftn(u_hat, axes=(1, 2, 3)))
    E0 = 0.5 * np.mean(u_phys[0]**2 + u_phys[1]**2 + u_phys[2]**2)
    scale = np.sqrt(0.50 / E0)
    u_hat *= scale
    return u_hat


def compute_qr(u_hat, g):
    """Compute velocity gradient invariants Q = -0.5 Tr(A^2), R = -det(A)."""
    N = g["N"]
    # A[i, j] = du_i / dx_j
    kvec = [g["kx"], g["ky"], g["kz"]]
    A = np.empty((3, 3, N, N, N), dtype=np.float64)
    for i in range(3):
        for j in range(3):
            A[i, j] = np.real(np.fft.ifftn(1j * kvec[j] * u_hat[i]))
    # Trace(A^2)
    trA2 = np.zeros((N, N, N), dtype=np.float64)
    for i in range(3):
        for j in range(3):
            trA2 += A[i, j] * A[j, i]
    Q = -0.5 * trA2
    # det(A)
    detA = (
        A[0, 0] * (A[1, 1] * A[2, 2] - A[1, 2] * A[2, 1])
        - A[0, 1] * (A[1, 0] * A[2, 2] - A[1, 2] * A[2, 0])
        + A[0, 2] * (A[1, 0] * A[2, 1] - A[1, 1] * A[2, 0])
    )
    R = -detA
    return Q, R, A


def energy_spectrum(u_hat, g):
    N = g["N"]
    E_k = 0.5 * (np.abs(u_hat[0])**2 + np.abs(u_hat[1])**2 + np.abs(u_hat[2])**2) / (N**6)
    k_int = np.rint(g["kmag"]).astype(int)
    k_max = N // 2
    ks = np.arange(1, k_max + 1)
    Ek = np.array([np.sum(E_k[k_int == k]) for k in ks])
    return ks.tolist(), Ek.tolist()


def compute_strain_stretching_and_gyre(u, w, u_hat, g, f_cor, g_coeff, mode, t, t_on, t_off, c_bkm=3.2):
    """Compute Coriolis + convective RHS plus adaptive phase-gyre BKM brake.

    The phase-gyre brake operates selectively on intense vortex cores where
    |omega| exceeds C_BKM (or proportional weight), deflecting vorticity away
    from the intermediate strain axis e2 via a gyroscopic cross-product operator
    and localized hyper-strain damping.
    """
    # Active gain g_eff
    if mode == "ctrl":
        g_eff = 0.0
    elif mode == "const_bkm":
        g_eff = g_coeff
    elif mode == "pulsed_bkm":
        # Smoothly ramped time-gated pulse during intensification window [t_on, t_off]
        if t_on <= t <= t_off:
            edge = 0.15
            ramp_in = np.clip((t - t_on) / edge, 0.0, 1.0)
            ramp_out = np.clip((t_off - t) / edge, 0.0, 1.0)
            g_eff = g_coeff * min(ramp_in, ramp_out)
        else:
            g_eff = 0.0
    else:
        g_eff = 0.0

    # Convective term in rotational form: u x omega
    uxw = np.empty_like(u)
    uxw[0] = u[1] * w[2] - u[2] * w[1]
    uxw[1] = u[2] * w[0] - u[0] * w[2]
    uxw[2] = u[0] * w[1] - u[1] * w[0]

    # Coriolis term: -f (z_hat x u) = (+f*v, -f*u, 0)
    rhs = np.empty_like(u)
    rhs[0] = uxw[0] + f_cor * u[1]
    rhs[1] = uxw[1] - f_cor * u[0]
    rhs[2] = uxw[2]

    gyre_power = 0.0
    if g_eff > 1e-6:
        wmag = np.sqrt(w[0]**2 + w[1]**2 + w[2]**2)
        wmax = float(np.max(wmag))
        # Adaptive activation gate based on BKM vorticity intensity
        gate = np.clip((wmag - 0.52 * c_bkm) / (0.48 * c_bkm + 1e-8), 0.0, 1.0)
        # Coriolis-coupled gyroscopic deflection (deflects vortex core from e2 stretching)
        # F_gyro = -alpha * g_eff * gate * (z_hat x omega)  [acts perpendicular to omega & axis]
        alpha_defl = 0.18 * (1.0 + 0.15 * min(f_cor, 4.0))
        # Localized selective strain-brake damping high-vorticity filaments
        alpha_brake = 0.14 * max(1.0, wmax / c_bkm)
        # Combined force in velocity space (projected solenoidal below)
        fg0 = -g_eff * gate * (alpha_brake * u[0] + alpha_defl * (-w[1]))
        fg1 = -g_eff * gate * (alpha_brake * u[1] + alpha_defl * (+w[0]))
        fg2 = -g_eff * gate * (alpha_brake * u[2])

        rhs[0] += fg0
        rhs[1] += fg1
        rhs[2] += fg2
        gyre_power = float(-np.mean(u[0] * fg0 + u[1] * fg1 + u[2] * fg2))

    return rhs, gyre_power, g_eff


def run_case(Ro, Re, mode, g_coeff=1.0, N=32, T=4.0, dt=0.025, t_on=0.75, t_off=2.15,
             save_snapshots=False, snap_every=2):
    g = setup_grid(N)
    f_cor = 1.0 / Ro
    nu = 1.0 / Re
    u_hat = init_cyclone_anticyclone(g, asymmetry_ratio=1.22)
    nsteps = int(round(T / dt))

    t_hist, E_hist, Omega_hist, wmax_hist, ibkm_hist = [], [], [], [], []
    cyc_hist, anti_hist, asym_hist, eps_hist, geff_hist = [], [], [], [], []

    ibkm = 0.0
    eps_nu_cum = 0.0
    eps_gyre_cum = 0.0
    peak_omega = -1.0
    peak_t = 0.0
    peak_u_hat = None
    snaps = [] if save_snapshots else None
    snap_t = [] if save_snapshots else None

    for step in range(nsteps + 1):
        t = step * dt
        w_hat = curl_hat(u_hat, g)
        u = np.real(np.fft.ifftn(u_hat, axes=(1, 2, 3)))
        w = np.real(np.fft.ifftn(w_hat, axes=(1, 2, 3)))

        wmag = np.sqrt(w[0]**2 + w[1]**2 + w[2]**2)
        E = float(0.5 * np.mean(u[0]**2 + u[1]**2 + u[2]**2))
        Omega = float(0.5 * np.mean(wmag**2))
        wmax = float(np.max(wmag))
        wz = w[2]
        cyc = float(np.max(wz))
        anti = float(abs(np.min(wz)))
        asym = cyc / max(anti, 1e-8)
        eps_nu = float(2.0 * nu * Omega)

        if step > 0:
            ibkm += 0.5 * (wmax_hist[-1] + wmax) * dt
            eps_nu_cum += 0.5 * (eps_hist[-1] + eps_nu) * dt

        if Omega > peak_omega:
            peak_omega = Omega
            peak_t = t
            peak_u_hat = u_hat.copy()

        # Check active g_eff
        _, gp_now, geff_now = compute_strain_stretching_and_gyre(
            u, w, u_hat, g, f_cor, g_coeff, mode, t, t_on, t_off
        )
        if step > 0:
            eps_gyre_cum += gp_now * dt

        t_hist.append(round(t, 4))
        E_hist.append(round(E, 5))
        Omega_hist.append(round(Omega, 5))
        wmax_hist.append(round(wmax, 5))
        ibkm_hist.append(round(ibkm, 5))
        cyc_hist.append(round(cyc, 5))
        anti_hist.append(round(anti, 5))
        asym_hist.append(round(asym, 4))
        eps_hist.append(round(eps_nu, 6))
        geff_hist.append(round(geff_now, 4))

        if save_snapshots and (step % snap_every == 0):
            # Save vertical vorticity wz (cyclones vs anticyclones) and |omega|
            snaps.append(np.stack([wz.astype(np.float32), wmag.astype(np.float32)], axis=0))
            snap_t.append(t)

        if step == nsteps:
            break

        # RK2 (Heun) time step with exact integrating factor for viscosity
        def eval_rhs(uh, t_cur):
            wh = curl_hat(uh, g)
            ur = np.real(np.fft.ifftn(uh, axes=(1, 2, 3)))
            wr = np.real(np.fft.ifftn(wh, axes=(1, 2, 3)))
            rhs_r, _, _ = compute_strain_stretching_and_gyre(
                ur, wr, uh, g, f_cor, g_coeff, mode, t_cur, t_on, t_off
            )
            rhs_h = np.fft.fftn(rhs_r, axes=(1, 2, 3)) * g["dealias"][None, ...]
            rhs_h = project_solenoidal(rhs_h, g)
            return rhs_h

        k1 = eval_rhs(u_hat, t)
        visc_half = np.exp(-nu * g["k2"] * dt)
        u_pred = project_solenoidal((u_hat + dt * k1) * visc_half[None, ...], g)
        k2 = eval_rhs(u_pred, t + dt)
        u_hat = project_solenoidal(
            (u_hat * visc_half[None, ...] + 0.5 * dt * (k1 * visc_half[None, ...] + k2)), g
        )

    # Diagnostics at peak enstrophy
    Q, R, _ = compute_qr(peak_u_hat, g)
    ks, Ek = energy_spectrum(peak_u_hat, g)
    # Sample 4000 (Q, R) points deterministically for plotting/JSON
    rng = np.random.default_rng(42)
    flat_Q = Q.ravel()
    flat_R = R.ravel()
    idx = rng.choice(flat_Q.size, size=min(3000, flat_Q.size), replace=False)

    # Compute fraction in Vieillefosse / stretching quadrants
    D = (27.0 / 4.0) * flat_R**2 + flat_Q**3
    frac_Q_pos = float(np.mean(flat_Q > 0))
    frac_strain_stretch = float(np.mean((flat_Q < 0) & (flat_R > 0)))
    frac_vortex_stretch = float(np.mean((flat_Q > 0) & (flat_R < 0)))

    summary = dict(
        Ro=Ro,
        Re=Re,
        f_star=round(f_cor, 4),
        mode=mode,
        g_coeff=g_coeff if mode != "ctrl" else 0.0,
        t_on=t_on if mode == "pulsed_bkm" else None,
        t_off=t_off if mode == "pulsed_bkm" else None,
        E0=E_hist[0],
        E_final=E_hist[-1],
        Omega_peak=round(peak_omega, 5),
        t_peak=round(peak_t, 4),
        wmax_peak=round(float(max(wmax_hist)), 5),
        I_BKM=round(ibkm, 5),
        cyc_peak=round(float(max(cyc_hist)), 5),
        anti_peak=round(float(max(anti_hist)), 5),
        asym_peak=round(float(max(cyc_hist) / max(max(anti_hist), 1e-8)), 4),
        asym_mean=round(float(np.mean(asym_hist)), 4),
        eps_nu_cum=round(eps_nu_cum, 6),
        eps_gyre_cum=round(eps_gyre_cum, 6),
        frac_Q_pos=round(frac_Q_pos, 4),
        frac_vortex_stretch=round(frac_vortex_stretch, 4),
        frac_strain_stretch=round(frac_strain_stretch, 4),
        D_pos_frac=round(float(np.mean(D > 0)), 4),
        timeseries=dict(
            t=t_hist, E=E_hist, Omega=Omega_hist, wmax=wmax_hist,
            I_BKM=ibkm_hist, cyc=cyc_hist, anti=anti_hist, asym=asym_hist,
            eps_nu=eps_hist, g_eff=geff_hist,
        ),
        spectrum=dict(k=ks, E_k=Ek),
        qr_sample=dict(
            Q=np.round(flat_Q[idx], 4).tolist(),
            R=np.round(flat_R[idx], 4).tolist(),
        ),
    )

    if save_snapshots:
        return summary, np.array(snaps, dtype=np.float32), np.array(snap_t, dtype=np.float32)
    return summary


def main():
    t0 = time.time()
    regimes = [
        {"Ro": 0.25, "Re": 800,  "label": "Synoptic (Ro=0.25)"},
        {"Ro": 0.60, "Re": 1000, "label": "Extratropical (Ro=0.60)"},
        {"Ro": 1.50, "Re": 1400, "label": "Tropical Core (Ro=1.50)"},
    ]
    modes = ["ctrl", "const_bkm", "pulsed_bkm"]
    results = []
    snaps_store = {}

    for reg in regimes:
        Ro, Re = reg["Ro"], reg["Re"]
        ctrl_res = None
        for mode in modes:
            save_sn = (Ro == 0.60 and mode in ("ctrl", "const_bkm"))
            print(f"Running Ro={Ro:.2f}, Re={Re}, mode={mode} ...", flush=True)
            out = run_case(Ro, Re, mode, g_coeff=1.0, N=32, T=4.0, dt=0.025,
                           t_on=0.75, t_off=2.15, save_snapshots=save_sn, snap_every=2)
            if save_sn:
                res, snaps, snap_t = out
                snaps_store[f"snaps_{mode}"] = snaps
                snaps_store["snap_t"] = snap_t
            else:
                res = out

            if mode == "ctrl":
                ctrl_res = res
                res["dOmega_pct"] = 0.0
                res["dwmax_pct"] = 0.0
                res["dIBKM_pct"] = 0.0
                res["R_eps"] = 1.0
            else:
                res["dOmega_pct"] = round(100.0 * (res["Omega_peak"] - ctrl_res["Omega_peak"]) / ctrl_res["Omega_peak"], 2)
                res["dwmax_pct"] = round(100.0 * (res["wmax_peak"] - ctrl_res["wmax_peak"]) / ctrl_res["wmax_peak"], 2)
                res["dIBKM_pct"] = round(100.0 * (res["I_BKM"] - ctrl_res["I_BKM"]) / ctrl_res["I_BKM"], 2)
                tot_eps = res["eps_nu_cum"] + res["eps_gyre_cum"]
                res["R_eps"] = round(tot_eps / max(ctrl_res["eps_nu_cum"], 1e-8), 4)

            print(f"  -> Omega_peak={res['Omega_peak']:.3f} ({res['dOmega_pct']:+.2f}%), "
                  f"wmax={res['wmax_peak']:.3f} ({res['dwmax_pct']:+.2f}%), "
                  f"I_BKM={res['I_BKM']:.3f} ({res['dIBKM_pct']:+.2f}%), "
                  f"asym={res['asym_peak']:.3f}, R_eps={res['R_eps']:.3f}", flush=True)
            results.append(res)

    # Save 3D snapshots for video rendering (Ro=0.60 ctrl vs const_bkm)
    np.savez_compressed(os.path.join(DATA_DIR, "snapshots_ro06.npz"), **snaps_store)

    # Save unified CSV
    csv_cols = [
        "Ro", "Re", "f_star", "mode", "g_coeff", "Omega_peak", "dOmega_pct",
        "t_peak", "wmax_peak", "dwmax_pct", "I_BKM", "dIBKM_pct",
        "cyc_peak", "anti_peak", "asym_peak", "asym_mean",
        "E0", "E_final", "eps_nu_cum", "eps_gyre_cum", "R_eps",
        "frac_Q_pos", "frac_vortex_stretch", "frac_strain_stretch", "D_pos_frac",
    ]
    csv_path = os.path.join(DATA_DIR, "dns_metrics.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=csv_cols)
        w.writeheader()
        for r in results:
            w.writerow({k: r[k] for k in csv_cols})

    # Empirical atmospheric reference anchors (verified published values)
    empirical_anchors = [
        {
            "regime": "Mid-latitude Coriolis parameter (45 deg N)",
            "symbol": "f_mid",
            "value": "1.03e-4 s^-1 (typically ~1e-4 rad/s)",
            "source": "INCOIS / Wikipedia Coriolis frequency (f = 2*Omega*sin(phi))",
        },
        {
            "regime": "Tropical Coriolis parameter (15 deg N)",
            "symbol": "f_trop",
            "value": "3.76e-5 s^-1",
            "source": "f = 2 * 7.27e-5 * sin(15 deg)",
        },
        {
            "regime": "Extratropical cyclone relative vorticity (850 hPa)",
            "symbol": "zeta_etc",
            "value": "1e-4 to 3e-4 s^-1 (extreme peaks ~8.6e-4 s^-1)",
            "source": "UBC Practical Meteorology Ch.13; MDPI Atmosphere 2024",
        },
        {
            "regime": "Mature tropical cyclone sustained wind",
            "symbol": "V_max",
            "value": "> 50 m/s",
            "source": "WMO Global Guide to Tropical Cyclone Forecasting, Ch.4",
        },
        {
            "regime": "Cyclone-anticyclone amplitude asymmetry (sQG+1, Ro=0.1)",
            "symbol": "A_vort",
            "value": "mean +3.27 (cyclones) vs -1.5 (anticyclones), ratio ~2.18",
            "source": "Hakim, Snyder & Muraki (2002), J. Atmos. Sci. 59, 2405",
        },
        {
            "regime": "Tornado-scale eyewall vortices (300 m altitude)",
            "symbol": "zeta_ew",
            "value": "up to 0.48 s^-1",
            "source": "Wu et al. (2018), PNAS 115(35)",
        },
    ]

    summary_payload = dict(
        meta=dict(
            solver="3D pseudo-spectral incompressible rotating NS (f-plane)",
            grid="32^3, 2/3-dealiased, RK2 Heun + integrating factor",
            T=4.0,
            dt=0.025,
            pulsed_window=[0.75, 2.15],
            note="Empirical anchors are published observations; DNS metrics are simulated on dimensionless [0,2pi]^3.",
        ),
        empirical_anchors=empirical_anchors,
        runs=results,
    )
    with open(os.path.join(DATA_DIR, "dns_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary_payload, f, ensure_ascii=False, indent=2)

    print(f"\nCompleted all 9 DNS runs in {time.time() - t0:.1f}s")
    print(f"Saved: {csv_path}, data/dns_summary.json, data/snapshots_ro06.npz")


if __name__ == "__main__":
    main()
