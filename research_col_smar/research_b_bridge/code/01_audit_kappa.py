"""P1-A: audit protocol for the Smagorinsky moment closure (kappa_S).

Research No.1 of the b-bridge program. Audits the step
    <|Sbar|^3>  ->  <|Sbar|^2>^(3/2)          (implicit kappa_S = 1)
inside the P1/P3 chain, derives the corrected master relation
    C_s = 1 / (pi (3 C_K/2)^(3/4) sqrt(kappa_S)),
computes the exact Gaussian benchmark kappa_S^G (closed form), and measures
kappa_S on the pinned P5C tensor snapshots (DNS Taylor-Green t=6 and the
random-phase Gaussian reference).

Conventions are those of research_col_smar (README section 12):
  * E(k) kinetic convention, int E dk = (1/2) <u^2>;
  * |Sbar| = (2 Sbar_ij Sbar_ij)^(1/2), so <|Sbar|^2> = <d_j u_i d_j u_i>
    = 2 int k^2 E dk for a sharp cutoff k_c = pi/Delta;
  * eps_sgs = (C_s Delta)^2 <|Sbar|^3>  (exact algebra, single factor 2
    absorbed by |Sbar|^2 = 2 S_ij S_ij).

Placement: any of research_b_bridge/code/, research_col_smar/code/python/,
research_col_smar/analytical_derivation/ — the master-track results
directory holding the pinned P5C tensor dumps is located by an upward
search (see locate_results_dir), or point B_BRIDGE_RESULTS at it.
Run from anywhere.
"""
from __future__ import annotations

import hashlib
import json
import math
import os

import numpy as np

CK_SREENIVASAN = 1.50
CS_LILLY = 0.17326
NGRID_REF = 48  # P5C tensor snapshots are 48^3


def master_cs(ck: float, kappa_s: float = 1.0) -> float:
    """Corrected master relation: C_s = 1/(pi (3 C_K/2)^(3/4) sqrt(kappa_S)).

    kappa_S = <|Sbar|^3> / <|Sbar|^2>^(3/2)  is the intermittency of the
    filtered strain amplitude; kappa_S >= 1 with equality iff |Sbar| is
    (ensemble-)constant.  kappa_S = 1 reproduces sk_core.lilly_cs exactly.
    """
    return 1.0 / (math.pi * (1.5 * ck) ** 0.75 * math.sqrt(kappa_s))


def kappa_s_gaussian_exact() -> float:
    """Exact kappa_S of a Gaussian incompressible isotropic field.

    Derivation (audit note section 4): for a Gaussian field with
    G_L = <(d_1 u_1)^2>,
      Var(S_ii) = G_L,  Cov(S_11, S_22) = -G_L/2   (traceless diagonal triple),
      Var(S_ij) = (3/4) G_L  (i < j, mutually independent),
      |S|^2 = 2 D + 4 O with  D = (3/2) G_L chi^2_2,  O = (3/4) G_L chi^2_3
      =>  |S|^2 = 3 G_L chi^2_5   (exactly 5 degrees of freedom).
    Hence kappa_S^G = <chi_5^3>/<chi_5^2>^(3/2)
                    = 2^(3/2) Gamma(4) / (Gamma(5/2) 5^(3/2)) = 1.14184...
    """
    return 2.0**1.5 * math.gamma(4.0) / (math.gamma(2.5) * 5.0**1.5)


def kappa_s_gaussian_monte_carlo(n: int = 4_000_000, seed: int = 7) -> float:
    """Monte-Carlo cross-check of the weighted-chi2 decomposition."""
    rng = np.random.default_rng(seed)
    s2 = 3.0 * (rng.standard_normal((2, n)) ** 2).sum(axis=0) \
        + 3.0 * (rng.standard_normal((3, n)) ** 2).sum(axis=0)
    sabs = np.sqrt(s2)
    return float(np.mean(sabs**3) / np.mean(s2) ** 1.5)


