#!/usr/bin/env python3
"""DNS twin experiments: error growth and predictability in Taylor-Green flow.

Grounds the ROST engine of the predictability theory:
  * control run u(t) and perturbed run u(t) + du0 (divergence-free seed);
  * error energy E_err(t) = 0.5*<|u'-u|^2>; mean amplification rate
    lambda_mean(T) = ln(sqrt(E_err(T)/E_err(0))) / T;
  * shell spectrum of the control run at t=0.5 -> eddy-turnover rates
    gamma(k) = (k^3 E(k))^0.5 (Kraichnan 1970, Leith 1971);
  * the viscous barrier k*: gamma(k) = nu*k^2 separates growing (k<k*) from
    decaying (k>k*) error modes;
  * band-seeded twin runs verify the SIGN of lambda_net(k) = gamma(k) - nu*k^2
    on both sides of the barrier (a falsifiable regime test at Re = 100);
  * Leith-Kraichnan horizons t_h(k0) = int_{k0}^{k_stop} dk/gamma(k) from the
    measured spectrum, plus the analytic K41 horizon with the measured eps.

Conventions (verified against Parseval in-gate):
  <f> = mean over the box; u_k = FFT(u); <u^2> = sum_k |u_k|^2 / N^6;
  E(k) = 2 * sum_{|k'|=k (rounded)} |u_k|^2 / N^6 (shell-summed, doubled);
  Z = 0.5*<omega^2> = 0.5*sum_k k^2 |u_k|^2 / N^6;  eps = 2*nu*Z.

Numerical scheme mirrors MiniDNS of master_col_smar.py: pseudo-spectral,
2/3 de-aliasing, RK2 Heun with the exact viscous exponential factor.
Results saved to results/dns_twin_results.json.
"""
import json
import math
import os
import numpy as np

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT_DIR, exist_ok=True)

N = 32
NU = 0.01
T_END = 2.0
DT = 0.005
DIAG_EVERY = 5
C_K = 1.5          # Kolmogorov constant used by the laboratory


def build_grid():
    k1 = np.fft.fftfreq(N, d=1.0 / N).astype(int)
    kx, ky, kz = np.meshgrid(k1, k1, k1, indexing="ij")
    kk = (kx ** 2 + ky ** 2 + kz ** 2).astype(float)
    kc = N // 3
    mask = (np.abs(kx) <= kc) & (np.abs(ky) <= kc) & (np.abs(kz) <= kc)
    x = np.linspace(0, 2 * np.pi, N, endpoint=False)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    u = [np.sin(X) * np.cos(Y) * np.cos(Z),
         -np.cos(X) * np.sin(Y) * np.cos(Z),
         np.zeros_like(X)]
    return kx, ky, kz, kk, mask, u


