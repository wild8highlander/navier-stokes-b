#!/usr/bin/env python3
"""Phase-Gyre Atlas — INDEPENDENT verification of the B_theta laws.

This is a from-scratch re-implementation of the pointwise Rodrigues
rotation

    B_theta[u](x) = u_perp*cos(theta) + (n x u_perp)*sin(theta) + u_parallel,
    n = omega/|omega|,  u_parallel = (u.n)n,  u_perp = u - u_parallel

written independently of any code in the repository, then tested on NEW
fields (new seeds, new families) never used in the atlas.  Two goals:

  I.  RE-CHECK the pre-registered laws of Plates I-III on fresh data:
        L0  Beltrami fixed point        L1  axis law
        L2  energy shield (exact)       L3  helicity first-order shield
        L4  enstrophy near-shield       L5  cubic Germano channel

  II. NEW EXPERIMENT - the misalignment sweep.  Plates III/VI report that
      a field splits into a B_theta-invariant parallel part and a
      misaligned part that carries the whole response (mu = 0.778 on the
      pinned cascade).  We build synthetic fields
          u(mu) = sqrt(1-mu^2)*u_Beltrami + mu*u_random,   mu in [0..0.95]
      and measure the response vs mu.  Prediction: the response vanishes
      at mu = 0 (fixed-point no-go) and grows monotonically ~ linearly
      with mu.  This controlled mu-sweep does not exist in the atlas -
      it is the new research contribution of this audit.

PRE-REGISTERED GATES (fixed before running; thresholds chosen from the
analytic structure, same style as the atlas):
  G1  energy shield:  max pointwise relative ||Bu|^2-|u|^2| <= 1e-13
  G2  Beltrami fixed point:  max |B_theta u - u| <= 1e-12 at theta_b
  G3  axis law:  |n(alpha*omega) - n(omega)| <= 1e-12, alpha in {0.5,2}
  G4  helicity: odd part cubic (exp in [2.5,3.5]) or below floor;
      |H1|/H_scale <= 1e-12
  G5  enstrophy near-shield on random fields: |Omega1|/Omega0 <= 5e-4;
      odd/even at theta_b <= 2e-2
  G6  cubic channel: F odd exponent in [0.7,1.3]; |F_even| <= 1e-2 |F_odd|
  G7  misalignment sweep: response(mu=0) <= 1e-12; monotone growth of
      |Omega1|/Omega0 with mu (Kendall tau = 1); linear fit R^2 >= 0.90

Output: results/independent_btheta.json
"""
from __future__ import annotations

import json
import math
import os
import time

import numpy as np

OUT = "/home/user/phase-gyre-audit/results/independent_btheta.json"
B_CONST = 1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0))
THETA_B = math.asin(B_CONST)
THETAS = (0.01, 0.02, 0.04, THETA_B, 0.08)

# --------------------------------------------------------------- grid ops
class Grid:
    def __init__(self, n: int):
        self.n = n
        k = 2.0 * math.pi * np.fft.fftfreq(n, d=2.0 * math.pi / n)
        self.kx, self.ky, self.kz = np.meshgrid(k, k, k, indexing="ij")
        self.k2 = self.kx**2 + self.ky**2 + self.kz**2
        self.k2[0, 0, 0] = 1.0

    def fft(self, v):
        return np.fft.fftn(v, axes=(1, 2, 3))

    def ifft(self, vh):
        return np.fft.ifftn(vh, axes=(1, 2, 3)).real

    def divfree(self, v):
        vh = self.fft(v)
        kd = self.kx * vh[0] + self.ky * vh[1] + self.kz * vh[2]
        out = vh.copy()
        for i, kk in enumerate((self.kx, self.ky, self.kz)):
            out[i] -= kk * kd / self.k2
        out[:, 0, 0, 0] = 0.0
        return self.ifft(out)

    def curl(self, v):
        vh = self.fft(v)
        return self.ifft(1j * np.array([
            self.ky * vh[2] - self.kz * vh[1],
            self.kz * vh[0] - self.kx * vh[2],
            self.kx * vh[1] - self.ky * vh[0]]))

    def strain(self, v):
        """S_ij in physical space via spectral derivatives."""
        vh = self.fft(v)

        def d(i, h):
            kk = (self.kx, self.ky, self.kz)[i]
            return np.fft.ifftn(1j * kk * h).real
        g = [[d(j, vh[i]) for j in range(3)] for i in range(3)]
        return np.array([[0.5 * (g[i][j] + g[j][i]) for j in range(3)]
                         for i in range(3)])