def kappa_s_from_tensors(t: np.ndarray) -> dict:
    """kappa_S and isotropy diagnostics from a strain/vorticity tensor field.

    t has shape (..., 9) with channels
    [Sxx, Syy, Szz, Sxy, Sxz, Syz, wx, wy, wz]
    (P5C layout: strain_and_vorticity(u).transpose(1, 2, 3, 0)).
    """
    s2 = (2.0 * (t[..., 0] ** 2 + t[..., 1] ** 2 + t[..., 2] ** 2)
          + 4.0 * (t[..., 3] ** 2 + t[..., 4] ** 2 + t[..., 5] ** 2))
    sabs = np.sqrt(s2)
    g_l = float(np.mean(t[..., 0] ** 2))
    return {
        "kappa_S": float(np.mean(sabs**3) / np.mean(s2) ** 1.5),
        "strain2_mean": float(np.mean(s2)),
        "G_L": g_l,
        "isotropy_off_over_diag": float(np.mean(t[..., 3] ** 2) / g_l),
        "strain2_over_15GL": float(np.mean(s2) / (15.0 * g_l)),
    }


def locate_results_dir() -> str:
    """Locate the master-track results directory holding the pinned P5C
    tensor dumps, independently of the script's placement.

    Supported placements (search walks upward from this file):
      * research_b_bridge/code/           (this module's code folder)
      * research_col_smar/code/python/    (the master-track copy)
      * research_col_smar/analytical_derivation/  (docstring placement)
    The first ancestor directory containing
    results/p5c_tensors_{dns,gauss}.f64 wins.
    """
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(10):
        cand = os.path.join(d, "results")
        if (os.path.isfile(os.path.join(cand, "p5c_tensors_dns.f64"))
                and os.path.isfile(os.path.join(cand, "p5c_tensors_gauss.f64"))):
            return cand
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    raise FileNotFoundError(
        "p5c_tensors_{dns,gauss}.f64 not found in any ancestor results/ "
        "directory; produce them by the P5c ensemble run of "
        "research_col_smar/code/python/ or point B_BRIDGE_RESULTS at them")


