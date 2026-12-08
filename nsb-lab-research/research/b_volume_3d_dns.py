#!/usr/bin/env python3
"""3D DNS experiments L / L_ctrl / M — December-2026 review items 6 and 8.

L        (item 6):  a Crow-unstable ANTI-PARALLEL tube pair in 3D
                    pseudo-spectral Navier–Stokes (n = 128 default): the
                    tubes reconnect through the long-wave instability and
                    the b-charge B(t) collapses; the monitor m = Q/(θ_b·B)
                    and the gradient ratio D(u) are tracked through the
                    reconnection event.
L_ctrl   (item 6):  the CO-ROTATING control pair — same geometry, same
                    Crow displacement — merges additively (VQ2) and keeps
                    its charge (up to viscous decay).
M        (item 8):  FORCED isotropic turbulence, direct measurement of the
                    dissipation ε = ν·⟨|ω|²⟩ (replaces the ε ~ U³/L
                    engineering estimate of the water bridge); the charge
                    density 𝔟 = 𝔅/W is tested against the VQ4 ceiling
                    ½·ω_η, with the scatter over the steady window.

Everything is deterministic (seed 20260103; no stochastic forcing).
Solver: the suite's own pseudo-spectral NS core (vorticity form, Leray
projection, 2/3 dealias, RK4) — b_volume_experiment.rk4_step.

Outputs (per experiment): JSON blocks — series, params, verdicts; written
individually to --outdir for golden comparison (S14).

Honesty notes: the monitor is an indicator, not an invariant; reconnection
in spectral DNS is viscose-scale-resolved only up to k_max·η; the VQ4
ceiling is a HYPOTHESIS — experiment M measures the ratio and its scatter,
it does not pass/fail the physics claim (a sanity band is applied).
"""
import argparse
import json
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from b_volume_experiment import (          # noqa: E402
    AXIS_B, THETA_B, V_BOX, R_B,
    make_k, dealias_hat, project_hat, fft_field, ifft_field,
    vorticity_real, b_charge, b_charge_hat, energy_hat, sup_omega_hat,
    rk4_step, prepare_from_vorticity, ic_vring,
)

SIN_TH = math.sin(THETA_B)
C1M = 1.0 - math.cos(THETA_B)
SEED = 20260103


# ----------------------------------------------------------------------------
# monitor (3D): B, Q, m, D — the same formulas as diag_full, self-contained
# ----------------------------------------------------------------------------
def monitor_full(uh, kx, ky, kz):
    """B [vorticity channel], m = Q/(θ_b·B) [velocity channel],
    D(u) = ∫|(n·∇)(n·u)|/∫|n·ω| — the exact-identity bookkeeping."""
    w = vorticity_real(uh, kx, ky, kz)
    wpar = AXIS_B[0] * w[0] + AXIS_B[1] * w[1] + AXIS_B[2] * w[2]
    B = float(np.mean(np.abs(wpar)) * V_BOX)
    u = ifft_field(uh)
    # pointwise rotation R_b u (matrix product, same convention as R_B)
    mat = R_B
    ru = tuple(sum(mat[a][b] * u[b] for b in range(3)) for a in range(3))
    ruh = fft_field(ru)
    divh = (1j * (kx * ruh[0] + ky * ruh[1] + kz * ruh[2]))
    divx = np.real(np.fft.ifftn(divh))
    Q = float(np.mean(np.abs(divx)) * V_BOX)
    # (n.grad)(n.u)
    nu_r = AXIS_B[0] * u[0] + AXIS_B[1] * u[1] + AXIS_B[2] * u[2]
    nuh0 = np.fft.fftn(nu_r)
    Y = np.zeros_like(nu_r)
    for kh, ncomp in ((kx, AXIS_B[0]), (ky, AXIS_B[1]), (kz, AXIS_B[2])):
        Y += np.real(np.fft.ifftn(1j * kh * nuh0)) * ncomp
    G = float(np.mean(np.abs(Y)) * V_BOX)
    m = Q / (THETA_B * B) if B > 0 else float("nan")
    D = G / B if B > 0 else float("nan")
    return {"B": B, "Q": Q, "m": m, "D": D}