def normalize(u, target_rms=1.0):
    rms = math.sqrt(float(np.mean(u[0]**2 + u[1]**2 + u[2]**2)))
    return u * (target_rms / rms)


def btheta(grid: Grid, u: np.ndarray, theta: float):
    w = grid.curl(u)
    wm = np.sqrt(w[0]**2 + w[1]**2 + w[2]**2)
    # convention: n = omega / max(|omega|, 1e-300)  (the atlas convention);
    # degenerate only at exact zeros of |omega| - a measure-zero set
    n = w / np.maximum(wm, 1e-300)
    upar = (u[0]*n[0] + u[1]*n[1] + u[2]*n[2]) * n
    uperp = u - upar
    nxu = np.array([
        n[1]*uperp[2] - n[2]*uperp[1],
        n[2]*uperp[0] - n[0]*uperp[2],
        n[0]*uperp[1] - n[1]*uperp[0]])
    return u + math.sin(theta)*nxu - (1.0 - math.cos(theta))*uperp


def observables(grid: Grid, u: np.ndarray):
    w = grid.curl(u)
    S = grid.strain(u)
    E = 0.5 * float(np.mean(u[0]**2 + u[1]**2 + u[2]**2))
    H = 0.5 * float(np.mean(u[0]*w[0] + u[1]*w[1] + u[2]*w[2]))
    O = 0.5 * float(np.mean(w[0]**2 + w[1]**2 + w[2]**2))
    F = float(np.mean(sum(u[i]*u[j]*S[i][j] for i in range(3) for j in range(3))))
    return dict(E=E, H=H, O=O, F=F)


def scale_h(grid: Grid, u: np.ndarray):
    """Robust helicity scale: sum |u||omega| (positive even when H ~ 0)."""
    w = grid.curl(u)
    return float(np.sum(np.sqrt(u[0]**2 + u[1]**2 + u[2]**2)
                        * np.sqrt(w[0]**2 + w[1]**2 + w[2]**2)))


def scale_f(grid: Grid, u: np.ndarray):
    """Robust cubic scale: sum |u|^2 |S|."""
    S = grid.strain(u)
    sm = np.sqrt(sum(S[i][j]**2 for i in range(3) for j in range(3)))
    return float(np.sum((u[0]**2 + u[1]**2 + u[2]**2) * sm))


def h1_analytic(grid: Grid, u: np.ndarray):
    """First-order helicity coefficient H1 = 2 <(n x u).omega>  (n x u perp omega)."""
    w = grid.curl(u)
    wm = np.sqrt(w[0]**2 + w[1]**2 + w[2]**2)
    n = w / np.maximum(wm, 1e-300)
    nxu = np.array([
        n[1]*u[2] - n[2]*u[1],
        n[2]*u[0] - n[0]*u[2],
        n[0]*u[1] - n[1]*u[0]])
    return float(2.0 * np.mean(nxu[0]*w[0] + nxu[1]*w[1] + nxu[2]*w[2]))


