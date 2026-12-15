"""Research No.27 (atlas) - the G0 engine audit: is DNS.nl the Navier-Stokes
nonlinear term, and what changes when it is fixed?

Question.  The external audit ("Bridge across b - monograph architecture v2")
claims the pinned engine's nonlinear term is not P[-(u.grad)u]: the 3/2-padded
grid keeps only the [:crit,:crit,:crit+1] block (three quadrants dropped) and
the padding normalisation (2/3)^3 is missing.  This study

  1. re-implements the exact dealiased Leray nonlinear term on the FULL
     spectrum (all quadrants, 2/3 rule) and checks it conserves energy;
  2. audits the pinned DNS.nl against that reference on Taylor-Green and a
     random solenoidal field (the critic's gate G0), documents the defect;
  3. verifies that fixing quadrants alone leaves exactly (2/3)^3, and that
     both fixes (the critic's DNSfix subclass, original file untouched)
     restore the reference to 1e-8..1e-15;
  4. runs the pinned S5 stream protocol (seed 424246, No.12/No.8) twice -
     original and fixed nl - with identical init and forcing (shared rng
     seed), and produces the before/after diagnostic table:
     N_G, N1, N1^sol, N1^unif, S3, Betchov-1/2, isotropy, Re_lambda (code and
     textbook), band slope, spectral-vs-physical energy, flux balance
     (dN_G/dt vs D_NL + D_VIS), clock correction, Galilean linearity,
     Clark linear-term ratios;
  5. evaluates the preregistered gates E1-E4 and the G-series and writes its
     own protocol (the pinned protocols are read-only).

No tuning: nothing in pinned files is modified; the fix is applied in memory
via a subclass.  Runtime: ~1 min for steps 1-3, ~45 min for the full S5 pair
(set BB27_SKIP_STREAM=1 to reproduce the engine-audit block only; the
committed protocol contains the full run of 2026-12-14).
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
sys.path.insert(0, HERE)


def _load(name, fn):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, fn))
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


p4 = _load("p4mod", "p4_dns_les.py")
p2 = _load("p2mod", "02_b_response_experiment.py")

OUT_NAME = "p27x_engine_audit_g0.json"
N = p4.N
NU = p4.NU
DT = p4.DT
B_CONST = 1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0))

GATES = {
    "E1_fixed_taylor_green_relerr": 1e-4,
    "E1_fixed_random_relerr": 1e-4,
    "E1_orig_taylor_green_machine_zero": 1e-6,
    "E2_betchov1_fixed": 1e-4,
    "E2_betchov2_fixed_low": 0.9,
    "E2_betchov2_fixed_high": 1.1,
    "E3_fluxbalance_fixed": 0.15,
    "E4_re_factor_six": 0.05,
    "G1_quadrant_factor_exact": 1e-6,
    "G10_clock_fixed": None,          # interval [0.85, 1.05]
    "G9_galilean_linearity": 0.02,
}

kf = np.fft.fftfreq(N, d=1.0 / N)
KX, KY, KZ = np.meshgrid(kf, kf, kf, indexing="ij")
K = [KX, KY, KZ]
K2 = KX**2 + KY**2 + KZ**2
K2[0, 0, 0] = 1.0
KF = (KX[:N, :N, :N // 2 + 1], KY[:N, :N, :N // 2 + 1], KZ[:N, :N, :N // 2 + 1])


def nl_ref(u):
    """Exact dealiased P[-(u.grad)u] on the full spectrum (2/3 rule)."""
    U = np.fft.fftn(u, axes=(1, 2, 3))
    m = (np.abs(KX) <= N // 3) & (np.abs(KY) <= N // 3) & (np.abs(KZ) <= N // 3)
    U = U * m
    ud = np.real(np.fft.ifftn(U, axes=(1, 2, 3)))
    conv = np.zeros_like(ud)
    for i in range(3):
        for j in range(3):
            conv[i] += ud[j] * np.real(np.fft.ifftn(1j * K[j] * U[i]))
    C = -np.fft.fftn(conv, axes=(1, 2, 3)) * m
    div = (KX * C[0] + KY * C[1] + KZ * C[2]) / K2
    C = np.stack([C[a] - K[a] * div for a in range(3)])
    return np.real(np.fft.ifftn(C, axes=(1, 2, 3)))


def _dnsfix_class():
    """The critic's patch (dnsfix_patch.py), applied as a subclass; the pinned
    file p4_dns_les.py is never modified.  The patch locates the engine via
    the BB_CODE_DIR environment variable."""
    path = os.path.join(HERE, "dnsfix_patch.py")
    os.environ["BB_CODE_DIR"] = HERE
    spec = importlib.util.spec_from_file_location("dnsfix27", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["dnsfix27"] = mod
    spec.loader.exec_module(mod)
    return mod.DNSfix


def audit_engine():
    res = {}
    x = np.arange(N) * 2 * np.pi / N
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    tgv = np.stack([np.sin(X) * np.cos(Y) * np.cos(Z),
                    -np.cos(X) * np.sin(Y) * np.cos(Z), 0 * X])
    rng = np.random.default_rng(1)
    A = rng.normal(size=(3, N, N, N))
    Ah = np.fft.fftn(A, axes=(1, 2, 3)) * np.exp(-0.5 * K2 / 16.0)
    Ah = Ah - np.stack(K) * (KX * Ah[0] + KY * Ah[1] + KZ * Ah[2]) / K2
    rnd = np.real(np.fft.ifftn(Ah, axes=(1, 2, 3)))

    dns0 = p4.DNS(N, NU, DT, np.random.default_rng(0))

    out0 = dns0.nl(np.fft.rfftn(rnd, axes=(1, 2, 3)))
    nz = np.any(np.abs(out0) > 1e-12 * np.max(np.abs(out0)), axis=0)
    kx_idx = np.unique(np.nonzero(nz)[0])
    res["carrier_kx"] = [int(kx_idx.min()), int(kx_idx.max())]

    r_tgv = nl_ref(tgv)
    res["ref_tgv_rms"] = float(np.sqrt(np.mean(r_tgv**2)))
    res["ref_energy_residual"] = float(abs(np.mean(np.sum(tgv * r_tgv, axis=0))))

    def rel(v, r):
        return float(np.linalg.norm(v - r) / np.linalg.norm(r))

    for name, f in (("taylor_green", tgv), ("random_solenoidal", rnd)):
        r = nl_ref(f)
        v = np.fft.irfftn(dns0.nl(np.fft.rfftn(f, axes=(1, 2, 3))),
                          s=(N,) * 3, axes=(1, 2, 3))
        res["orig_" + name + "_ratio"] = float(np.linalg.norm(v) / np.linalg.norm(r))
        res["orig_" + name + "_relerr"] = rel(v, r)

    # quadrants fixed only
    npad, crit = int(1.5 * N), N // 3
    src = np.r_[0:crit + 1, N - crit:N]
    dst = np.r_[0:crit + 1, npad - crit:npad]
    kz = np.arange(crit + 1)

    def nl_quadrants(uh):
        def pad(comp):
            out = np.zeros((npad, npad, npad // 2 + 1), dtype=complex)
            out[np.ix_(dst, dst, kz)] = comp[np.ix_(src, src, kz)]
            return out

        up = np.stack([np.fft.irfftn(pad(uh[a]), s=(npad,) * 3, axes=(0, 1, 2))
                       for a in range(3)])
        nl_p = np.zeros((3, npad, npad, npad))
        for a in range(3):
            for b in range(3):
                gp = np.zeros((npad, npad, npad // 2 + 1), dtype=complex)
                gp[np.ix_(dst, dst, kz)] = (1j * KF[a] * uh[b])[np.ix_(src, src, kz)]
                nl_p[b] -= up[a] * np.fft.irfftn(gp, s=(npad,) * 3, axes=(0, 1, 2))
        fh = np.fft.rfftn(nl_p, axes=(1, 2, 3))
        o = np.zeros_like(uh)
        o[np.ix_(range(3), src, src, kz)] = fh[np.ix_(range(3), dst, dst, kz)]
        div = (KF[0] * o[0] + KF[1] * o[1] + KF[2] * o[2]) / K2[:N, :N, :N // 2 + 1]
        return np.stack([o[a] - KF[a] * div for a in range(3)])

    uh = np.fft.rfftn(rnd, axes=(1, 2, 3))
    r = nl_ref(rnd)
    vq = np.fft.irfftn(nl_quadrants(uh), s=(N,) * 3, axes=(1, 2, 3))
    res["quadfix_only_ratio"] = float(np.linalg.norm(vq) / np.linalg.norm(r))

    DNSfix = _dnsfix_class()
    dfx = DNSfix(N, NU, DT, np.random.default_rng(0))
    res["fixed_random_relerr"] = rel(np.fft.irfftn(
        dfx.nl(np.fft.rfftn(rnd, axes=(1, 2, 3))), s=(N,) * 3, axes=(1, 2, 3)), r)
    res["fixed_taylor_green_relerr"] = rel(np.fft.irfftn(
        dfx.nl(np.fft.rfftn(tgv, axes=(1, 2, 3))), s=(N,) * 3, axes=(1, 2, 3)), r_tgv)
    return res


# ------------------------------------------------------------- field stats
def field_stats(u):
    uh = np.fft.rfftn(u, axes=(1, 2, 3))
    s1 = np.real(np.fft.irfftn(1j * KX[:N, :N, :N // 2 + 1] * uh[0],
                               s=(N, N, N), axes=(0, 1, 2)))
    om = np.empty_like(u)
    om[0] = np.fft.irfftn(1j * (KY[:N, :N, :N // 2 + 1] * uh[2]
                               - KZ[:N, :N, :N // 2 + 1] * uh[1]),
                          s=(N, N, N), axes=(0, 1, 2))
    om[1] = np.fft.irfftn(1j * (KZ[:N, :N, :N // 2 + 1] * uh[0]
                               - KX[:N, :N, :N // 2 + 1] * uh[2]),
                          s=(N, N, N), axes=(0, 1, 2))
    om[2] = np.fft.irfftn(1j * (KX[:N, :N, :N // 2 + 1] * uh[1]
                               - KY[:N, :N, :N // 2 + 1] * uh[0]),
                          s=(N, N, N), axes=(0, 1, 2))
    S = np.zeros((3, 3) + u.shape[1:])
    for a in range(3):
        for b in range(3):
            ga = np.real(np.fft.irfftn(1j * KF[b] * uh[a], s=(N, N, N), axes=(0, 1, 2)))
            gb = np.real(np.fft.irfftn(1j * KF[a] * uh[b], s=(N, N, N), axes=(0, 1, 2)))
            S[a, b] = 0.5 * (ga + gb)
    trS3 = float(np.mean(np.einsum("ijxyz,jkxyz,kixyz->xyz", S, S, S)))
    omSo = float(np.mean(np.einsum("ixyz,ijxyz,jxyz->xyz", om, S, om)))
    m_s1_2 = float(np.mean(s1**2))
    m_s1_3 = float(np.mean(s1**3))
    m_om2 = float(np.mean(np.sum(om * om, axis=0)))
    m_S2F = float(np.mean(np.einsum("ijxyz,ijxyz->xyz", S, S)))
    E_phys = float(np.mean(np.sum(u * u, axis=0)))
    return {"S3_raw": m_s1_3 / m_s1_2 ** 1.5, "trS3": trS3, "omSo": omSo,
            "s1_3": m_s1_3,
            "c1_betchov34": trS3 / (-0.75 * omSo),
            "c2_trS3_over_s13": trS3 / m_s1_3,
            "c3_neg_omSo_over_s13": -omSo / m_s1_3,
            "iso_s1sq": m_s1_2 / (m_om2 / 15.0),
            "iso_om2_vs_2S2F": m_om2 / (2.0 * m_S2F),
            "E_phys": E_phys, "u2_text": E_phys / 3.0}


def leray(u):
    Uh = np.fft.fftn(u, axes=(1, 2, 3))
    div = (KX * Uh[0] + KY * Uh[1] + KZ * Uh[2]) / K2
    return np.real(np.fft.ifftn(np.stack([Uh[a] - K[a] * div for a in range(3)]),
                                axes=(1, 2, 3)))


def n1_of(u, w, gh):
    ubar = p2.filter_field(u, gh)
    wt = p2.filter_field(w, gh)
    s_bar = p2.strain_tensor(ubar)
    s_w = p2.strain_tensor(wt)
    L = p2.leonard_tensor(u, gh)
    Luw = p2.bilinear_leonard(u, w, gh)
    return -float(np.mean(p2.contract(Luw, s_bar) + p2.contract(L, s_w)))


def run_stream(fix, n_snaps=24):
    seed = 424246
    rng = np.random.default_rng(seed)
    if fix:
        dns = _dnsfix_class()(N, NU, DT, rng)
    else:
        dns = p4.DNS(N, NU, DT, rng)
    amp = 1.0 / (1.0 + dns.kmag) ** (5.0 / 6.0)
    uh0 = (rng.normal(size=dns.uh.shape)
           + 1j * rng.normal(size=dns.uh.shape)) * amp
    uh0[:, 0, 0, 0] = 0.0
    dns.uh = dns.div_free(uh0) * dns.mask
    e0 = 2.0 * float(np.sum(np.abs(dns.uh) ** 2)) / N**6
    dns.uh *= np.sqrt(1.0 / max(e0, 1e-300))
    for _ in range(p4.N_STEPS):
        dns.step()
    delta = 4.0 * (2.0 * math.pi / N)
    gh = p2.sharp_filter_hat(delta)
    kk = np.arange(N // 2 + 1, dtype=float)
    rows = []
    for i_snap in range(n_snaps):
        for _ in range(10):
            dns.step()
        u = dns.phys()
        eps = dns.dissipation()
        e_spec = dns.spectrum()
        upr_code = math.sqrt(2.0 * float(np.sum(e_spec)))
        lam_code = math.sqrt(15.0 * NU * upr_code**2 / eps)
        st = field_stats(u)
        upr_text = math.sqrt(st["u2_text"])
        lam_text = math.sqrt(15.0 * NU * st["u2_text"] / eps)
        E_spec = 2.0 * float(np.sum(np.abs(dns.uh) ** 2)) / N**6
        band = (kk >= 4.0) & (kk <= 9.0) & (e_spec > 0)
        slope = float(np.polyfit(np.log(kk[band]), np.log(e_spec[band]), 1)[0])
        d = p2.diagnostics(u, gh, delta)
        coefN = p2.germano_coefficients(u, gh)
        ng = d["NG"]
        row = {"snap": i_snap, "eps": eps,
               "re_code": upr_code * lam_code / NU,
               "re_text": upr_text * lam_text / NU,
               "slope_band49": slope,
               "E_spec_over_phys": E_spec / st["E_phys"],
               "NG0": ng, "N1": coefN["N1"],
               "kappa_filt": d["kappa_filt"], "s3_filt": d["s3_filt"],
               "r_b": B_CONST * coefN["N1"] / ng if ng != 0 else float("nan"),
               **{k: st[k] for k in ("S3_raw", "trS3", "omSo", "s1_3",
                                      "c1_betchov34", "c2_trS3_over_s13",
                                      "c3_neg_omSo_over_s13", "iso_s1sq",
                                      "iso_om2_vs_2S2F")}}
        # D_NL / D_VIS directional derivatives (per unit time)
        nl_ph = np.fft.irfftn(dns.nl(np.fft.rfftn(u, axes=(1, 2, 3))),
                              s=(N,) * 3, axes=(1, 2, 3))
        scale = math.sqrt(st["E_phys"]) / max(math.sqrt(
            float(np.mean(np.sum(nl_ph * nl_ph, axis=0)))), 1e-300)
        h = 1e-3 * scale
        row["D_NL"] = (p2.diagnostics(u + h * nl_ph, gh, delta)["NG"] - ng) / h
        tau = 0.05
        u_vis = np.fft.irfftn(dns.uh * np.exp(-NU * dns.k2e * tau),
                              s=(N,) * 3, axes=(1, 2, 3))
        row["D_VIS"] = (p2.diagnostics(u_vis, gh, delta)["NG"] - ng) / tau
        # clock: N1^sol / N1^unif
        w_raw = p2.b_transform(u, 0.0)[1]["w"]
        om = np.empty_like(u)
        om[0] = np.fft.irfftn(1j * (KY[:N, :N, :N // 2 + 1] * np.fft.rfftn(u[2], axes=(0, 1, 2))
                                   - KZ[:N, :N, :N // 2 + 1] * np.fft.rfftn(u[1], axes=(0, 1, 2))),
                              s=(N, N, N), axes=(0, 1, 2))
        om[1] = np.fft.irfftn(1j * (KZ[:N, :N, :N // 2 + 1] * np.fft.rfftn(u[0], axes=(0, 1, 2))
                                   - KX[:N, :N, :N // 2 + 1] * np.fft.rfftn(u[2], axes=(0, 1, 2))),
                              s=(N, N, N), axes=(0, 1, 2))
        om[2] = np.fft.irfftn(1j * (KX[:N, :N, :N // 2 + 1] * np.fft.rfftn(u[1], axes=(0, 1, 2))
                                   - KY[:N, :N, :N // 2 + 1] * np.fft.rfftn(u[0], axes=(0, 1, 2))),
                              s=(N, N, N), axes=(0, 1, 2))
        om0 = math.sqrt(float(np.mean(np.sum(om * om, axis=0))))
        w0 = np.cross(om, u, axis=0) / om0
        row["N1_sol"] = n1_of(u, leray(w_raw), gh)
        row["N1_unif"] = n1_of(u, leray(w0), gh)
        # Galilean linearity on selected snapshots
        if i_snap in (4, 12, 20):
            up1 = math.sqrt(st["u2_text"])
            row["galilean"] = {f"{mlt:g}": p2.germano_coefficients(
                np.stack([u[0] + mlt * up1, u[1], u[2]]), gh)["N1"]
                for mlt in (-1.0, 1.0, 2.0)}
        rows.append(row)
    for i in range(1, len(rows)):
        rows[i]["dNG_dt"] = (rows[i]["NG0"] - rows[i - 1]["NG0"]) / (10.0 * DT)
    return rows


def summarise(rows):
    out = {}
    for key in ("NG0", "N1", "N1_sol", "N1_unif", "S3_raw", "c1_betchov34",
                "c2_trS3_over_s13", "c3_neg_omSo_over_s13", "iso_s1sq",
                "iso_om2_vs_2S2F", "re_code", "re_text", "slope_band49",
                "E_spec_over_phys", "kappa_filt", "r_b", "D_NL", "D_VIS"):
        vals = [r[key] for r in rows if key in r]
        out[key + "_mean"] = float(np.mean(vals))
        out[key + "_std"] = float(np.std(vals))
    out["NG0_forward_fraction"] = float(np.mean([r["NG0"] > 0 for r in rows]))
    dng = np.array([r["dNG_dt"] for r in rows if "dNG_dt" in r])
    dnl = np.array([r["D_NL"] for r in rows if "D_NL" in r])[1:]
    dvis = np.array([r["D_VIS"] for r in rows if "D_VIS" in r])[1:]
    tot = dnl + dvis
    out["fluxbalance_mismatch_frac"] = float(np.mean(np.abs(dng - tot)) /
                                             max(np.mean(np.abs(dng)), 1e-300))
    out["fluxbalance_corr"] = float(np.corrcoef(dng, tot)[0, 1])
    clock = [r["N1_sol"] / r["N1_unif"] for r in rows if abs(r["N1_unif"]) > 1e-30]
    out["clock_N1sol_over_N1unif_mean"] = float(np.mean(clock))
    gal_lin = []
    for r in rows:
        if "galilean" in r:
            g = r["galilean"]
            us = np.array([-1.0, 1.0, 2.0])
            ns = np.array([g["-1"], g["1"], g["2"]])
            fit = np.polyfit(us, ns, 1)
            gal_lin.append(float(np.max(np.abs(ns - np.polyval(fit, us))) /
                                 max(np.max(np.abs(ns)), 1e-300)))
    out["galilean_max_lin_residual"] = float(np.max(gal_lin)) if gal_lin else None
    return out


def main() -> int:
    skip_stream = os.environ.get("BB27_SKIP_STREAM", "") == "1"
    payload = {
        "program": "P27_engine_audit_g0",
        "title": ("G0 engine audit: DNS.nl vs the exact dealiased Leray term, "
                  "and the S5 before/after diagnostic table"),
        "date": "2026-12-14",
        "parameters": {"grid": N, "nu": NU, "dt": DT, "seed_stream": 424246,
                       "snapshots": 24, "delta": "4 dx sharp",
                       "fix": "quadrants + (npad/n)^3 normalisation (DNSfix subclass)"},
        "engine_audit": audit_engine(),
    }
    if not skip_stream:
        rows_o = run_stream(fix=False)
        rows_f = run_stream(fix=True)
        payload["stream_original"] = {"summary": summarise(rows_o), "rows": rows_o}
        payload["stream_fixed"] = {"summary": summarise(rows_f), "rows": rows_f}
        s_f = payload["stream_fixed"]["summary"]
        s_o = payload["stream_original"]["summary"]
    else:
        s_f, s_o = {}, {}
    gates = {
        "E1_fixed_taylor_green_relerr":
            payload["engine_audit"]["fixed_taylor_green_relerr"] < 1e-4,
        "E1_fixed_random_relerr":
            payload["engine_audit"]["fixed_random_relerr"] < 1e-4,
        "E1_orig_taylor_green_machine_zero":
            payload["engine_audit"]["orig_taylor_green_ratio"] < 1e-6,
        "G1_quadrant_factor_exact":
            abs(payload["engine_audit"]["quadfix_only_ratio"] - (2 / 3) ** 3) < 1e-6,
    }
    if not skip_stream:
        gates["E2_betchov1_fixed"] = abs(s_f["c1_betchov34_mean"] - 1.0) < 1e-4
        gates["E2_betchov2_fixed"] = (0.9 <= s_f["c3_neg_omSo_over_s13_mean"] /
                                      17.5 <= 1.1)
        gates["E3_fluxbalance_fixed"] = s_f["fluxbalance_mismatch_frac"] <= 0.15
        gates["E4_re_factor_six"] = abs(
            s_f["re_code_mean"] /
            (s_f["re_text_mean"] * s_f["E_spec_over_phys_mean"]) - 6.0) / 6.0 < 0.02
        gates["G10_clock_fixed"] = 0.85 <= s_f["clock_N1sol_over_N1unif_mean"] <= 1.05
        gates["G9_galilean_linearity"] = s_f["galilean_max_lin_residual"] < 0.02
    payload["gates"] = {k: bool(v) for k, v in gates.items()}
    payload["all_pass"] = bool(all(gates.values()))
    payload["integrity"] = {"sha256_of_code": hashlib.sha256(
        open(os.path.abspath(__file__), "rb").read()).hexdigest()}
    out_dir = os.environ.get("BB_OUT_DATA") or os.path.join(
        os.path.dirname(HERE), "data")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, OUT_NAME)
    with open(out, "w") as fh:
        json.dump(payload, fh, indent=1)
        fh.write("\n")
    print("gates:", json.dumps(payload["gates"], indent=1))
    print("all_pass:", payload["all_pass"])
    print("wrote", out)
    return 0 if payload["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