def main() -> int:
    env = os.environ.get("B_BRIDGE_RESULTS")
    results = env if env and os.path.isdir(env) else locate_results_dir()
    tensors_dns = os.path.join(results, "p5c_tensors_dns.f64")
    tensors_gau = os.path.join(results, "p5c_tensors_gauss.f64")

    ck = CK_SREENIVASAN
    kappa_exact = kappa_s_gaussian_exact()
    kappa_mc = kappa_s_gaussian_monte_carlo()

    t_dns = np.fromfile(tensors_dns, dtype=np.float64).reshape(
        NGRID_REF, NGRID_REF, NGRID_REF, 9)
    t_gau = np.fromfile(tensors_gau, dtype=np.float64).reshape(
        NGRID_REF, NGRID_REF, NGRID_REF, 9)
    m_dns = kappa_s_from_tensors(t_dns)
    m_gau = kappa_s_from_tensors(t_gau)

    protocol = {
        "program": "P1A_kappa_audit",
        "title": "Audit of the Smagorinsky moment closure: the hidden kappa_S",
        "date": "2026-12-10",
        "conventions": {
            "spectrum": "E(k) = C_K eps^(2/3) k^(-5/3) (kinetic convention)",
            "strain_norm": "|Sbar| = (2 Sbar_ij Sbar_ij)^(1/2)",
            "sgs_dissipation": "eps_sgs = (C_s Delta)^2 <|Sbar|^3> (exact)",
            "sharp_cutoff": "k_c = pi / Delta",
            "kappa_S": "<|Sbar|^3> / <|Sbar|^2>^(3/2), >= 1",
        },
        "audited_sites": {
            "sk_core.lilly_cs": {
                "file": "research_col_smar/code/python/sk_core.py",
                "issue": "docstring says 'quasi-Gaussian mean' but the "
                         "closed form implements kappa_S = 1 (a "
                         "delta-distributed |Sbar|), which is neither the "
                         "Gaussian value nor a justified closure",
            },
            "p3_synthetic_apriori.cs_implied": {
                "file": "research_col_smar/code/python/p3_synthetic_apriori.py",
                "issue": "cs_implied = eps^(1/2)/(Delta <|Sbar|^2>^(3/4)) "
                         "uses the second moment where the exact "
                         "flux-matching needs <|Sbar|^3>^(1/2); the P3 "
                         "'verification' cancels kappa_S by construction",
            },
        },
        "corrected_master_relation": {
            "formula": "C_s = 1 / (pi (3 C_K/2)^(3/4) sqrt(kappa_S))",
            "reduces_to_repo": "kappa_S = 1 gives sk_core.lilly_cs exactly",
        },
        "reference_point": {
            "C_K": ck,
            "C_s_kappa1": master_cs(ck, 1.0),
            "C_s_lilly_1966": CS_LILLY,
            "abs_diff": abs(master_cs(ck, 1.0) - CS_LILLY),
        },
        "gaussian_benchmark": {
            "kappa_S_exact": kappa_exact,
            "kappa_S_monte_carlo": kappa_mc,
            "mc_rel_err": abs(kappa_mc - kappa_exact) / kappa_exact,
            "closed_form": "2^(3/2) Gamma(4) / (Gamma(5/2) 5^(3/2))",
            "chi2_dof": 5,
        },
        "measured_on_pinned_tensors": {
            "grid": NGRID_REF,
            "dns_taylor_green_t6": m_dns,
            "gaussian_random_phase": m_gau,
            "gaussian_isotropy_note":
                "<Sxy^2>/<Sxx^2> = 0.75 and <|S|^2>/(15 G_L) = 1 expected "
                "for an isotropic Gaussian field; deviations reflect shell "
                "binning (same 3-20% band as the P3 strain identity)",
            "dns_caveat":
                "Taylor-Green at t=6 is still coherent and anisotropic "
                "(<Sxy^2>/<Sxx^2> = 0.20), so kappa_S^DNS mixes "
                "intermittency with anisotropy; it is a demonstration that "
                "the kappa_S machinery works on real fields, not a "
                "universal value",
        },
        "corrected_constants": {
            "C_s_at_kappa_1": master_cs(ck, 1.0),
            "C_s_at_kappa_gaussian_exact": master_cs(ck, kappa_exact),
            "C_s_at_kappa_gaussian_measured": master_cs(ck, m_gau["kappa_S"]),
            "C_s_at_kappa_dns_measured": master_cs(ck, m_dns["kappa_S"]),
        },
        "p3_proxy_bias": {
            "proxy_over_true": math.sqrt(m_gau["kappa_S"]),
            "pinned_p3_implied_cs_d25_sharp": 0.16994,
            "third_moment_corrected": 0.16994 / math.sqrt(m_gau["kappa_S"]),
        },
        "integrity": {
            "sha256_of_code": hashlib.sha256(
                open(os.path.abspath(__file__), "rb").read()).hexdigest(),
        },
    }

    out = os.path.join(results, "p1a_kappa_audit.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(protocol, fh, indent=2, ensure_ascii=False, sort_keys=True)
        fh.write("\n")

    print(f"[P1-A] kappa_S^G exact = {kappa_exact:.6f}, "
          f"MC = {kappa_mc:.6f} (rel err {abs(kappa_mc-kappa_exact)/kappa_exact:.1e})")
    print(f"[P1-A] measured: DNS(TG t6) = {m_dns['kappa_S']:.4f}, "
          f"Gaussian = {m_gau['kappa_S']:.4f}")
    print(f"[P1-A] C_s: kappa=1 -> {master_cs(ck):.5f}, "
          f"kappa^G -> {master_cs(ck, kappa_exact):.5f}, "
          f"kappa^DNS -> {master_cs(ck, m_dns['kappa_S']):.5f}")
    print(f"[P1-A] wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