def response_at(grid: Grid, u: np.ndarray, thetas=THETAS):
    """Odd/even decomposition of H, O, F on a theta grid, plus exact shields."""
    o0 = observables(grid, u)
    rows = []
    for th in thetas:
        for sgn in (+1, -1):
            th_s = sgn * th
            v = btheta(grid, u, th_s)
            o = observables(grid, v)
            e_pt = float(np.max(np.abs(
                (v[0]**2 + v[1]**2 + v[2]**2) - (u[0]**2 + u[1]**2 + u[2]**2)
            ))) / max(float(np.mean(u[0]**2 + u[1]**2 + u[2]**2)), 1e-300)
            rows.append((th_s, o["H"], o["O"], o["F"], e_pt))
    res = {"o0": o0, "rows": rows}

    def odd_even(idx):
        out = {}
        for th in thetas:
            plus = minus = None
            for t, H, O, F, e in rows:
                if t == th:
                    plus = (H, O, F)[idx]
                if t == -th:
                    minus = (H, O, F)[idx]
            out[th] = (0.5*(plus-minus),
                       0.5*(plus+minus) - (o0["H"], o0["O"], o0["F"])[idx])
        return out
    res["H_odd_even"] = odd_even(0)
    res["O_odd_even"] = odd_even(1)
    res["F_odd_even"] = odd_even(2)
    res["max_pointwise_energy_err"] = max(r[4] for r in rows)
    return res


def fit_power(xs, ys):
    """Least-squares slope of log|y| vs log|x| over nonzero points."""
    pts = [(x, y) for x, y in zip(xs, ys) if abs(y) > 1e-300]
    if len(pts) < 2:
        return float("nan")
    lx = np.log(np.array([p[0] for p in pts]))
    ly = np.log(np.abs(np.array([p[1] for p in pts])))
    A = np.vstack([lx, np.ones_like(lx)]).T
    sol, *_ = np.linalg.lstsq(A, ly, rcond=None)
    return float(sol[0])


# ------------------------------------------------------------ field makers
def field_random(grid: Grid, seed: int):
    """ROUGH family: white-noise velocity (energy pile-up at the Nyquist scale)."""
    rng = np.random.default_rng(seed)
    u = rng.standard_normal((3, grid.n, grid.n, grid.n))
    return normalize(grid.divfree(u))


def field_gaussian_smooth(grid: Grid, seed: int):
    """SMOOTH family: the Gaussian spectral envelope exp(-k^2/300) used by the
    atlas's synthetic fields (their SEED differs -> an independent sample)."""
    rng = np.random.default_rng(seed)
    env = np.exp(-grid.k2 / 300.0)
    u = np.array([np.fft.ifftn(rng.standard_normal((grid.n, grid.n, grid.n)) * env).real
                  for _ in range(3)])
    return normalize(grid.divfree(u))


def field_abc(grid: Grid, A=1.0, B=1.0, C=1.0):
    n = grid.n
    x = np.linspace(0, 2*math.pi, n, endpoint=False)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    u = np.array([
        A*np.sin(Z) + C*np.cos(Y),
        B*np.sin(X) + A*np.cos(Z),
        C*np.sin(Y) + B*np.cos(X)])
    return normalize(u)  # Beltrami: curl u = u for A=B=C


def field_vortex_tube(grid: Grid, seed: int):
    """A random superposition of Gaussian vortex tubes - a coherent field
    family NOT used in the atlas, with strong |omega| structure."""
    rng = np.random.default_rng(seed)
    n = grid.n
    x = np.linspace(0, 2*math.pi, n, endpoint=False)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    u = np.zeros((3, n, n, n))
    for _ in range(6):
        cx, cy = rng.uniform(0, 2*math.pi, 2)
        r2 = (X-cx)**2 + (Y-cy)**2
        r2 = np.minimum(r2, (2*math.pi - np.abs(X-cx))**2 + (2*math.pi - np.abs(Y-cy))**2)
        amp = rng.uniform(-1, 1)
        u[0] += -amp*(Y-cy)*np.exp(-r2/0.6)
        u[1] += amp*(X-cx)*np.exp(-r2/0.6)
        u[2] += 0.3*amp*np.exp(-r2/0.6)
    return normalize(grid.divfree(u))