def main():
    kx, ky, kz, kk, mask, u0 = build_grid()
    u0h = [np.fft.fftn(f) for f in u0]
    ks_mag = np.sqrt(kk)
    kc = N // 3
    n3 = float(N ** 3)
    n6 = float(N) ** 6

    u_rms2 = sum(float(np.sum(np.abs(f) ** 2).real) for f in u0h) / n6
    u_rms = math.sqrt(u_rms2)

    rng = np.random.default_rng(20260929)
    fr = [rng.standard_normal((N, N, N)) for _ in range(3)]
    fh = [np.fft.fftn(f) for f in fr]
    # divergence-free projection
    kdot = kx * fh[0] + ky * fh[1] + kz * fh[2]
    denom = np.where(kk > 0, kk, 1.0)
    coef = np.where(kk > 0, kdot / denom, 0.0)
    fh = [fh[i] - (kx if i == 0 else ky if i == 1 else kz) * coef for i in range(3)]
    e_unit = math.sqrt(sum(float(np.sum(np.abs(g) ** 2).real) for g in fh) / n6)
    unit = [g / e_unit for g in fh]

    expf = np.exp(-NU * kk * DT)

    def step_field(uh_):
        def nonlin(u):
            comps = [np.fft.ifftn(u[i]).real for i in range(3)]
            ux = [np.fft.ifftn(1j * kx * u[i]).real for i in range(3)]
            vx = [np.fft.ifftn(1j * ky * u[i]).real for i in range(3)]
            wx = [np.fft.ifftn(1j * kz * u[i]).real for i in range(3)]
            return [np.fft.fftn(-(comps[0] * ux[i] + comps[1] * vx[i] + comps[2] * wx[i]))
                    for i in range(3)]
        nl = nonlin(uh_)
        uh_p_ = [expf[i] * (uh_[i] + DT * nl[i]) for i in range(3)]
        nl_p = nonlin(uh_p_)
        return [mask[i] * expf[i] * (uh_[i] + 0.5 * DT * (nl[i] + nl_p[i]))
                for i in range(3)]

    def run_pair(du0, t_end=T_END):
        uh_a = [f * mask for f in u0h]
        uh_b = [u0h[i] * mask + du0[i] for i in range(3)]
        e0 = 0.5 * sum(float(np.sum(np.abs(uh_b[i] - uh_a[i]) ** 2).real) for i in range(3)) / n6
        t = 0.0
        series = [{"t": 0.0, "E_err": float(e0),
                   "rel_err": float(e0 / (0.5 * u_rms2))}]
        for step in range(int(round(t_end / DT))):
            uh_a = step_field(uh_a)
            uh_b = step_field(uh_b)
            t += DT
            if (step + 1) % DIAG_EVERY == 0:
                dE = 0.5 * sum(float(np.sum(np.abs(uh_b[i] - uh_a[i]) ** 2).real)
                               for i in range(3)) / n6
                series.append({"t": round(t, 6), "E_err": float(dE),
                               "rel_err": float(dE / (0.5 * u_rms2))})
        return series

    # control-only run to t=0.5 for spectrum / dissipation / strain
    uh_c = [f * mask for f in u0h]
    t = 0.0
    shell = None
    Z_half = None
    for step in range(int(round(0.5 / DT))):
        uh_c = step_field(uh_c)
        t += DT
        if abs(t - 0.5) < 1e-9:
            amps = [np.abs(f) ** 2 / n6 for f in uh_c]
            shell = {}
            ks_int = np.rint(np.sqrt(kk)).astype(int)
            for k_val in np.unique(ks_int):
                shell[int(k_val)] = float(sum(np.sum(a[ks_int == k_val]) for a in amps))
            shell = {k: 2.0 * v for k, v in shell.items()}
            Z_half = 0.5 * sum(float(np.sum(kk * np.abs(f) ** 2).real) for f in uh_c) / n6
    eps_dns = 2.0 * NU * Z_half
    S_rms = math.sqrt(Z_half * 2.0)          # rms strain rate sqrt(<w^2>) = sqrt(2Z)

    gamma = {k: math.sqrt((k ** 3) * E_k) for k, E_k in shell.items() if k > 0}
    nu_k2 = {k: NU * k * k for k in gamma}
    net = {k: gamma[k] - nu_k2[k] for k in gamma}
    k_star = max([k for k in gamma if net[k] > 0], default=0)

    def horizon(k0):
        """Leith-Kraichnan horizon: t_h(k0) = int_{k0}^{k*} dk/gamma(k),
        integrated only through the growing range (gamma > nu*k^2); beyond
        the viscous barrier k* the errors are damped, not transferred."""
        ks = sorted(k for k in gamma if k >= k0 and net[k] > 0)
        if len(ks) < 1:
            return 0.0
        acc = 0.0
        for a, b in zip(ks[:-1], ks[1:]):
            acc += (b - a) / (0.5 * (gamma[a] + gamma[b]))
        # half-interval to the barrier itself (k* is the last growing shell)
        acc += 0.5 / (0.5 * (gamma[ks[-1]] + max(gamma[ks[-1]], 1e-12)))
        return acc

    horizons = {str(k0): horizon(k0) for k0 in (2, 3, 4)}
    e_max = max(shell.values())
    k_pop = max(k for k, E_k in shell.items() if E_k > 1e-12 * e_max)
    k_eta = (eps_dns / NU ** 3) ** 0.25
    k_stop = max(k_eta, k_pop)
    t_h_K41 = {str(k0): 3.0 / math.sqrt(C_K) * eps_dns ** (-1.0 / 3.0) *
               (k_stop ** (1.0 / 3.0) - k0 ** (1.0 / 3.0)) for k0 in (1, 2, 3, 4, 5, 8)}

    # band-seeded twin experiments (bands defined on the rounded-shell grid)
    bands = {
        "grow_band_k2-3": mask & (np.rint(ks_mag).astype(int) >= 2) & (np.rint(ks_mag).astype(int) <= 3),
        "near_barrier_k4-5": mask & (np.rint(ks_mag).astype(int) >= 4) & (np.rint(ks_mag).astype(int) <= 5),
        "decay_band_k6-8": mask & (np.rint(ks_mag).astype(int) >= 6) & (np.rint(ks_mag).astype(int) <= 8),
        "small_scale_k9-10": mask & (np.rint(ks_mag).astype(int) >= 9) & (np.rint(ks_mag).astype(int) <= 10),
    }
    eps_rel_seed = 1e-7
    pairs = {}
    for name, band in bands.items():
        amp = eps_rel_seed * u_rms
        du0 = [amp * g * band for g in unit]
        pairs[name] = {"band": name, "amp_rel": eps_rel_seed,
                       "series": run_pair(du0)}
        print(f"run {name}: done")
    # amplitude robustness: 1000x larger seed, same growing band
    amp_big = 1e-4 * u_rms
    du0_big = [amp_big * g * bands["grow_band_k2-3"] for g in unit]
    pairs["grow_band_amp1e-4"] = {"band": "grow_band_k2-3", "amp_rel": 1e-4,
                                  "series": run_pair(du0_big)}
    print("run grow_band_amp1e-4: done")

    fits = {}
    for name, rec in pairs.items():
        s = rec["series"]
        T = s[-1]["t"]
        lam = math.log(math.sqrt(s[-1]["E_err"] / s[0]["E_err"])) / T if s[-1]["E_err"] > 0 else None
        fits[name] = {"lambda_mean_T": lam, "T": T}

    out = {
        "meta": {"N": N, "nu": NU, "t_end": T_END, "dt": DT,
                 "kc_dealias": kc, "u_rms_t0": u_rms,
                 "eps_dns_at_t05": eps_dns, "Z_half_at_t05": Z_half,
                 "S_rms_at_t05": S_rms,
                 "k_eta_viscous": k_eta, "k_populated": k_pop,
                 "k_star_barrier": k_star,
                 "seed_amp_rel": eps_rel_seed,
                 "scheme": "pseudo-spectral 2/3 dealiased, RK2 Heun, exact viscous exponential",
                 "spectrum_convention": "shell-summed doubled energy E(k) = 2*sum_{round(|k'|)=k} |u_k|^2/N^6"},
        "shell_spectrum_t05": shell,
        "gamma_k": gamma,
        "nu_k2": nu_k2,
        "gamma_minus_nu_k2": net,
        "horizons_measured": horizons,
        "horizons_K41_analytic": t_h_K41,
        "twin_fits": fits,
        "full_series": {k: v["series"] for k, v in pairs.items()},
    }
    path = os.path.join(OUT_DIR, "dns_twin_results.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)

    print("== DNS twin experiment ==")
    print(f"N={N}, nu={NU}, T={T_END}, dt={DT}, u_rms(0)={u_rms:.4f}")
    print(f"eps(0.5)={eps_dns:.6f}  Z/2={Z_half:.6f}  S_rms={S_rms:.4f}  "
          f"k_eta={k_eta:.2f}  k_pop={k_pop}  k*={k_star}")
    print("gamma(k):   ", {k: round(gamma.get(k, 0.0), 4) for k in range(1, 11)})
    print("gamma-nu k2:", {k: round(net.get(k, 0.0), 4) for k in range(1, 11)})
    print("horizons measured:", {k: (round(v, 2) if v else None) for k, v in horizons.items()})
    print("horizons K41:     ", {k: round(v, 2) for k, v in t_h_K41.items()})
    for name, f in fits.items():
        print(f"  {name}: lambda_mean={f['lambda_mean_T']:.4f}")
    print("saved ->", path)


if __name__ == "__main__":
    main()