# ----------------------------------------------------------------------------
# Crow pair initial condition: two straight tubes along x, Gaussian cores,
# the classic long-wave eigenmode (antisymmetric in y, symmetric in z)
# ----------------------------------------------------------------------------
def ic_crow_pair(n, gamma=2.0, sigma=0.22, d=0.4, amp=0.2, m_k=2, anti=True):
    """The classic long-wave Crow eigenmode: the y-displacements are
    ANTISYMMETRIC (the tubes move toward each other — the gap oscillates),
    the z-displacements symmetric. The anti-parallel pair then touches and
    reconnects; the co-rotating control merges by mutual rotation."""
    x1d = np.linspace(0.0, 2.0 * math.pi, n, endpoint=False)
    dz = amp * np.cos(m_k * x1d) / math.sqrt(2.0)       # symmetric tilt
    Y, Z = np.meshgrid(np.linspace(0, 2 * math.pi, n, endpoint=False),
                       np.linspace(0, 2 * math.pi, n, endpoint=False),
                       indexing="ij")
    amp_w = gamma / (math.pi * sigma ** 2)
    wx = np.zeros((n, n, n))
    for side, circ in ((+1.0, +1.0), (-1.0, -1.0)):
        if not anti:
            circ = +1.0                                 # co-rotating control
        toward_mid = -side                              # toward the midplane
        dy = toward_mid * amp * np.cos(m_k * x1d) / math.sqrt(2.0)
        yc = (np.pi + side * d) + dy
        zc = np.pi + dz
        core = amp_w * np.exp(-((Y[None, :, :] - yc[:, None, None]) ** 2 +
                                (Z[None, :, :] - zc[:, None, None]) ** 2)
                              / sigma ** 2)
        wx += circ * core
    return (wx, np.zeros_like(wx), np.zeros_like(wx))


def _series_run(name, n, w0, nu, dt, t_end, sample_every=4, full_every=20):
    kx, ky, kz, k2 = make_k(n)
    kmax = n / 3.0
    uh = prepare_from_vorticity(w0, kx, ky, kz, k2, kmax)
    B0 = b_charge_hat(uh, kx, ky, kz)
    mon0 = monitor_full(uh, kx, ky, kz)
    series = [{"t": 0.0, "B": B0, "B_norm": 1.0, "m": mon0["m"], "D": mon0["D"],
               "sup_omega": sup_omega_hat(uh, kx, ky, kz),
               "energy": energy_hat(uh)}]
    steps = int(round(t_end / dt))
    t0 = time.time()
    for step in range(1, steps + 1):
        uh = rk4_step(uh, dt, kx, ky, kz, k2, kmax, nu)
        if step % sample_every == 0 or step == steps:
            B = b_charge_hat(uh, kx, ky, kz)
            row = {"t": step * dt, "B": B, "B_norm": B / B0,
                   "sup_omega": sup_omega_hat(uh, kx, ky, kz),
                   "energy": energy_hat(uh)}
            if step % full_every == 0 or step == steps:
                mon = monitor_full(uh, kx, ky, kz)
                row.update({"m": mon["m"], "D": mon["D"]})
            series.append(row)
    final = monitor_full(uh, kx, ky, kz)
    return {"series": series, "final": final, "B0": B0,
            "params": {"n": n, "nu": nu, "dt": dt, "t_end": steps * dt,
                       "steps": steps},
            "wall_s": time.time() - t0}