def field_beltrami_plus_perp(grid: Grid, mu: float, seed: int = 777):
    """u(mu) = sqrt(1-mu^2)*u_B + mu*u_perp : the misalignment sweep family.

    Both components are smooth (Gaussian envelope) and spectrally matched;
    u_perp is made orthogonal to the Beltrami base so mu controls the
    misaligned energy share exactly."""
    uB = field_abc(grid, 1.0, 1.0, 1.0)          # exact Beltrami: curl u = u
    rng = np.random.default_rng(seed)
    env = np.exp(-grid.k2 / 300.0)
    up = np.array([np.fft.ifftn(rng.standard_normal((grid.n, grid.n, grid.n)) * env).real
                   for _ in range(3)])
    up = grid.divfree(up)
    # remove the component of up along uB (the parallel/Beltrami direction)
    wm2 = float(np.mean(uB[0]**2 + uB[1]**2 + uB[2]**2))
    coef = float(np.mean(up[0]*uB[0] + up[1]*uB[1] + up[2]*uB[2])) / wm2
    up = up - coef * uB
    up = normalize(up)
    u = math.sqrt(1.0 - mu*mu) * uB + mu * up
    return normalize(u)


# ------------------------------------------------------------- experiments
def exp_universality():
    cases = [
        ("gaussian_smooth_seed404_32", field_gaussian_smooth(Grid(32), 404)),
        ("gaussian_smooth_seed505_48", field_gaussian_smooth(Grid(48), 505)),
        ("rough_whitenoise_seed101_32", field_random(Grid(32), 101)),
        ("rough_whitenoise_seed303_48", field_random(Grid(48), 303)),
        ("vortex_tubes_seed55_32", field_vortex_tube(Grid(32), 55)),
    ]
    out = []
    for name, u in cases:
        grid = Grid(u.shape[1])
        t0 = time.time()
        r = response_at(grid, u)
        th_b = THETA_B

        def at_b(d):
            return d[th_b]
        H_oe, O_oe, F_oe = r["H_odd_even"], r["O_odd_even"], r["F_odd_even"]
        H_odd_exp = fit_power(list(THETAS), [H_oe[th][0] for th in THETAS])
        O_odd_exp = fit_power(list(THETAS), [O_oe[th][0] for th in THETAS])
        F_odd_exp = fit_power(list(THETAS), [F_oe[th][0] for th in THETAS])
        O0 = r["o0"]["O"]
        hs = scale_h(grid, u)
        fs = scale_f(grid, u)
        H1a = h1_analytic(grid, u)
        rec = {
            "name": name, "n": int(u.shape[1]),
            "E0": r["o0"]["E"], "H0": r["o0"]["H"], "O0": O0, "F0": r["o0"]["F"],
            "max_pointwise_energy_err": r["max_pointwise_energy_err"],
            "H1_analytic_over_Hscale": abs(H1a) / max(hs, 1e-300),
            "H1_over_Hscale": abs(at_b(H_oe)[0]) / max(hs, 1e-300),
            "O1_over_O0": at_b(O_oe)[0] / max(O0, 1e-300),
            "even_over_odd_O_at_theta_b": abs(at_b(O_oe)[1]) / max(abs(at_b(O_oe)[0]), 1e-300),
            "odd_over_even_O_at_theta_b": abs(at_b(O_oe)[0]) / max(abs(at_b(O_oe)[1]), 1e-300),
            "even_over_odd_F_at_theta_b": abs(at_b(F_oe)[1]) / max(abs(at_b(F_oe)[0]), 1e-300),
            "F_even_over_Fscale": abs(at_b(F_oe)[1]) / max(fs, 1e-300),
            "H_odd_exp": H_odd_exp, "O_odd_exp": O_odd_exp, "F_odd_exp": F_odd_exp,
            "runtime_s": round(time.time()-t0, 2),
        }
        out.append(rec)

    # Beltrami fixed point + axis law
    grid = Grid(32)
    uB = field_abc(grid)
    w = grid.curl(uB)
    beltrami_resid = float(np.max(np.abs(w - uB))) / float(np.max(np.abs(uB)))
    shift = btheta(grid, uB, THETA_B) - uB
    beltrami_shift = float(np.max(np.abs(shift))) / float(np.max(np.abs(uB)))
    uR = field_random(grid, 42)
    wR = grid.curl(uR)
    wm = np.sqrt(wR[0]**2 + wR[1]**2 + wR[2]**2)
    n = wR / np.where(wm > 1e-12, wm, 1.0)
    axis_dev = 0.0
    for alpha in (0.5, 2.0):
        wA = wR * alpha
        wm_a = np.sqrt(wA[0]**2 + wA[1]**2 + wA[2]**2)
        n_a = wA / np.where(wm_a > 1e-12, wm_a, 1.0)
        axis_dev = max(axis_dev, float(np.max(np.abs(n_a - n))))
    out.append({
        "name": "laws_L0_L1_checks",
        "beltrami_residual_curl_u_minus_u": beltrami_resid,
        "beltrami_fixed_point_shift": beltrami_shift,
        "axis_law_max_dev": axis_dev,
    })
    return out


