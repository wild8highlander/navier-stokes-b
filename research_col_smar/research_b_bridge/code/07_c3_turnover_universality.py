#!/usr/bin/env python3
"""Research No. 7 of the b-bridge program: universality of the w^3-turnover
coefficient c3 across synthetic protocol families.

Research No.2/3 discovered that the measured universality curve
C_s(s) = sqrt(B(s)) is NOT monotonic: on the positive branch it is turned
over by the odd cubic channel of the Germano numerator, with a fitted
coefficient  c3 ~ -0.42...-0.46  that came out (accidentally, n = 4) the
same on all four pinned protocol fields.  No.3 flagged it explicitly:
"c3 ~ -0.46 -- the same on all four fields -- itself a universality
candidate worth measuring" (03, sec. 5, item 4).

Research No.7 executes that measurement.  The protocol is enlarged from
the single pinned K41-Pao spectrum (k_eta = 12) to a FAMILY of spectra,

    k_eta in {8, 12, 16}   x   {gauss, coherent}   x   2 realizations

-- 12 fields, all built with the exact No.2 construction (independent
complex amplitudes per component, Hermitian symmetrization on the full
spectrum, zeroed Nyquist planes, K41-Pao shell spectrum with exact
dissipation normalization), only the dissipation wavenumber k_eta of the
amplitude table is varied.  Realizations are drawn from one deterministic
seed tree:  SeedSequence(20261210).spawn(12), consumed in the fixed order
(k_eta asc, class gauss-then-coherent, realization index asc) -- the
mapping is recorded in the protocol.

Measured per field (same machinery as No.2/3, imported unchanged):

  M1  the theta = 0 response coefficient N^(1) (germano_coefficients);
  M2  the 17-point s-sweep of the Germano numerator (b-family + wide
      points +-0.15 / +-0.25 + probes +-0.002 / +-0.01 / +-0.03);
  M3  the odd part  odd(s) = (N_G(s) - N_G(-s)) / 2,  fitted by
      odd(s) = c1 s + c3 s^3 over the b-family window |s| <= 3b --
      EXACTLY the estimator that produced the pinned c3 of No.2
      (02_b_response_experiment.py, b_cut = 3b);
  M4  the probe-window precision fit c1 over |s| <= 0.03 (X(s) - X(0) =
      c1 s + c2 s^2 + c3 s^3 over the 6 probe points -- the exact No.2
      estimator; machine-grade linearity check against N^(1));
  M5  the exact invariants of the raw rotation at s = b (T1E energy
      neutrality, carried over from No.2 T1).

Gates (pre-registered, honest):
  G1  probe-window linearity: |c1_probe / N^(1) - 1| <= 1e-4  on all 12
      fields (the machine-grade consistency of No.2, now across spectra);
  G2  energy neutrality of the raw rotation at s = b:  max |v| deviation
      from |u| <= 1e-12 relative  on all 12 fields;
  G3  the turnover coefficient is NEGATIVE on all 12 fields (the
      w^3-turnover structure is sign-universal across the spectrum family
      and both field classes -- the falsifiable core of the universality
      candidate);

Reported diagnostics (no gate -- measurement, not requirement):
  D1  per-family c3 mean / spread; the k_eta-trend of c3;
  D2  the reproduction band: c3 of the k_eta = 12 fields vs the pinned
      No.2 values (-0.4592 / -0.4613 gauss, -0.4227 / -0.4335 coherent);
  D3  c1 (the manufactured Route-B channel beta1) vs k_eta.

Deterministic, numpy-only, ~2-4 min.  Writes p7g_c3_turnover_universality.json
(same integrity pattern: constants, method, per-field rows, fits, gates,
all_pass, SHA-256 of the sources).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, os.path.join(HERE, filename)


p2, P2B_PATH = _load("p2b", "02_b_response_experiment.py")

B_CONST = p2.B_CONST
THETA_B = p2.THETA_B
NGRID = p2.NGRID
CK = p2.CK
DELTA_DX = p2.DELTA_DX

# the pinned No.2 c3 values (k_eta = 12 protocol) for the reproduction band
PINNED_C3 = {"gauss_r0": -0.45916482987779256,
             "gauss_r1": -0.4613432164098459,
             "coherent_r0": -0.42273104694003244,
             "coherent_r1": -0.4335388525571664}

K_ETA_LIST = (8.0, 12.0, 16.0)
N_REAL = 2
SEED = 20261210

S_B_FAMILY = [k * B_CONST for k in (-3, -2, -1, 0, 1, 2, 3)]
S_WIDE = [-0.25, -0.15, 0.15, 0.25]
S_PROBE = [-0.03, -0.01, -0.002, 0.002, 0.01, 0.03]
S_SWEEP = sorted(set(S_B_FAMILY + S_WIDE + S_PROBE))

GATES = {
    "G1_probe_lin_rel": 1e-4,
    "G2_energy_neutrality_rel": 1e-12,
    "G3_c3_negative": True,
}


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def amplitude_table(k_eta: float) -> np.ndarray:
    """K41-Pao shell spectrum with exact dissipation normalization at the
    requested k_eta, on the FULL (non-rfft) grid:  per-mode amplitude
    |u_hat| ~ k^(-11/6) exp(-beta (k eta)^2 / 2), eta = 1/k_eta.
    Identical to the No.2 AMP_FULL construction (BETA_PAO and ETA blocks),
    with the single change eta = 1/k_eta."""
    beta = (CK * 1.3541179394264005) ** 1.5
    eta = 1.0 / k_eta
    kmg = p2.KMG_FULL
    amp = np.zeros_like(kmg)
    m = kmg > 0
    amp[m] = kmg[m] ** (-11.0 / 6.0) * np.exp(-0.5 * beta * (kmg[m] * eta) ** 2)
    return amp


def synth_uh_custom(n: int, rng: np.random.Generator,
                    amp: np.ndarray) -> np.ndarray:
    """Random solenoidal Gaussian field on the FULL complex spectrum --
    line-for-line the No.2 synth_uh construction (independent amplitudes
    per component, Hermitian symmetrization, zeroed k=0 and Nyquist
    planes, spectral Leray projection with the k2=0 guard), applied to the
    custom amplitude table."""
    U = (rng.normal(size=(3, n, n, n))
         + 1j * rng.normal(size=(3, n, n, n))) / np.sqrt(2.0)
    perm = np.empty(n, dtype=int)
    perm[0] = 0
    perm[1:] = np.arange(n - 1, 0, -1)
    Us = U[:, perm, :, :][:, :, perm, :][:, :, :, perm]
    U = 0.5 * (U + np.conj(Us))
    U[:, 0, 0, 0] = 0.0
    U *= amp[None]
    nyq = n // 2
    U[:, nyq, :, :] = 0.0
    U[:, :, nyq, :] = 0.0
    U[:, :, :, nyq] = 0.0
    kfx = p2._KF[:, None, None]
    kfy = p2._KF[None, :, None]
    kfz = p2._KF[None, None, :]
    kdot = kfx * U[0] + kfy * U[1] + kfz * U[2]
    k2 = kfx ** 2 + kfy ** 2 + kfz ** 2
    k2 = np.where(k2 > 0, k2, 1.0)
    for c in range(3):
        U[c] -= (kfx, kfy, kfz)[c] * kdot / k2
    return U


def make_gauss_field_custom(rng: np.random.Generator,
                            amp: np.ndarray) -> np.ndarray:
    uh = synth_uh_custom(NGRID, rng, amp)
    u = np.real(np.fft.ifftn(uh, axes=(1, 2, 3)))
    return u * (1.0 / math.sqrt(float(np.mean(np.sum(u * u, axis=0)))))


def make_coherent_field_custom(rng: np.random.Generator,
                               amp: np.ndarray) -> np.ndarray:
    """One quadratic step u -> u + gamma P(u.grad u), admixture carrying
    30% of the rms -- line-for-line the No.2 make_coherent_field."""
    u = make_gauss_field_custom(rng, amp)
    g = p2.gradients(u)
    nln = np.empty_like(u)
    for i in range(3):
        acc = np.zeros_like(u[0])
        for j in range(3):
            acc = acc + u[j] * g[(j, i)]
        nln[i] = acc
    a = p2.zero_nyquist(p2.leray_project(nln))
    rms_a = float(np.sqrt(np.mean(np.sum(a * a, axis=0))))
    rms_u = float(np.sqrt(np.mean(np.sum(u * u, axis=0))))
    gamma = 0.30 * rms_u / max(rms_a, 1e-300)
    uc = u + gamma * a
    return uc * (1.0 / math.sqrt(float(np.mean(np.sum(uc * uc, axis=0)))))


def cubic_odd_fit(s_pos: np.ndarray, odd_v: np.ndarray) -> dict:
    """odd(s) = c1 s + c3 s^3 over the b-family window (the No.2 estimator,
    b_cut = 3b).  Returns the coefficients and the max fit residual."""
    A = np.stack([s_pos, s_pos ** 3], axis=1)
    coef, *_ = np.linalg.lstsq(A, odd_v, rcond=None)
    return {"c1": float(coef[0]), "c3": float(coef[1]),
            "max_abs_residual": float(np.max(np.abs(A @ coef - odd_v)))}


def main() -> int:
    log = lambda msg: print(msg, flush=True)
    log(f"[P7-G] universality of c3 across synthetic protocol families; "
        f"b = {B_CONST:.10f}, k_eta in {K_ETA_LIST}, "
        f"{len(K_ETA_LIST) * 2 * N_REAL} fields")

    delta = DELTA_DX * (2.0 * math.pi / NGRID)
    gh = p2.sharp_filter_hat(delta)

    # deterministic seed tree: one spawn per field, fixed consumption order
    # (k_eta asc; within each k_eta: gauss r0, gauss r1, coherent r0,
    #  coherent r1)
    ss = np.random.SeedSequence(SEED)
    children = ss.spawn(len(K_ETA_LIST) * 2 * N_REAL)

    rows = []
    idx = 0
    for k_eta in K_ETA_LIST:
        amp = amplitude_table(k_eta)
        for cls in ("gauss", "coherent"):
            for real in range(N_REAL):
                rng = np.random.default_rng(children[idx])
                fname = f"{cls}_k{int(k_eta)}_r{real}"
                if cls == "gauss":
                    u = make_gauss_field_custom(rng, amp)
                else:
                    u = make_coherent_field_custom(rng, amp)
                log(f"  [{fname}] built (seed tree child {idx})")

                coefN = p2.germano_coefficients(u, gh)
                n1 = coefN["N1"]

                sweep = []
                for s in S_SWEEP:
                    v, aux = p2.b_transform(u, s)
                    dv = p2.diagnostics(v, gh, DELTA_DX)
                    sweep.append({"s": s, "NG": dv["NG"]})
                # exact invariants of the raw rotation at s = b (T1E)
                vb, _ = p2.b_transform(u, B_CONST)
                dev = np.sqrt(np.sum(vb * vb, axis=0)) \
                    / np.sqrt(np.sum(u * u, axis=0)) - 1.0
                t1e = float(np.max(np.abs(dev)))

                ss_arr = np.array([r["s"] for r in sweep])
                ng_arr = np.array([r["NG"] for r in sweep])
                s_pos, odd_v = [], []
                for s in sorted(set(abs(si) for si in ss_arr)):
                    ip = int(np.where(np.isclose(ss_arr, s))[0][0])
                    im = int(np.where(np.isclose(ss_arr, -s))[0][0])
                    s_pos.append(s)
                    odd_v.append(0.5 * (ng_arr[ip] - ng_arr[im]))
                s_pos = np.array(s_pos)
                odd_v = np.array(odd_v)
                m_odd = s_pos <= 3.0 * B_CONST + 1e-12
                fit_odd = cubic_odd_fit(s_pos[m_odd], odd_v[m_odd])

                # probe-window precision fit (|s| <= 0.03), the exact No.2
                # estimator: X(s) - X(0) = c1 s + c2 s^2 + c3 s^3 over the
                # 6 probe points (3 params, 3 validation dof); c1 is the
                # machine-grade estimate of N^(1)
                ng0 = float(ng_arr[np.where(np.isclose(ss_arr, 0.0))[0][0]])
                m_pr = np.abs(ss_arr) <= 0.03 + 1e-12
                ss_pr = ss_arr[m_pr]
                dx_pr = ng_arr[m_pr] - ng0
                A_pr = np.stack([ss_pr, ss_pr ** 2, ss_pr ** 3], axis=1)
                (c1_probe, c2_probe, c3_probe), *_ = np.linalg.lstsq(
                    A_pr, dx_pr, rcond=None)
                c1_probe = float(c1_probe)
                lin_ratio = c1_probe / n1

                rows.append({
                    "field": fname, "k_eta": k_eta, "class": cls,
                    "real": real, "seed_child": idx,
                    "N1": n1,
                    "c1_probe": c1_probe, "c1_over_N1": lin_ratio,
                    "c3": fit_odd["c3"],
                    "c3_fit_residual": fit_odd["max_abs_residual"],
                    "t1e_max_rel": t1e,
                    "sweep": sweep,
                })
                log(f"    N1={n1:+.4e}  c1/N1={lin_ratio:.10f}  "
                    f"c3={fit_odd['c3']:+.4f}  T1E={t1e:.1e}")
                idx += 1

    # ------------------------------------------------------------------
    # family summaries (diagnostics)
    # ------------------------------------------------------------------
    families = {}
    for k_eta in K_ETA_LIST:
        for cls in ("gauss", "coherent"):
            sub = [r for r in rows
                   if r["k_eta"] == k_eta and r["class"] == cls]
            c3v = np.array([r["c3"] for r in sub])
            c1v = np.array([r["c1_over_N1"] for r in sub])
            families[f"{cls}_k{int(k_eta)}"] = {
                "c3_mean": float(np.mean(c3v)),
                "c3_spread": float(np.max(c3v) - np.min(c3v)),
                "c3_negative_fraction": float(np.mean(c3v < 0.0)),
                "c1_over_N1_max_dev": float(np.max(np.abs(c1v - 1.0))),
            }
    k_eta_trend = {}
    for k_eta in K_ETA_LIST:
        sub = [r for r in rows if r["k_eta"] == k_eta]
        k_eta_trend[f"k{int(k_eta)}"] = {
            "c3_mean_all_classes": float(np.mean([r["c3"] for r in sub])),
            "c1_over_N1_mean": float(np.mean([r["c1_over_N1"] for r in sub])),
            "N1_mean": float(np.mean([r["N1"] for r in sub])),
        }

    # ------------------------------------------------------------------
    # gates
    # ------------------------------------------------------------------
    g = {}
    g["G1_probe_lin"] = bool(all(
        abs(r["c1_over_N1"] - 1.0) <= GATES["G1_probe_lin_rel"]
        for r in rows))
    g["G2_energy_neutrality"] = bool(all(
        r["t1e_max_rel"] <= GATES["G2_energy_neutrality_rel"] for r in rows))
    g["G3_c3_negative"] = bool(all(r["c3"] < 0.0 for r in rows))
    all_pass = all(g.values())

    protocol = {
        "program": "P7G_c3_turnover_universality",
        "title": ("Universality of the w^3-turnover coefficient c3 across "
                  "synthetic protocol families (k_eta = 8/12/16, gauss and "
                  "coherent classes)"),
        "date": "2026-12-11",
        "constants": {
            "b": B_CONST, "theta_b_rad": THETA_B,
            "C_K": CK, "test_filter": "sharp, Delta = 4 dx",
            "grid": NGRID, "seed_root": SEED,
            "k_eta_list": list(K_ETA_LIST),
            "n_real_per_class": N_REAL,
            "s_window_odd_fit": "|s| <= 3b (b-family, the No.2 estimator)",
            "probe_window": "|s| <= 0.03",
        },
        "method": {
            "field_construction": ("No.2 synth_uh verbatim; only the "
                                   "amplitude table is re-normalized to the "
                                   "requested k_eta (eta = 1/k_eta)"),
            "coherent_admixture": "+0.3 rms of P(u.grad u), sign-broken",
            "seed_tree": ("SeedSequence(20261210).spawn(12); consumption "
                          "order: k_eta asc, then gauss r0/r1, coherent "
                          "r0/r1"),
            "machinery": ("02_b_response_experiment.py imported unchanged "
                          "(germano_coefficients, b_transform, diagnostics)"),
            "pinned_no2_reference": PINNED_C3,
        },
        "rows": rows,
        "families": families,
        "k_eta_trend": k_eta_trend,
        "gates_thresholds": GATES,
        "gates": g,
        "all_pass": bool(all_pass),
        "integrity": {
            "sha256_of_code": sha256_of(os.path.abspath(__file__)),
            "sha256_of_p2_source": sha256_of(P2B_PATH),
        },
    }
    out = os.path.join(HERE, "p7g_c3_turnover_universality.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(protocol, fh, indent=1)

    for k, ok in g.items():
        log(f"[P7-G] gate {k}: {'OK' if ok else 'FAIL'}")
    log(f"[P7-G] c3 across families: "
        + ", ".join(f"{k}={v['c3_mean']:+.3f}"
                    for k, v in families.items()))
    log(f"[P7-G] ALL_PASS = {all_pass}")
    log(f"[P7-G] protocol -> {out}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
