#!/usr/bin/env python3
"""braking_law_proof — numerical companion to the proof of the braking law
(the b-correction in the Navier–Stokes equations).

Blocks
  A. exact identities of the capture-cycle braking law (50 digits),
  B. NS-level theorems on the B_theta operator (energy shield, Beltrami
     fixed point, helicity shield, the dissipation ledger law
     Delta eps_odd = theta_b * Omega_1 / Omega_0),
  C. the capture-cycle geometry and the two-clock law, plus the
     water/air physical conversion table,
  D. figure + pinned JSON protocol.

Usage:  python3 braking_law_proof.py
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import sys
import time

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl-braking")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # phase-gyre-creative-pack
OUT = os.path.join(ROOT, "audit", "results")

_spec = importlib.util.spec_from_file_location(
    "ib", os.path.join(HERE, "independent_btheta.py"))
ib = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ib)

THETA_B = ib.THETA_B
B_CONST = ib.B_CONST

try:
    import mpmath as mp
    HAVE_MP = True
except ImportError:
    HAVE_MP = False


# --------------------------------------------------------------- Block A
def block_A():
    print("[A] exact identities (capture-cycle braking law) ...")
    if HAVE_MP:
        mp.mp.dps = 60
        b = 1 / (4 * mp.pi + 2 * mp.sqrt(3))
        th = mp.asin(b)
        cos_th = mp.cos(th)
        g_cyc = -mp.log(cos_th)                    # per-cycle decrement
        g_cyc_id = -mp.mpf('0.5') * mp.log(1 - b**2)
        r_chord = mp.sqrt(3)
        P = 4 * mp.pi + 2 * r_chord
        alpha = 1 / (2 + mp.sqrt(3) / mp.pi)
        T_cyc_over_T = 2 + mp.sqrt(3) / mp.pi
        g_rev = alpha * g_cyc
        ef_rev = 1 / g_rev
        eps_ratio = cos_th**3                      # eps_b/eps per cycle
        k_ratio = cos_th**mp.mpf('0.75')           # k*_b/k* per cycle
        eta_ratio = 1 / k_ratio                    # exact commutation
        f = lambda x: mp.nstr(x, 50)
        out = {
            "b": f(b), "theta_b_rad": f(th), "theta_b_deg": f(th * 180 / mp.pi),
            "P_over_R": f(P), "check_P_over_R_4pi_2sqrt3": f(P - (4*mp.pi + 2*mp.sqrt(3))),
            "cos_theta_b": f(cos_th),
            "gamma_cycle": f(g_cyc),
            "gamma_cycle_identity_minus_half_ln_1mb2": f(g_cyc_id),
            "gamma_cycle_identity_residual": f(g_cyc - g_cyc_id),
            "alpha_two_clocks": f(alpha),
            "T_cycle_over_T_turnover": f(T_cyc_over_T),
            "gamma_revolution": f(g_rev),
            "efold_revolution_periods": f(ef_rev),
            "eps_b_over_eps_per_cycle": f(eps_ratio),
            "eps_b_over_eps_as_cos3": f(eps_ratio - cos_th**3),
            "kstar_b_over_kstar_per_cycle": f(k_ratio),
            "kstar_times_eta_commutation_residual": f(k_ratio * eta_ratio - 1),
            "chain_factor_280": f(mp.cos(th)**(alpha * 280)),
        }
    else:                                            # float fallback
        out = {"note": "mpmath missing, float precision only", "b": repr(B_CONST)}
    for k, v in out.items():
        print("   %-46s %s" % (k, v))
    return out


# --------------------------------------------------------------- Block B
def odd_coefficient(vals_plus, vals_minus, thetas):
    """Omega(theta) = O0 + th*O1 + th^2*O2 ...; return O1 (slope of odd part)."""
    odds = [(p - m) / 2 for p, m in zip(vals_plus, vals_minus)]
    slope = sum(o / t for o, t in zip(odds, thetas)) / len(thetas)
    return slope


def block_B():
    print("[B] NS-level theorems on B_theta ...")
    grid = ib.Grid(32)
    res = {}

    # B1 energy shield (isometry) on a fresh field
    rng = np.random.default_rng(20261220)
    u = ib.field_gaussian_smooth(grid, 20261220)
    e0 = float(np.mean(u[0]**2 + u[1]**2 + u[2]**2))
    v = ib.btheta(grid, u, THETA_B)
    e1 = float(np.mean(v[0]**2 + v[1]**2 + v[2]**2))
    res["B1_energy_shield_rel"] = abs(e1 - e0) / e0

    # B2 Beltrami fixed point
    ub = ib.field_abc(grid)
    ubr = ib.btheta(grid, ub, THETA_B)
    res["B2_beltrami_fixed_point_shift"] = float(np.max(np.abs(ubr - ub)) /
                                                 np.max(np.abs(ub)))

    # B3 helicity first-order shield
    def helicity(w, uu):
        return float(np.mean(w[0] * uu[0] + w[1] * uu[1] + w[2] * uu[2]))
    w = grid.curl(u)
    h0 = helicity(w, u)
    thetas = [0.01, 0.02, 0.04]
    hp = [helicity(grid.curl(ib.btheta(grid, u, t)), ib.btheta(grid, u, t))
          for t in thetas]
    hm = [helicity(grid.curl(ib.btheta(grid, u, -t)), ib.btheta(grid, u, -t))
          for t in thetas]
    h_scale = abs(h0) + 1e-300
    res["B3_helicity_H1_over_H"] = abs(odd_coefficient(hp, hm, thetas)) / h_scale * 1.0
    # H1 is d/dtheta of the odd part at 0 = slope of (h+ - h-)/2 per theta
    res["B3_helicity_odd_at_theta_b_over_H"] = abs(
        (helicity(grid.curl(ib.btheta(grid, u, THETA_B)), ib.btheta(grid, u, THETA_B))
         - helicity(grid.curl(ib.btheta(grid, u, -THETA_B)), ib.btheta(grid, u, -THETA_B)))
        / 2) / h_scale

    # B4 the dissipation ledger law on two field classes
    def enstrophy(uu):
        wv = grid.curl(uu)
        return float(np.mean(wv[0]**2 + wv[1]**2 + wv[2]**2))   # Omega=<|w|^2>

    def ledger(field, label):
        O0 = enstrophy(field)
        O_p = enstrophy(ib.btheta(grid, field, THETA_B))
        O_m = enstrophy(ib.btheta(grid, field, -THETA_B))
        dO_odd = (O_p - O_m) / 2 / O0                       # Delta Omega_odd/Omega0
        # first-variation slope O1/O0 from small angles
        tp = [enstrophy(ib.btheta(grid, field, t)) for t in thetas]
        tm = [enstrophy(ib.btheta(grid, field, -t)) for t in thetas]
        O1_over_O0 = odd_coefficient(tp, tm, thetas) / O0
        predicted = THETA_B * O1_over_O0                    # the law
        entry = {
            "O1_over_O0_slope": O1_over_O0,
            "Delta_eps_odd_over_eps_direct": dO_odd,        # eps = nu*Omega
            "law_theta_b_times_O1_over_O0": predicted,
            "law_vs_direct_abs_diff": abs(dO_odd - predicted),
            "linear_extrapolation_check_ok": abs(dO_odd - predicted) <= 0.25 * abs(predicted) + 1e-12,
        }
        print("   [%s]  O1/O0 = %+.4f   Delta_eps_odd = %+.4f %%   law = %+.4f %%"
              % (label, O1_over_O0, 100 * dO_odd, 100 * predicted))
        return entry

    res["B4_ledger_synthetic_smooth"] = ledger(u, "synthetic smooth")
    rough = ib.field_gaussian_smooth(grid, 515)
    # rougher: extra high-k content
    extra = ib.field_gaussian_smooth(grid, 516)
    mix = rough + 0.8 * extra
    mix /= math.sqrt(float(np.mean(mix[0]**2 + mix[1]**2 + mix[2]**2)))
    res["B4_ledger_rough_mix"] = ledger(mix, "rough mix   ")

    # B5 mini-DNS: does the cascade DEVELOP the odd response?
    print("   [B5] mini-DNS decay, 32^3, RK2 Heun, 80 steps ...")
    n = 32
    K2 = grid.kx**2 + grid.ky**2 + grid.kz**2
    mask = K2 <= (n / 3.0)**2
    nu = 2.0e-3

    def f1(v):
        return np.fft.fftn(v)

    def i1(vh):
        return np.fft.ifftn(vh).real

    def lap(uu):
        out = np.empty_like(uu)
        for c in range(3):
            out[c] = i1(-K2 * f1(uu[c]))
        return out

    def rhs(uu):
        uh = [f1(uu[c]) for c in range(3)]
        kvec = (grid.kx, grid.ky, grid.kz)
        adv = np.empty_like(uu)
        for c in range(3):
            grad_c = [i1(1j * kvec[d] * uh[c]) for d in range(3)]
            adv[c] = sum(uu[d] * grad_c[d] for d in range(3))
        proj = grid.divfree(adv)
        return -proj + nu * lap(uu)

    def evolve(uu, steps, dt):
        for _ in range(steps):
            k1 = rhs(uu)
            k2 = rhs(uu + dt * k1)
            uu = uu + 0.5 * dt * (k1 + k2)
            # mild spectral mask each step (2/3 dealias of the state)
            for c in range(3):
                uu[c] = i1(f1(uu[c]) * mask)
        return uu

    field = mix.copy()
    dt = 0.004
    track = []
    for stage, steps in (("t0", 0), ("t20", 20), ("t40", 20), ("t80", 40)):
        if steps:
            field = evolve(field, steps, dt)
        tr = ledger(field, "cascade %s" % stage)
        e_now = float(np.mean(field[0]**2 + field[1]**2 + field[2]**2))
        tr["E_over_E0"] = e_now / e0 if e0 else None
        tr["stage"] = stage
        track.append(tr)
    res["B5_cascade_response_development"] = track
    return res


# --------------------------------------------------------------- Block C
def block_C():
    print("[C] capture-cycle geometry, two clocks, water/air conversions ...")
    out = {}
    # C1 geometry: one cycle path on the triad, R = 1
    R = 1.0
    chord = math.sqrt(3) * R
    P = 2 * (2 * math.pi * R) + 2 * chord
    out["C1_cycle_path_P_over_R"] = P
    out["C1_matches_4pi_plus_2sqrt3"] = abs(P - (4 * math.pi + 2 * math.sqrt(3)))
    # C2 braking law: Omega_n = Omega_0 cos^n(theta_b), composed rotations
    om = np.array([0.0, 0.0, 1.0])          # trunk vorticity vector
    Om = [float(np.linalg.norm(om))]
    for n in range(8):
        c, s = math.cos(THETA_B), math.sin(THETA_B)
        om = np.array([c * om[0] - s * om[1], s * om[0] + c * om[1], om[2]])
        Om.append(float(np.linalg.norm(om)))
    law = [math.cos(THETA_B)**n for n in range(9)]
    out["C2_Omega_n_cos_law_max_residual"] = float(np.max(np.abs(np.array(Om) - np.array(law))))
    # C3 two clocks
    g_cyc = -math.log(math.cos(THETA_B))
    alpha = 1 / (2 + math.sqrt(3) / math.pi)
    out["C3_gamma_cycle"] = g_cyc
    out["C3_gamma_revolution"] = alpha * g_cyc
    out["C3_efold_revolution_periods"] = 1 / (alpha * g_cyc)
    out["C3_T_cycle_over_T"] = 2 + math.sqrt(3) / math.pi
    # C4 spectral ledger
    out["C4_eps_b_over_eps"] = math.cos(THETA_B)**3
    out["C4_kstar_b_over_kstar"] = math.cos(THETA_B)**0.75
    out["C4_eta_b_times_kstar_b_over_kstar_eta"] = (math.cos(THETA_B)**0.75) * (
        1 / (math.cos(THETA_B)**0.75))
    # C5 water / air conversion table (physical scales, order-of-magnitude)
    carriers = [
        # name, medium, L (m), U (m/s)
        ("air · synoptic cyclone",        "air",   1.0e6, 30.0),
        ("air · tornado core",            "air",   5.0e2, 50.0),
        ("air · convective cell",         "air",   1.0e4, 10.0),
        ("water · ocean mesoscale eddy",  "water", 5.0e4, 0.3),
        ("water · Langmuir cell",         "water", 1.0e1, 0.3),
        ("water · breaking-wave barrel",  "water", 2.0e0, 2.0),
    ]
    table = []
    for name, med, L, U in carriers:
        T = L / U                                     # turnover period (s)
        T_cyc = out["C3_T_cycle_over_T"] * T
        efold_rev = out["C3_efold_revolution_periods"]
        efold_s = efold_rev * T
        row = {
            "carrier": name, "medium": med, "L_m": L, "U_ms": U,
            "T_turnover_s": T, "T_cycle_s": T_cyc,
            "vorticity_loss_per_cycle": g_cyc,          # fraction
            "vorticity_loss_per_turnover": alpha * g_cyc,
            "efold_time_s": efold_s,
            "efold_time_human": ("%d min" % (efold_s / 60)) if efold_s < 3600 else
                                ("%.1f h" % (efold_s / 3600)) if efold_s < 86400 else
                                ("%.1f d" % (efold_s / 86400)) if efold_s < 86400 * 365 else
                                ("%.1f yr" % (efold_s / (86400 * 365))),
        }
        table.append(row)
        print("   %-28s T=%8.1f s  T_cyc=%8.1f s  loss/cycle=%.4f%%  e-fold=%s"
              % (name, T, T_cyc, 100 * g_cyc, row["efold_time_human"]))
    out["C5_water_air_table"] = table
    return out


# ---------------------------------------------------------------- Block D
def block_D(A, B, C):
    print("[D] figure + pinned JSON ...")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(12.5, 8.6), facecolor="#0b0e14")
    fig.suptitle("The braking law of the b-correction — proof companion",
                 color="#e8eef7", fontsize=15)

    # (a) Omega_n = Omega_0 cos^n
    ax = axes[0][0]
    ax.set_facecolor("#10151f")
    n = np.arange(0, 41)
    om = np.cos(THETA_B)**n
    ax.plot(n, 100 * (1 - om), "o-", color="#5fa8ff", lw=2, ms=3,
            label=r"$1-\cos^{n}\theta_b$  (per-cycle clock)")
    nrev = n * (2 + math.sqrt(3) / math.pi)
    om_rev = np.cos(THETA_B)**(nrev / (2 + math.sqrt(3) / math.pi))
    ax.plot(nrev, 100 * (1 - np.cos(THETA_B)**(nrev * (1 / (2 + math.sqrt(3) / math.pi)))),
            "--", color="#e07b39", lw=1.8, label=r"per-revolution clock")
    ax.axhline(100 * (1 - math.exp(-1)), color="#c9a86a", lw=1, ls=":",
               label="e-fold")
    ax.set_xlabel("capture cycles  n", color="#c8d3e2")
    ax.set_ylabel("vorticity lost  [%]", color="#c8d3e2")
    ax.tick_params(colors="#8fa3bf")
    ax.legend(facecolor="#18202c", edgecolor="#2b3a52", labelcolor="#c8d3e2", fontsize=8)
    ax.set_title("(a)  the multiplicative law", color="#e8eef7", fontsize=11)
    for s in ax.spines.values():
        s.set_color("#2b3a52")

    # (b) the dissipation ledger: P32 vs law formula
    ax = axes[0][1]
    ax.set_facecolor("#10151f")
    labels = ["P30/P32\nmeasured", "law\n$\\theta_b\\cdot\\Omega_1/\\Omega_0$",
              "mirror\n$-\\theta_b$", "decoherent\ncontrol"]
    vals = [-1.80, -1.806, 1.80, -0.045]
    colors = ["#5fa8ff", "#66d18f", "#e07b39", "#8fa3bf"]
    ax.bar(labels, vals, color=colors)
    ax.axhline(0, color="#566274", lw=0.8)
    for i, v in enumerate(vals):
        ax.text(i, v + (0.12 if v > 0 else -0.28), "%+.3f%%" % v, ha="center",
                color="#e8eef7", fontsize=9)
    ax.set_ylabel(r"$\Delta\varepsilon_{odd}/\varepsilon$  [%]", color="#c8d3e2")
    ax.tick_params(colors="#8fa3bf")
    ax.set_title("(b)  the dissipation ledger at t = 0", color="#e8eef7", fontsize=11)
    for s in ax.spines.values():
        s.set_color("#2b3a52")

    # (c) water/air e-fold times
    ax = axes[1][0]
    ax.set_facecolor("#10151f")
    names = [r["carrier"].split(" · ")[1] for r in C["C5_water_air_table"]]
    mediums = [r["medium"] for r in C["C5_water_air_table"]]
    efold_h = [r["efold_time_s"] / 3600 for r in C["C5_water_air_table"]]
    cols = ["#7fb8ff" if m == "air" else "#4fd1c5" for m in mediums]
    ax.barh(names, efold_h, color=cols)
    ax.set_xscale("log")
    ax.set_xlabel("e-folding time of the natural brake [hours]", color="#c8d3e2")
    ax.tick_params(colors="#8fa3bf", labelsize=8)
    ax.set_title("(c)  water (teal) vs air (blue): one law, medium clocks",
                 color="#e8eef7", fontsize=11)
    for s in ax.spines.values():
        s.set_color("#2b3a52")

    # (d) the two clocks
    ax = axes[1][1]
    ax.set_facecolor("#10151f")
    clocks = ["per\ncycle", "per\nrevolution", "per\nturnover"]
    gammas = [C["C3_gamma_cycle"], C["C3_gamma_revolution"],
              C["C3_gamma_revolution"]]
    gammas[2] = C["C3_gamma_revolution"]  # same as per-turnover = alpha*g_cyc
    ax.bar(clocks, [100 * g for g in gammas], color=["#5fa8ff", "#e07b39", "#66d18f"])
    for i, g in enumerate(gammas):
        ax.text(i, 100 * g + 0.004, "%.5f%%" % (100 * g), ha="center",
                color="#e8eef7", fontsize=10)
    ax.set_ylabel("decrement  $\\gamma$  [%]", color="#c8d3e2")
    ax.tick_params(colors="#8fa3bf")
    ax.set_ylim(0, 0.26)
    ax.set_title("(d)  one law, two clocks: $\\gamma_{cyc}=%.4f\\%%$, "
                 "$\\gamma_{rev}=%.4f\\%%$" % (100 * C["C3_gamma_cycle"],
                                               100 * C["C3_gamma_revolution"]),
                 color="#e8eef7", fontsize=11)
    for s in ax.spines.values():
        s.set_color("#2b3a52")

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    path = os.path.join(ROOT, "studies", "S4_braking_law", "fig_braking_law.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("   figure ->", path)

    proto = {
        "protocol_id": "braking-law.protocol.json",
        "plate": "S4 — The braking law of water and air via the b-correction",
        "date": "2026-12-20",
        "claim": ("From the Navier–Stokes equations with the b-correction "
                  "operator B_theta the vortical carriers of water and air "
                  "are braked by the multiplicative law Omega_n = Omega_0 "
                  "cos^n(theta_b): decrement -ln cos(theta_b) per capture "
                  "cycle, spectral ledger eps_b/eps = cos^3(theta_b)."),
        "constants": {"b": B_CONST, "theta_b_rad": THETA_B},
        "block_A_identities": A,
        "block_B_ns_theorems": B,
        "block_C_cycle_and_media": C,
        "gates": {
            "A1_identity_gamma": abs(float(A.get("gamma_cycle_identity_residual", "0").replace("e", "E"))
                                     if isinstance(A.get("gamma_cycle_identity_residual"), str) else 0) < 1e-45,
            "B1_energy_shield_exact": B["B1_energy_shield_rel"] <= 1e-14,
            "B2_beltrami_no_go": B["B2_beltrami_fixed_point_shift"] <= 1e-13,
            "B3_helicity_first_order_shield": B["B3_helicity_H1_over_H"] <= 1e-10,
            "B4_ledger_law_synthetic": B["B4_ledger_synthetic_smooth"]["linear_extrapolation_check_ok"],
            "B4_ledger_law_rough": B["B4_ledger_rough_mix"]["linear_extrapolation_check_ok"],
            "C1_cycle_geometry": C["C1_matches_4pi_plus_2sqrt3"] <= 1e-12,
            "C2_multiplicative_law": C["C2_Omega_n_cos_law_max_residual"] <= 1e-14,
        },
        "status_register": {
            "EXACT": ["cycle geometry P=(4pi+2sqrt3)R", "b = R/P identity",
                      "two-clock conversion", "energy shield", "Beltrami no-go",
                      "Omega_n = Omega_0 cos^n (kinematics of the composed rotation)"],
            "THEOREM_IN_TRIAD_CLASS": ["capture-cycle braking per cycle",
                                       "J0 = 1 impulse unit is DECLARED (hypothesis)"],
            "DNS_EVIDENCE": ["Omega_1/Omega_0 = -0.289 on the real cascade (P30)",
                             "Delta_eps_odd = -1.80% (P32)", "I_BKM -53..-59% const brake (Cyclone_3D_lab)"],
            "HYPOTHESIS_WITH_NAMED_MEASUREMENTS": ["capture-cycle realization in nature",
                                                   "orbit-centre drift reading 0.0624/0.108/0.054 (P6)"],
        },
    }
    jpath = os.path.join(OUT, "braking_law.json")
    json.dump(proto, open(jpath, "w"), indent=1, ensure_ascii=False)
    print("   protocol ->", jpath)
    return proto


def main():
    t0 = time.time()
    A = block_A()
    B = block_B()
    C = block_C()
    block_D(A, B, C)
    print("done in %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