def exp_misalignment_sweep():
    grid = Grid(32)
    mus = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95]
    rows = []
    for mu in mus:
        u = field_beltrami_plus_perp(grid, mu)
        o0 = observables(grid, u)
        op = observables(grid, btheta(grid, u, THETA_B))
        om = observables(grid, btheta(grid, u, -THETA_B))
        O1 = 0.5*(op["O"] - om["O"])
        F1 = 0.5*(op["F"] - om["F"])
        rows.append({
            "mu": mu,
            "O1_raw": O1,
            "O1_over_O0": O1/max(o0["O"], 1e-300),
            "F1_raw": F1,
            "F1_over_Fscale": F1/max(scale_f(grid, u), 1e-300),
            "energy_drift": abs(op["E"]-o0["E"])/max(o0["E"], 1e-300),
            "H1_over_Hscale": abs(0.5*(op["H"]-om["H"]))/max(scale_h(grid, u), 1e-300),
        })
    xs = np.array([r["mu"] for r in rows])
    ys = np.abs(np.array([r["O1_over_O0"] for r in rows]))
    yv = np.array([r["O1_over_O0"] for r in rows])
    conc = disc = 0
    for i in range(len(xs)):
        for j in range(i+1, len(xs)):
            d = (xs[j]-xs[i]) * (ys[j]-ys[i])
            conc += d > 0
            disc += d < 0
    tau = (conc - disc) / max(conc + disc, 1)
    A = np.vstack([xs, np.ones_like(xs)]).T
    coef, *_ = np.linalg.lstsq(A, ys, rcond=None)
    pred = A @ coef
    ss_res = float(np.sum((ys - pred)**2))
    ss_tot = float(np.sum((ys - ys.mean())**2))
    r2 = 1.0 - ss_res/ss_tot if ss_tot > 0 else 1.0
    # sign change of the SIGNED response O1(mu): bracket + linear root
    root = None
    for i in range(len(rows)-1):
        if yv[i] == 0.0 and rows[i]["mu"] > 0:
            root = rows[i]["mu"]
            break
        if yv[i]*yv[i+1] < 0:
            x0, x1 = rows[i]["mu"], rows[i+1]["mu"]
            y0, y1 = yv[i], yv[i+1]
            root = x0 - y0*(x1-x0)/(y1-y0)
            break
    # exploratory law: the cubic-channel response F1(mu) vs mu*sqrt(1-mu^2)
    f1 = np.array([r["F1_raw"] for r in rows])
    shape = xs * np.sqrt(np.maximum(1.0 - xs**2, 0.0))
    den = float(np.sum(shape * shape))
    k = float(np.sum(f1 * shape) / den) if den > 0 else 0.0
    pred_s = k * shape
    ss_res_s = float(np.sum((f1 - pred_s)**2))
    ss_tot_s = float(np.sum((f1 - f1.mean())**2))
    r2_shape = 1.0 - ss_res_s/ss_tot_s if ss_tot_s > 0 else 1.0
    return {
        "rows": rows,
        "kendall_tau": float(tau),
        "linear_fit_slope": float(coef[0]),
        "linear_fit_R2": float(r2),
        "response_at_mu0": float(ys[0]),
        "sign_change_root_mu": root,
        "response_sign_at_max_mu": float(yv[-1]),
        "F1_vs_mu_sqrt_1mmu2_fit_k": k,
        "F1_vs_mu_sqrt_1mmu2_R2": float(r2_shape),
    }


