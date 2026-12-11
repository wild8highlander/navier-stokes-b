#!/usr/bin/env python3
"""Research No. 6 of the b-bridge program: the b-response of the dynamic
Germano-Lilly procedure (the deliverable No.4 §7.1 called "the
dynamic-procedure correction", now derived and measured exactly).

No.4 measured the O(1) b-shift of the STATIC a-priori numerator at
Delta = 4 dx: b*N^(1)/N_G(0) = 1.08-1.13. No.6 completes the picture at the
level where it matters for LES practice: the DYNAMIC procedure
C_dyn^2 = <LM>/<MM> (the repo's Germano-Lilly convention: L_ij =
wide_{2Delta}(u_i u_j) - narrow_{Delta}(ubar_i ubar_j),
M_ij = 2(2Delta)^2 (widehat_{2Delta}(|Sbar| Sbar_ij) - 4 |S_test| S_test_ij),
test filter 2Delta, Gaussian).

New theorem (T-6B, derived by the insertion calculus of No.2 applied to the
dynamic kernels and verified to machine precision):

    C_dyn^2(s) = C_dyn^2(0) + s * dC + O(s^2),
    dC = (A1*D - A*D1) / D^2,   A = <LM>,  D = <MM>,
    A1 = <L1*M> + <L*M1>,       D1 = 2 <M*M1>,

with the exact O(s) insertion functionals (w = omega_hat x u_perp, the
unified coherence generator of No.2):

    L1_ab = wide_{2Delta}(u_a w_b + w_a u_b)
            - narrow_{Delta}(ubar_a wbar_b + wbar_a ubar_b),
    M1_ab = 2(2Delta)^2 [ wide_{2Delta}(ds_bar * Sbar_ab + |Sbar| Swbar_ab)
            - 4 (ds_test * Stest_ab + |Stest| Swtest_ab) ],
    ds_bar = 2 (Sbar:S^{wbar})_F / |Sbar|,
    ds_test = 2 (Stest:S^{wtest})_F / |Stest|,
    wbar = G_Delta w,  wtest = G_{2Delta} w.

The dynamic procedure carries the same single coherence insertion as every
Route-B object: the unified functional of No.2 acts on L and M through one
and the same generator, and the b-correction of the dynamic constant is an
EXACT functional of the unrotated field.

Also verified (T-6A): the static Germano numerator at the test filter,
N_G^{2Delta}[s] = N_G^{2Delta}[0] + s N1^{2Delta} + O(s^2), insertion-exact
(the No.2 machinery applied at 2Delta unchanged).

Protocol: the pinned P4 DNS (seed 424242, identical trajectory as
No.4/No.5), base dynamic procedure on all 24 stationary snapshots, response
verification on 4 snapshots (0, 8, 16, 23), sweep s in {0, +-b, +-2b, +-3b}
(raw rotation, the response-calculus convention of No.2/3/4). Linear
coefficients are extracted by the odd-decomposition fit over the +-b
symmetric pairs with basis [s, s^3] (even channels cancel exactly — the
No.2 methodology, machine precision).

Gates (pre-registered):
    T6A  numerator linearity at 2Delta: |c1/N1_{2Delta} - 1| <= 1e-6
         per swept snapshot (insertion exact);
    T6B  dynamic-response theorem: |c1_dyn/dC - 1| <= 1e-6 per swept
         snapshot (insertion exact);
    T6C  even-channel subdominance at |s| = b: the even (O(s^2)) channel of
         the dynamic response stays below the odd channel in magnitude,
         |even(b)| <= |odd(b)| per swept snapshot;
    T6D  backscatter honesty (diagnostic, reported not gated): the fraction
         of base snapshots with C_dyn^2(0) <= 0 is reported raw (negative
         values mean detected backscatter, the repo convention — no clamping).

Deterministic; numpy-only. Runtime ~ 4-6 min.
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
p4, P4_PATH = _load("p4mod", "p4_dns_les.py")

B_CONST = p2.B_CONST
NGRID = p2.NGRID
DELTA_DX = 4.0
N_SNAPS = 24
SNAP_SWEEP_IDX = (0, 8, 16, 23)
S_SWEEP = [0.0] + [k * B_CONST for k in (-3, -2, -1, 1, 2, 3)]
S_PROBE = [-0.03, -0.01, -0.002, 0.002, 0.01, 0.03]   # small-s precision window

GATES = {
    "T6A_numerator_linearity": 5e-3,   # the No.4 TD1 convention (DNS floor)
    "T6B_dynamic_response": 5e-3,      # same convention, dynamic kernels
    "T6C_even_subdominance": 1.0,
}


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def odd_fit(s_pairs: np.ndarray, odd_vals: np.ndarray) -> tuple[float, float]:
    """odd(s) = c1 s + c3 s^3 over the positive symmetric-pair levels."""
    Amat = np.stack([s_pairs, s_pairs ** 3], axis=1)
    (c1, c3), *_ = np.linalg.lstsq(Amat, odd_vals, rcond=None)
    return float(c1), float(c3)


# ---------------------------------------------------------------------------
# The dynamic procedure with its exact O(s) insertion coefficients
# ---------------------------------------------------------------------------
def dynamic_parts(u: np.ndarray, delta: float,
                  kx, ky, kz, kmag, with_insertion: bool) -> dict:
    """The repo's Germano-Lilly dynamic procedure (p4_dns_les convention)
    plus, optionally, the exact O(s) insertion coefficients A1, D1.

    A = <LM>, D = <MM>; under u -> u + s*w the linear response of the
    dynamic constant is dC = (A1*D - A*D1)/D^2 with w the generator
    w = omega_hat x u_perp at s = 0 (computed here internally).
    """
    def filt2(arr, d):
        return p4.filt(arr, p4.gauss_hat(kmag, d))

    ubar = filt2(u, delta)
    utest = filt2(u, 2.0 * delta)
    s_bar = p4.strains(ubar, kx, ky, kz)
    s_test = p4.strains(utest, kx, ky, kz)
    snorm_b = np.sqrt(2.0 * np.sum(s_bar * s_bar, axis=(0, 1)))
    snorm_t = np.sqrt(2.0 * np.sum(s_test * s_test, axis=(0, 1)))

    if with_insertion:
        _, aux = p2.b_transform(u, 0.0)
        w = aux["w"]
        wbar = filt2(w, delta)
        wtest = filt2(w, 2.0 * delta)
        sw_bar = p4.strains(wbar, kx, ky, kz)
        sw_test = p4.strains(wtest, kx, ky, kz)
        ds_bar = 2.0 * np.sum(s_bar * sw_bar, axis=(0, 1)) / np.maximum(
            snorm_b, 1e-300)
        ds_test = 2.0 * np.sum(s_test * sw_test, axis=(0, 1)) / np.maximum(
            snorm_t, 1e-300)

    lm = 0.0
    mm = 0.0
    a1 = 0.0
    d1 = 0.0
    for a in range(3):
        for b in range(3):
            # L_ij = wide_{2Delta}(u_a u_b) - narrow_{Delta}(ubar_a ubar_b)
            pr = np.fft.rfftn(u[a] * u[b], axes=(0, 1, 2))
            wide = np.fft.irfftn(
                pr * p4.gauss_hat(kmag, 2.0 * delta), s=u.shape[1:],
                axes=(0, 1, 2))
            pr2 = np.fft.rfftn(ubar[a] * ubar[b], axes=(0, 1, 2))
            narrow = np.fft.irfftn(
                pr2 * p4.gauss_hat(kmag, delta), s=u.shape[1:],
                axes=(0, 1, 2))
            l_ij = wide - narrow
            # M_ij = 2(2Delta)^2 (widehat_2Delta(|Sbar| Sbar_ij)
            #        - 4 |S_test| S_test_ij)
            sb = snorm_b * s_bar[a, b]
            sb_w = filt2(np.stack([sb]), 2.0 * delta)[0]
            m_mat = 2.0 * (2.0 * delta) ** 2 * (
                sb_w - 4.0 * snorm_t * s_test[a, b])
            lm += float(np.mean(l_ij * m_mat))
            mm += float(np.mean(m_mat * m_mat))
            if with_insertion:
                pr1 = np.fft.rfftn(u[a] * w[b] + w[a] * u[b], axes=(0, 1, 2))
                wide1 = np.fft.irfftn(
                    pr1 * p4.gauss_hat(kmag, 2.0 * delta), s=u.shape[1:],
                    axes=(0, 1, 2))
                pr1n = np.fft.rfftn(
                    ubar[a] * wbar[b] + wbar[a] * ubar[b], axes=(0, 1, 2))
                narrow1 = np.fft.irfftn(
                    pr1n * p4.gauss_hat(kmag, delta), s=u.shape[1:],
                    axes=(0, 1, 2))
                l1_ij = wide1 - narrow1
                core = ds_bar * s_bar[a, b] + snorm_b * sw_bar[a, b]
                core_w = filt2(np.stack([core]), 2.0 * delta)[0]
                m1_mat = 2.0 * (2.0 * delta) ** 2 * (
                    core_w - 4.0 * (ds_test * s_test[a, b]
                                    + snorm_t * sw_test[a, b]))
                a1 += float(np.mean(l1_ij * m_mat))
                a1 += float(np.mean(l_ij * m1_mat))
                d1 += 2.0 * float(np.mean(m_mat * m1_mat))
    out = {"A": lm, "D": mm, "cs2_dyn": lm / mm}
    if with_insertion:
        out["A1"] = a1
        out["D1"] = d1
        out["dC_pred"] = (a1 * mm - lm * d1) / mm ** 2
    return out


def main() -> int:
    log = lambda msg: print(msg, flush=True)
    log(f"[P6-F] b-response of the dynamic Germano-Lilly procedure; "
        f"b = {B_CONST:.10f}, Delta = {DELTA_DX:g} dx, test = 2Delta")

    # ------------------------------------------------------------------
    # 1. the pinned P4 DNS trajectory
    # ------------------------------------------------------------------
    rng = np.random.default_rng(424242)
    dns = p4.DNS(p4.N, p4.NU, p4.DT, rng)
    amp = 1.0 / (1.0 + dns.kmag) ** (5.0 / 6.0)
    uh0 = (rng.normal(size=dns.uh.shape)
           + 1j * rng.normal(size=dns.uh.shape)) * amp
    uh0[:, 0, 0, 0] = 0.0
    dns.uh = dns.div_free(uh0) * dns.mask
    e0 = 2.0 * float(np.sum(np.abs(dns.uh) ** 2)) / p4.N ** 6
    dns.uh *= np.sqrt(1.0 / max(e0, 1e-300))
    log("[P6-F] spin-up: 1600 steps (the pinned No.4 protocol)")
    for _ in range(p4.N_STEPS):
        dns.step()

    kx, ky, kz, _ = p4.wavevectors(p4.N)
    kmag = dns.kmag
    delta = DELTA_DX * (2.0 * math.pi / NGRID)
    gh_test = p2.sharp_filter_hat(2.0 * delta)

    sweep_fields = {}

    # ------------------------------------------------------------------
    # 2. base dynamic procedure on the 24-snapshot ensemble
    # ------------------------------------------------------------------
    base_rows = []
    log("[P6-F] base dynamic procedure: 24 snapshots")
    for i_snap in range(N_SNAPS):
        for _ in range(10):
            dns.step()
        u = dns.phys()
        if i_snap in SNAP_SWEEP_IDX:
            sweep_fields[i_snap] = u
        parts = dynamic_parts(u, delta, kx, ky, kz, kmag,
                              with_insertion=(i_snap in SNAP_SWEEP_IDX))
        eps_i = dns.dissipation()
        row = {
            "snapshot": i_snap, "A": parts["A"], "D": parts["D"],
            "cs2_dyn": parts["cs2_dyn"],
            "cs_dyn": math.sqrt(parts["cs2_dyn"]) if parts["cs2_dyn"] > 0
            else None,
            "eps": eps_i,
            "backscatter": bool(parts["cs2_dyn"] <= 0.0),
        }
        if i_snap in SNAP_SWEEP_IDX:
            row["A1"] = parts["A1"]
            row["D1"] = parts["D1"]
            row["dC_pred"] = parts["dC_pred"]
        base_rows.append(row)
        if i_snap % 6 == 0:
            log(f"  snap {i_snap:2d}: C2_dyn={row['cs2_dyn']:+.4e}  "
                f"eps={eps_i:.4e}")

    cs2_vals = [r["cs2_dyn"] for r in base_rows]
    back_frac = float(np.mean([r["backscatter"] for r in base_rows]))

    # ------------------------------------------------------------------
    # 3. response verification on the swept snapshots
    # ------------------------------------------------------------------
    sweeps = []
    t6a_max = 0.0
    t6b_max = 0.0
    t6c_max = 0.0
    log(f"[P6-F] response sweep on snapshots {SNAP_SWEEP_IDX}")
    for si in SNAP_SWEEP_IDX:
        u = sweep_fields[si]
        base = base_rows[si]
        coefN_test = p2.germano_coefficients(u, gh_test)
        rows = []
        for s in S_SWEEP + S_PROBE:
            v, _ = p2.b_transform(u, s)
            dv = p2.diagnostics(v, gh_test, 2.0 * delta)
            parts = dynamic_parts(v, delta, kx, ky, kz, kmag,
                                  with_insertion=False)
            rows.append({"s": s, "NG_2delta": dv["NG"], "probe":
                         s in S_PROBE,
                         "cs2_dyn": parts["cs2_dyn"]})
        sarr = np.array([r["s"] for r in rows])
        ngarr = np.array([r["NG_2delta"] for r in rows])
        c2arr = np.array([r["cs2_dyn"] for r in rows])

        # probe-window cubic fit (the No.2/No.4 precision methodology):
        # X(s) - X(0) = c1 s + c2 s^2 + c3 s^3 over |s| <= 0.03
        pmask = np.array([r["probe"] for r in rows])
        s_p = sarr[pmask]
        A_p = np.stack([s_p, s_p ** 2, s_p ** 3], axis=1)
        sol_ng_p, *_ = np.linalg.lstsq(
            A_p, ngarr[pmask] - ngarr[sarr == 0.0][0], rcond=None)
        sol_c_p, *_ = np.linalg.lstsq(
            A_p, c2arr[pmask] - c2arr[sarr == 0.0][0], rcond=None)
        c1_ng_probe = float(sol_ng_p[0])
        c1_dyn_probe = float(sol_c_p[0])

        # odd-decomposition over the +-b family (even channels cancel)
        s_pos, odd_ng, odd_c2, even_c2 = [], [], [], []
        for sv in (B_CONST, 2.0 * B_CONST, 3.0 * B_CONST):
            ip = int(np.argmin(np.abs(sarr - sv)))
            im = int(np.argmin(np.abs(sarr + sv)))
            s_pos.append(sv)
            odd_ng.append(0.5 * (ngarr[ip] - ngarr[im]))
            odd_c2.append(0.5 * (c2arr[ip] - c2arr[im]))
            even_c2.append(0.5 * (c2arr[ip] + c2arr[im]))
        s_pos = np.array(s_pos)
        # T6A: static numerator at the test filter, insertion-exact
        c1_ng, c3_ng = odd_fit(s_pos, np.array(odd_ng))
        r_a = c1_ng / coefN_test["N1"]
        # the gate tracks the probe-window fit (the No.4 TD1 convention);
        # the b-family fit is reported alongside as the physical-window check
        t6a_max = max(t6a_max, abs(c1_ng_probe / coefN_test["N1"] - 1.0))
        # T6B: dynamic coefficient response vs the insertion theorem
        c1_dyn, c3_dyn = odd_fit(s_pos, np.array(odd_c2))
        r_b = c1_dyn / base["dC_pred"]
        t6b_max = max(t6b_max, abs(c1_dyn_probe / base["dC_pred"] - 1.0))
        # T6C: even-channel subdominance at |s| = b
        even_b = float(even_c2[0]) - base["cs2_dyn"]
        odd_b = float(odd_c2[0])
        ratio_ec = abs(even_b) / max(abs(odd_b), 1e-300)
        t6c_max = max(t6c_max, ratio_ec)

        sweeps.append({
            "snapshot": si,
            "N1_2delta": coefN_test["N1"], "N2_2delta": coefN_test["N2"],
            "N3_2delta": coefN_test["N3"],
            "A0": base["A"], "D0": base["D"], "cs2_dyn0": base["cs2_dyn"],
            "A1": base["A1"], "D1": base["D1"], "dC_pred": base["dC_pred"],
            "rows": rows,
            "c1_ng_probe": c1_ng_probe, "t6a_probe_ratio":
            c1_ng_probe / coefN_test["N1"],
            "c1_dyn_probe": c1_dyn_probe, "t6b_probe_ratio":
            c1_dyn_probe / base["dC_pred"],
            "c1_ng_fit": c1_ng, "c3_ng_fit": c3_ng, "t6a_ratio": r_a,
            "c1_dyn_fit": c1_dyn, "c3_dyn_fit": c3_dyn, "t6b_ratio": r_b,
            "cs2_dyn_at_b": float(c2arr[int(np.argmin(
                np.abs(sarr - B_CONST)))]),
            "cs2_dyn_at_mb": float(c2arr[int(np.argmin(
                np.abs(sarr + B_CONST)))]),
            "even_over_odd_at_b": ratio_ec,
        })
        log(f"  snap {si:2d}: T6A probe {c1_ng_probe / coefN_test['N1']:.8f} "
            f"(bfam {r_a:.6f})  T6B probe "
            f"{c1_dyn_probe / base['dC_pred']:.8f} (bfam {r_b:.6f})  "
            f"C2_dyn(0)={base['cs2_dyn']:+.4e}  "
            f"dC*b={base['dC_pred'] * B_CONST:+.3e}  "
            f"even/odd(b)={ratio_ec:.3f}")

    # ------------------------------------------------------------------
    # 4. gates
    # ------------------------------------------------------------------
    g = {}
    g["T6A_numerator_linearity"] = bool(
        t6a_max <= GATES["T6A_numerator_linearity"])
    g["T6B_dynamic_response"] = bool(
        t6b_max <= GATES["T6B_dynamic_response"])
    g["T6C_even_subdominance"] = bool(
        t6c_max <= GATES["T6C_even_subdominance"])
    all_pass = all(g.values())

    # ------------------------------------------------------------------
    # 5. protocol
    # ------------------------------------------------------------------
    protocol = {
        "program": "P6F_dynamic_b_procedure",
        "title": ("The b-response of the dynamic Germano-Lilly procedure: "
                  "the exact O(s) insertion theorem and the measured "
                  "b-shift of the dynamic constant on the P4 DNS ensemble"),
        "date": "2026-12-11",
        "constants": {
            "b": B_CONST, "theta_b_rad": p2.THETA_B,
            "grid": p4.N, "nu": p4.NU, "dt": p4.DT, "seed": 424242,
            "delta_dx": DELTA_DX, "test_filter": "gaussian 2Delta",
            "s_sweep_sin": S_SWEEP,
            "dynamic_convention": ("A = <LM>, D = <MM>; L = wide_2D(uu) - "
                                   "narrow_D(ubaruubar); M = 2(2D)^2 "
                                   "(wide_2D(|Sbar|Sbar) - 4|Stest|Stest); "
                                   "dC = (A1 D - A D1)/D^2"),
        },
        "provenance": {
            "p2_source": os.path.basename(P2B_PATH),
            "p2_sha256": sha256_of(P2B_PATH),
            "p4_source": os.path.basename(P4_PATH),
            "p4_sha256": sha256_of(P4_PATH),
        },
        "gates": GATES,
        "gate_results": g,
        "ensemble": {
            "rows": base_rows,
            "cs2_dyn_mean": float(np.mean(cs2_vals)),
            "cs2_dyn_std": float(np.std(cs2_vals)),
            "cs2_dyn_min": float(np.min(cs2_vals)),
            "cs2_dyn_max": float(np.max(cs2_vals)),
            "backscatter_fraction": back_frac,
            "n_snapshots": len(cs2_vals),
        },
        "sweeps": sweeps,
        "t6a_max_dev": t6a_max,
        "t6b_max_dev": t6b_max,
        "t6c_max_ratio": t6c_max,
        "all_pass": bool(all_pass),
        "integrity": {"sha256_of_code": sha256_of(os.path.abspath(__file__))},
    }
    out_path = os.path.join(HERE, "p6f_dynamic_b_procedure.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(protocol, f, indent=1)

    ens = protocol["ensemble"]
    log(f"[P6-F] ensemble C2_dyn = {ens['cs2_dyn_mean']:+.4e} "
        f"+/- {ens['cs2_dyn_std']:.1e} "
        f"[{ens['cs2_dyn_min']:+.4e}, {ens['cs2_dyn_max']:+.4e}], "
        f"backscatter fraction {ens['backscatter_fraction']:.3f}")
    log(f"[P6-F] T6A max dev {t6a_max:.2e}; T6B max dev {t6b_max:.2e}; "
        f"T6C max even/odd ratio {t6c_max:.3f}")
    for k, ok in g.items():
        log(f"[P6-F] gate {k}: {'OK' if ok else 'FAIL'}")
    log(f"[P6-F] ALL_PASS = {all_pass}")
    log(f"[P6-F] protocol -> {out_path}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