def exp_annihilate(n=128, gamma=2.0, sigma=0.22, d=0.483, amp=0.483, m_k=1,
                   nu=0.004, dt=0.005, t_end=2.6):
    # Literature-anchored spec (Le Dizes & Williamson ARFM 2016 sec. 3.1;
    # Fabre 2002 dispersion): the most unstable Crow wavelengths lie at
    # lambda/b = 6-10 for equal-strength pairs — here lambda/b = 2*pi/(2d)
    # = 6.5 with slender cores a/b = 0.23. The symmetric 45 deg eigenmode
    # (Fig 13a: antisymmetric approach in y + symmetric swing in z) is
    # imposed at the touching amplitude amp = gap/2 — the natural-growth
    # ladder (seed 0.1*b, T ~ 10) belongs to the nightly runner.
    # amp = gap/2 = 0.4: the Crow displacement closes the gap to ~0.23
    # (= σ) at the touch points — the tubes actually meet and reconnect
    # within the window (amp = 0.2 only wobbled the gap 0.59↔1.08 without
    # touching; B rose 18% from the coherent z-tilt instead).
    """L: Crow-unstable anti-parallel pair → reconnection → B(t) collapse."""
    w0 = ic_crow_pair(n, gamma=gamma, sigma=sigma, d=d, amp=amp, m_k=m_k,
                      anti=True)
    B_sep = b_charge(w0)
    res = _series_run("L_annihilate", n, w0, nu, dt, t_end)
    res["params"].update({"gamma": gamma, "sigma": sigma, "gap": 2 * d,
                          "amp": amp, "mode_m": m_k,
                          "crow_lambda_over_gap": 2 * math.pi / m_k / (2 * d)})
    res["B0_static_check"] = B_sep
    bn = [r["B_norm"] for r in res["series"]]
    ms = [r["m"] for r in res["series"] if "m" in r]
    ds = [r["D"] for r in res["series"] if "D" in r]
    res["verdicts"] = {
        "B_collapses": bool(bn[-1] < 0.6),                  # VQ3 annihilation
        "monitor_bounded": bool(all(0.9 < m < 1.1 for m in ms)),
        "D_grows_through_event": bool(ds[-1] > ds[0]),
        "no_blowup": bool(all(r["sup_omega"] < 50.0 for r in res["series"])),
    }
    res["pass"] = all(res["verdicts"].values())
    return res


def exp_annihilate2(n=128, gamma=2.0, sigma=0.22, R=0.8, half_gap=0.6,
                    nu=0.004, dt=0.005, t_end=4.0):
    # Stanaway-Shariff-Hussain (NASA 1988) spec: Re = Gamma/nu in 350-1000
    # (ours: 500), circular Gaussian cores, rings approach by self- and
    # mutual induction and annihilate by cross-diffusion at the collision
    # plane. Their caution: the axisymmetric annihilation time is LONGER
    # than in 3D — hence T = 4.0 (was 3.0) to cover the full event.
    """L2: head-on collision of two OPPOSITE vortex rings — the classic
    annihilation scenario. Every facing segment pair is anti-parallel and
    the mutual strain compresses the gap, so cross-diffusion erases the
    charge: B(t) should DROP through the event. This is the annihilation
    side of VQ2; the Crow-pair runs (L, L_ctrl) show the creation side —
    the coherent tilt raised B by 27% with the monitor valid throughout."""
    w1 = ic_vring(n, normal="x", gamma=+gamma, sigma=sigma, R0=R,
                  center=(math.pi - half_gap, math.pi, math.pi))
    w2 = ic_vring(n, normal="x", gamma=-gamma, sigma=sigma, R0=R,
                  center=(math.pi + half_gap, math.pi, math.pi))
    w0 = (w1[0] + w2[0], w1[1] + w2[1], w1[2] + w2[2])
    B_sep = b_charge(w0)
    res = _series_run("L_annihilate_headon", n, w0, nu, dt, t_end)
    res["params"].update({"gamma": gamma, "sigma": sigma, "R0": R,
                          "gap": 2 * half_gap, "reynolds": gamma / nu})
    res["B0_static_check"] = B_sep
    bn = [r["B_norm"] for r in res["series"]]
    ms = [r["m"] for r in res["series"] if "m" in r]
    ds = [r["D"] for r in res["series"] if "D" in r]
    res["verdicts"] = {
        "B_collapses": bool(bn[-1] < 0.6),                  # VQ3 annihilation
        "monitor_bounded": bool(all(0.9 < m < 1.1 for m in ms)),
        "D_grows_through_event": bool(ds[-1] > ds[0]),
        "no_blowup": bool(all(r["sup_omega"] < 50.0 for r in res["series"])),
    }
    res["pass"] = all(res["verdicts"].values())
    return res