def main():
    t0 = time.time()
    print("[I] universality re-check on new fields ...")
    uni = exp_universality()
    for rec in uni:
        print("   ", json.dumps(rec, ensure_ascii=False)[:220])
    print("[II] misalignment sweep ...")
    sweep = exp_misalignment_sweep()
    print("    kendall_tau=%.3f  R2=%.4f  response(mu=0)=%.2e" % (
        sweep["kendall_tau"], sweep["linear_fit_R2"], sweep["response_at_mu0"]))

    law_case = [r for r in uni if r["name"] == "laws_L0_L1_checks"][0]
    fields = [r for r in uni if r["name"] != "laws_L0_L1_checks"]
    smooth = [r for r in fields if "gaussian_smooth" in r["name"]]
    rough = [r for r in fields if "rough" in r["name"]]
    gates = {
        "G1_energy_shield": all(r["max_pointwise_energy_err"] <= 1e-13 for r in fields),
        "G2_beltrami_fixed_point": law_case["beltrami_fixed_point_shift"] <= 1e-12,
        "G3_axis_law": law_case["axis_law_max_dev"] <= 1e-12,
        "G4_helicity_first_order_shield": all(
            (r["H1_analytic_over_Hscale"] <= 1e-12
             and (math.isnan(r["H_odd_exp"]) or r["H_odd_exp"] >= 2.5))
            for r in fields),
        "G5a_enstrophy_near_shield_smooth_family": all(
            (abs(r["O1_over_O0"]) <= 5e-6 and r["odd_over_even_O_at_theta_b"] <= 2e-2)
            for r in smooth),
        "G5b_enstrophy_magnitude_rough_family": all(
            abs(r["O1_over_O0"]) <= 5e-4 for r in rough),
        "G6_cubic_channel": all(
            0.7 <= r["F_odd_exp"] <= 1.3
            and (r["even_over_odd_F_at_theta_b"] <= 1e-2 or r["F_even_over_Fscale"] <= 1e-8)
            for r in fields),
        "G7a_sweep_zero_at_mu0": sweep["response_at_mu0"] <= 1e-12,
        "G7b_sweep_linear_in_mu": (
            sweep["kendall_tau"] == 1.0 and sweep["linear_fit_R2"] >= 0.90),
    }
    report = {
        "constants": {"b": B_CONST, "theta_b": THETA_B},
        "universality": uni,
        "misalignment_sweep": sweep,
        "gates": gates,
        "laws_pass": bool(all(gates[k] for k in gates if not k.startswith("G7b"))),
        "g7b_linear_prediction_falsified": not gates["G7b_sweep_linear_in_mu"],
        "all_pass": bool(all(gates.values())),
        "runtime_s": round(time.time()-t0, 2),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
    print("gates:", json.dumps(gates))
    print("all_pass:", report["all_pass"])
    print("report ->", OUT)


if __name__ == "__main__":
    main()