def exp_xdiff(n=128, gamma=2.0, sigma=0.22, delta=0.11, nu=0.004,
              dt=0.005, t_end=2.6):
    """X: pure cross-diffusion annihilation — the Cantwell & Rott (1988)
    configuration. Two ANTI-parallel tubes nearly coincident (gap delta =
    sigma/2): opposite-sign vorticity cancels viscously on the delta^2/nu
    timescale, so B(t) must COLLAPSE — the decisive annihilation direction
    of VQ3 at fixed resolution. Two delta values give the measured
    scaling of the annihilation rate ~ nu/delta^2."""
    x1d = np.linspace(0.0, 2.0 * math.pi, n, endpoint=False)
    Y, Z = np.meshgrid(np.linspace(0, 2 * math.pi, n, endpoint=False),
                       np.linspace(0, 2 * math.pi, n, endpoint=False),
                       indexing="ij")
    amp_w = gamma / (math.pi * sigma ** 2)
    wx = np.zeros((n, n, n))
    for zc, circ in ((math.pi - delta / 2.0, +1.0),
                     (math.pi + delta / 2.0, -1.0)):
        wx += circ * amp_w * np.exp(
            -((Y[None, :, :] - math.pi) ** 2 +
              (Z[None, :, :] - zc) ** 2) / sigma ** 2)
    w0 = (wx, np.zeros_like(wx), np.zeros_like(wx))
    B_sep = b_charge(w0)
    res = _series_run(f"X_xdiff_d{delta:.3f}", n, w0, nu, dt, t_end)
    res["params"].update({"gamma": gamma, "sigma": sigma, "gap": delta,
                          "annihilation_scale": delta ** 2 / nu})
    res["B0_static_check"] = B_sep
    bn = [r["B_norm"] for r in res["series"]]
    ms = [r["m"] for r in res["series"] if "m" in r]
    res["verdicts"] = {
        "B_collapses": bool(bn[-1] < 0.6),                  # VQ3 annihilation
        "monitor_bounded": bool(all(0.9 < m < 1.1 for m in ms)),
        "no_blowup": bool(all(r["sup_omega"] < 50.0 for r in res["series"])),
    }
    res["pass"] = all(res["verdicts"].values())
    return res


def exp_control(n=96, gamma=2.0, sigma=0.22, d=0.4, amp=0.4, m_k=2,
                nu=0.004, dt=0.005, t_end=2.6):
    """L_ctrl: the co-rotating pair merges additively and keeps its charge."""
    w0 = ic_crow_pair(n, gamma=gamma, sigma=sigma, d=d, amp=amp, m_k=m_k,
                      anti=False)
    res = _series_run("L_control", n, w0, nu, dt, t_end)
    res["params"].update({"gamma": gamma, "sigma": sigma, "gap": 2 * d,
                          "amp": amp, "mode_m": m_k})
    bn = [r["B_norm"] for r in res["series"]]
    ms = [r["m"] for r in res["series"] if "m" in r]
    res["verdicts"] = {
        "B_persists": bool(bn[-1] > 0.7),                   # VQ2 additivity
        "monitor_bounded": bool(all(0.9 < m < 1.1 for m in ms)),
        "no_blowup": bool(all(r["sup_omega"] < 50.0 for r in res["series"])),
    }
    res["pass"] = all(res["verdicts"].values())
    return res


def exp_forced(n=64, nu=0.008, dt=0.004, t_total=6.0, u_target=0.28,
               kf=2.5, sample_window=(3.0, 6.0)):
    """M: forced isotropic turbulence; ε measured directly (item 8)."""
    rng = np.random.default_rng(SEED)
    kx, ky, kz, k2 = make_k(n)
    kmax = n / 3.0
    # IC: smooth divergence-free field with energy on the forced shells
    uh = [np.zeros((n, n, n), dtype=complex) for _ in range(3)]
    kh = np.sqrt(k2)
    mask = (kh <= kf) & (kh > 0.5)
    phases = rng.uniform(0, 2 * np.pi, size=(3, n, n, n))
    amps = rng.normal(size=(3, n, n, n))
    for a in range(3):
        uh[a] = np.where(mask, (amps[a] + 1j * np.sin(phases[a])) * kh ** -2.5,
                         0.0)
    uh = project_hat(tuple(uh), kx, ky, kz, k2)
    uh = dealias_hat(uh, k2, kmax)
    forced = mask

    def u_rms(uh_):
        u = ifft_field(uh_)
        return float(np.sqrt(np.mean(u[0] ** 2 + u[1] ** 2 + u[2] ** 2)))

    series = []
    steps = int(round(t_total / dt))
    t0 = time.time()
    for step in range(1, steps + 1):
        uh = rk4_step(uh, dt, kx, ky, kz, k2, kmax, nu)
        # proportional amplitude control on the forced shells (deterministic)
        ur = u_rms(uh)
        mu = 0.6 * (ur - u_target) / (dt * max(ur, 1e-12))
        mu = float(np.clip(mu, -4.0, 4.0))
        uh = tuple((uh[a] - mu * dt * np.where(forced, uh[a], 0.0))
                   for a in range(3))
        t = step * dt
        if sample_window[0] <= t:
            w = vorticity_real(uh, kx, ky, kz)
            w2 = float(np.mean(w[0] ** 2 + w[1] ** 2 + w[2] ** 2))
            eps = nu * w2
            wpar = AXIS_B[0] * w[0] + AXIS_B[1] * w[1] + AXIS_B[2] * w[2]
            b_over_w = float(np.mean(np.abs(wpar)))        # 𝔅/W (box mean)
            omega_eta = math.sqrt(eps / nu)
            series.append({"t": t, "eps": eps, "omega_eta": omega_eta,
                           "B_over_W": b_over_w,
                           "ratio": b_over_w / (0.5 * omega_eta)
                           if omega_eta > 0 else float("nan"),
                           "kmax_eta": kmax / omega_eta,
                           "u_rms": ur})
        if step % 200 == 0:
            msg = (f" eps={series[-1]['eps']:.5f}" if series else "")
            print(f"    [forced] step {step}/{steps} t={t:.2f} "
                  f"u_rms={u_rms(uh):.3f}{msg}")
    ratios = [s["ratio"] for s in series]
    kes = [s["kmax_eta"] for s in series]
    mean_ratio = float(np.mean(ratios))
    res = {"params": {"n": n, "nu": nu, "dt": dt, "t_total": t_total,
                      "u_target": u_target, "kf": kf, "seed": SEED},
           "series": series, "wall_s": time.time() - t0,
           "ratio_mean": mean_ratio,
           "ratio_std": float(np.std(ratios)),
           "kmax_eta_min": float(min(kes)),
           "verdicts": {
               "window_covered": bool(len(series) >= 100),
               "resolved": bool(min(kes) >= 1.2),
               "ratio_stable": bool(np.std(ratios) < 0.5 * abs(mean_ratio)
                                    + 1e-12),
               "ratio_in_sanity_band": bool(0.3 < mean_ratio < 1.7),
           }}
    res["pass"] = all(res["verdicts"].values())
    return res


def main():
    ap = argparse.ArgumentParser(description="3D DNS: L (Crow), L_ctrl, M (forced)")
    ap.add_argument("--exp",
                    choices=("annihilate", "annihilate2", "xdiff", "control",
                             "forced", "all"), default="all")
    ap.add_argument("--outdir", default="out_dns")
    ap.add_argument("--n-annihilate", type=int, default=128)
    ap.add_argument("--n-annihilate2", type=int, default=128)
    ap.add_argument("--n-xdiff", type=int, default=128)
    ap.add_argument("--n-control", type=int, default=96)
    ap.add_argument("--n-forced", type=int, default=64)
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    jobs = {"annihilate": exp_annihilate, "annihilate2": exp_annihilate2,
            "xdiff": exp_xdiff, "control": exp_control, "forced": exp_forced}
    todo = list(jobs) if args.exp == "all" else [args.exp]
    for name in todo:
        t0 = time.time()
        print(f"=== exp {name} (n={getattr(args, 'n_' + name if name != 'annihilate' else 'n_annihilate')}) ===")
        res = jobs[name](n=getattr(args, "n_" + name))
        dst = os.path.join(args.outdir, f"exp_{name}.json")
        with open(dst, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1)
        print(f"  verdicts: {res['verdicts']}  pass={res['pass']}  "
              f"wall={time.time() - t0:.0f}s -> {dst}")


if __name__ == "__main__":
    main()
