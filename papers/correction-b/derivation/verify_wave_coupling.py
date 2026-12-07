#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_wave_coupling.py — Paper 3 (wave coupling), verified.

The December-2026 second review demanded precision in five places; this
script executes every exact number of Paper 3
(wave_coupling.tex, this folder) at 50 digits (mpmath):

  * the chord algebra of the triad on the orbit circle: 1 + w + w^2 = 0
    (the review's identity, exact), the three consecutive chords telescope
    to zero net displacement (a (3,3) cycle cannot drift, cannot brake), the
    two-chord displacement R(w^2-1): modulus exactly sqrt(3) R at -150 deg
    with a purely vertical middle chord -sqrt(3) i R ("up or down");
  * the three competing drift readings of b (the review's final question on
    the tangency vs the chord sum): T1 b = 0.0624 (tangency: the orbit
    passes through the axis), T2 sqrt(3) b = 0.108 (the two-chord
    displacement), T3 (sqrt(3)/2) b = 0.054 (its vertical part) — pairwise
    distinct, separated by one DNS measurement (P6);
  * the DERIVED chain exponent alpha = 1/(2 + sqrt(3)/pi) = 0.39195 (from
    the dual time convention alone) and the pre-registered chain table
    1 - cos^(alpha N) theta_b against the parallel -0.195% (any N);
  * the coupling algebra: the reviewer's normalization
    C_K = c_Gamma^2/(2 pi)^(10/3) recorded as the exact inversion
    c_Gamma = (2 pi)^(5/3) sqrt(C_K) = 26.203 at C_K = 1.5 (round-trip at
    machine zero; status OPEN as a measurement — O1), the U4 bridge
    consistency, the Biot–Savart side coupling Gamma/(2 pi d) with its
    halving linearity, and the bare triad benchmark 1/(8 pi^3);
  * the b(r,c) family and the topology-mix examples (+3.33% / +6.67%),
    Version A shifts of C_K^obs and C_s^obs.

JSON: wave_coupling.json (next to this script).
"""
import json
from pathlib import Path

import mpmath as mp

mp.mp.dps = 50

HERE = Path(__file__).resolve().parent
OUT = HERE / "wave_coupling.json"

results = {}

# ---------------------------------------------------------------------------
# BLOCK 1 — the chord algebra on the orbit circle (exact)
# ---------------------------------------------------------------------------
PI = mp.pi
S3 = mp.sqrt(3)
R = mp.mpf(1)

b = R / (4 * PI * R + 2 * S3 * R)
REPO_DIGITS = "0.062381194121028227546339671639402081186993306823604"
b_str = mp.nstr(b, 50)

w = mp.e ** (2j * PI / 3)          # the triad rotation omega = e^{2i pi/3}

results["constant"] = {
    "b = 1/(4 pi + 2 sqrt(3))": b_str,
    "repo_pinned_digits": REPO_DIGITS,
    "exact_match_with_repo": b_str[:49] == REPO_DIGITS[:49],
}

# 1 + w + w^2 = 0 (the review quoted the 3e-16 floating residual; mpmath at
# 50 digits gives the true machine-zero residual of the complex sum)
res_onesum = abs(1 + w + w**2)
results["omega_identity"] = {
    "1 + w + w^2 = 0, |residual|": mp.nstr(res_onesum, 5),
    "note": "exact identity; the review's 3e-16 was double-precision noise",
}

# the three consecutive vertex-to-vertex chords: R(w-1), R(w^2-w), R(1-w^2)
chord1 = w - 1
chord2 = w**2 - w
chord3 = 1 - w**2
net3 = chord1 + chord2 + chord3
results["three_chords"] = {
    "net displacement of three consecutive chords (over R)": mp.nstr(abs(net3), 5),
    "telescoping identity": "R(w-1) + R(w^2-w) + R(1-w^2) = R((w^3-1) - ... ) = 0",
    "consequence": "a (3,3) cycle has ZERO net displacement of the orbit centre: "
                   "no drift, no braking (the drift reading kills (3,3) internally)",
    "exact": str(abs(net3) < mp.mpf(10) ** -49),
}

# the two consecutive chords: R(w^2 - 1)
pair = w**2 - 1
results["two_chords"] = {
    "modulus over R": mp.nstr(abs(pair), 50),
    "expected sqrt(3)": mp.nstr(S3, 50),
    "exact modulus": str(abs(abs(pair) - S3) < mp.mpf(10) ** -49),
    "real part over R": mp.nstr(pair.real, 20),
    "imaginary part over R": mp.nstr(pair.imag, 20),
    "argument deg": mp.nstr(mp.arg(pair) * 180 / PI, 14),
    "middle chord w^2 - w": mp.nstr(chord2, 20),
    "middle chord purely vertical": str(abs(chord2.real) < mp.mpf(10) ** -49),
    "consequence": "two chords end at the third vertex ('the other side of the "
                   "trunk') with net displacement sqrt(3) R at -150 deg; the "
                   "middle chord is purely vertical: the charter's 'up or down'",
}

# ---------------------------------------------------------------------------
# BLOCK 2 — the three competing drift readings (T1 / T2 / T3)
# ---------------------------------------------------------------------------
T1 = b
T2 = S3 * b
T3 = S3 / 2 * b
results["drift_candidates"] = {
    "T1 tangency (orbit passes through the axis)": mp.nstr(T1, 50),
    "T2 chord sum (two-chord displacement over path)": mp.nstr(T2, 50),
    "T3 vertical part of the chord sum over path": mp.nstr(T3, 50),
    "T2 / T1": mp.nstr(T2 / T1, 20) + " (= sqrt(3))",
    "T3 / T1": mp.nstr(T3 / T1, 20) + " (= sqrt(3)/2)",
    "pairwise distinct": str(
        abs(T2 - T1) > mp.mpf("0.01") and abs(T3 - T1) > mp.mpf("0.005")
        and abs(T3 - T2) > mp.mpf("0.01")),
    "status": "three exact, mutually exclusive readings; which one nature "
              "realizes is prediction P6 (DNS tracers: drift of the orbit "
              "centre per cycle over the mean particle speed)",
}

# the drift ratios as shares of the cycle path (exact re-derivation)
P_over_R = 4 * PI + 2 * S3
results["drift_ratio_check"] = {
    "two-chord displacement / path": mp.nstr(abs(pair) * R / (P_over_R * R), 50),
    "= sqrt(3) * b": mp.nstr(S3 * b, 50),
    "vertical part / path": mp.nstr(abs(pair.imag) * R / (P_over_R * R), 50),
    "= (sqrt(3)/2) * b": mp.nstr(S3 / 2 * b, 50),
}

# ---------------------------------------------------------------------------
# BLOCK 3 — the derived exponent and the pre-registered chain table
# ---------------------------------------------------------------------------
T_ratio = 2 + S3 / PI                      # T_cyc / T (turnover periods per cycle)
alpha = 1 / T_ratio
theta_b = mp.asin(b)
cos_tb = mp.cos(theta_b)
dec_cycle = -mp.log(cos_tb)
dec_cycle_1m = 1 - cos_tb
gamma_rev = dec_cycle / T_ratio
dec_rev = 1 - mp.e ** (-gamma_rev)

results["derived_alpha"] = {
    "T_cyc/T = 2 + sqrt(3)/pi": mp.nstr(T_ratio, 50),
    "alpha = 1/(2 + sqrt(3)/pi)": mp.nstr(alpha, 50),
    "bound 1/3 < alpha < 2/5": str(mp.mpf(1) / 3 < alpha < mp.mpf(2) / 5),
    "per-cycle decrement 1 - cos(theta_b)": mp.nstr(dec_cycle_1m, 50),
    "per-cycle rate -ln cos(theta_b)": mp.nstr(dec_cycle, 50),
    "per-revolution decrement": mp.nstr(dec_rev, 50),
    "per-revolution rate gamma_rev": mp.nstr(gamma_rev, 50),
    "e-folding revolutions": mp.nstr(T_ratio / dec_cycle, 12),
    "note": "alpha is derived from the dual time convention ALONE: one link "
            "executes T/T_cyc capture cycles per turnover; no flow data enter",
}

chain = {}
for N in (10, 100, 280, 1000):
    d_reviewer = 1 - cos_tb ** N                      # alpha = 1 (review's table)
    d_derived = 1 - cos_tb ** (alpha * N)             # alpha derived
    chain[f"N={N}"] = {
        "parallel decrement (any N)": mp.nstr(dec_cycle_1m * 100, 8),
        "chain decrement, alpha=1 (reviewer) %": mp.nstr(d_reviewer * 100, 8),
        "chain decrement, alpha derived %": mp.nstr(d_derived * 100, 8),
        "chain factor cos^(alpha N) theta_b (alpha=1)": mp.nstr(cos_tb ** N, 8),
        "chain factor (alpha derived)": mp.nstr(cos_tb ** (alpha * N), 8),
    }
# the review's one-parameter fit check: cos^280 theta_b ~ 0.579 ~ 0.1/0.173
N_equiv = mp.log(cos_tb ** 280) / (alpha * mp.log(cos_tb))
results["chain_table"] = {
    "pre_registered_relation": "C_S / C_S,Lilly = cos^(alpha N) theta_b, "
                               "N = L_coh / d measured independently, alpha derived",
    "note_fit_warning": "the review's alpha=1 fit through N~280 (cos^280 = "
                        f"{mp.nstr(cos_tb**280, 6)}) is ONE free parameter; under "
                        f"the derived alpha the same ratio needs N = {mp.nstr(N_equiv, 6)}",
    "table": chain,
}

# ---------------------------------------------------------------------------
# BLOCK 4 — the coupling algebra (bridge, c_Gamma, Biot–Savart)
# ---------------------------------------------------------------------------
CK = mp.mpf("1.5")
cG = (2 * PI) ** (mp.mpf(5) / 3) * mp.sqrt(CK)
cG_roundtrip = cG ** 2 / (2 * PI) ** (mp.mpf(10) / 3)
cG_triad = 1 / (8 * PI ** 3)

# the U4 bridge consistency: eps = w^3 / (C_K^{3/2} k^2) with the K41 turnover
# gamma(k) = sqrt(C_K) eps^{1/3} k^{2/3}: substitute and re-derive eps
k = mp.mpf("2.0")
eps = mp.mpf("0.7")
w_eff = mp.sqrt(CK) * eps ** (mp.mpf(1) / 3) * k ** (mp.mpf(2) / 3)
eps_back = w_eff ** 3 / (CK ** (mp.mpf(3) / 2) * k ** 2)

# Biot–Savart linearity: u(d/2) = 2 u(d)
G = mp.mpf("1.0")
d = mp.mpf("0.3")

results["coupling_ck"] = {
    "reviewer normalization C_K = c_Gamma^2 / (2 pi)^(10/3)": "recorded",
    "c_Gamma = (2 pi)^(5/3) sqrt(C_K), C_K = 1.5": mp.nstr(cG, 20),
    "roundtrip c_Gamma^2 / (2 pi)^(10/3)": mp.nstr(cG_roundtrip, 20),
    "roundtrip residual": mp.nstr(abs(cG_roundtrip - CK), 5),
    "bare triad benchmark w/(Gamma_tot k_a^2) = 1/(8 pi^3)": mp.nstr(cG_triad, 20),
    "status": "the normalization is exact algebra; as a MEASUREMENT it is OPEN "
              "(O1: the normalizing product fixing c_Gamma as a dimensionless "
              "circulation is not yet fixed — the bare triad benchmark does "
              "not match (2 pi)^(5/3) sqrt(C_K) under the w/(Gamma_tot k^2) reading)",
}
results["bridge_u4"] = {
    "eps = w^3 / (C_K^(3/2) k^2) consistency": str(abs(eps_back - eps) < mp.mpf(10) ** -40),
    "residual": mp.nstr(abs(eps_back - eps), 5),
    "note": "the triad-to-flux bridge of the triad_lab theory document (U4): "
            "algebra exact, the physical identification of the triad rotation "
            "with the cascade is the declared hypothesis (nu_eff the declared unit)",
}
results["biot_savart"] = {
    "u(d) = Gamma / (2 pi d), Gamma=1, d=0.3": mp.nstr(G / (2 * PI * d), 20),
    "u(d/2)": mp.nstr(G / (2 * PI * (d / 2)), 20),
    "halving linearity u(d/2) = 2 u(d)": str(
        abs(G / (2 * PI * (d / 2)) - 2 * G / (2 * PI * d)) < mp.mpf(10) ** -45),
    "role": "side coupling of PARALLEL vortices: linear, superposing — the mean "
            "of the factors, not their product (the exact reason the parallel "
            "column of the chain table is N-independent)",
}

# ---------------------------------------------------------------------------
# BLOCK 5 — the b(r,c) family and the topology mix
# ---------------------------------------------------------------------------
def brc(r, c):
    return 1 / (2 * PI * r + S3 * c)

family = {}
for (r, c) in [(1, 1), (2, 2), (3, 3), (2, 3), (3, 2)]:
    family[f"b({r},{c})"] = mp.nstr(brc(r, c), 15)

mix1 = mp.mpf("0.7") * brc(2, 2) + mp.mpf("0.2") * brc(3, 3) + mp.mpf("0.1") * brc(1, 1)
mix2 = mp.mpf("0.4") * brc(2, 2) + mp.mpf("0.4") * brc(3, 3) + mp.mpf("0.2") * brc(1, 1)

shift_ck = (1 - b ** 2)
shift_cs = (1 - b ** 2) ** (mp.mpf(3) / 4)

results["b_family_and_mix"] = {
    "family": family,
    "repo constant is the member": "(2,2) — the minimal closed cycle "
                                   "(uniqueness of the decomposition proved in Lean)",
    "mix 70% (2,2) + 20% (3,3) + 10% (1,1)": mp.nstr(mix1, 15),
    "  deviation from repo b %": mp.nstr((mix1 / b - 1) * 100, 10),
    "mix 40% (2,2) + 40% (3,3) + 20% (1,1)": mp.nstr(mix2, 15),
    "  deviation from repo b %": mp.nstr((mix2 / b - 1) * 100, 10),
    "Version A: C_K^obs factor (1 - b^2) shift %": mp.nstr((shift_ck - 1) * 100, 10),
    "Version A: C_s^obs factor (1 - b^2)^(3/4) shift %": mp.nstr((shift_cs - 1) * 100, 10),
    "note": "the two placements of b (into C_K vs into the multiplier inside "
            "C_S) are carried OPEN with the discriminator D-b: the Version-A "
            "exponents (+-1 vs -+3/4) live in different channels; at the "
            "physical b both shifts are below DNS uncertainty — the "
            "amplified-b b-scan (derive_b_scan.py Block A) or the per-flow "
            "b_eff measurement decides",
}

# ---------------------------------------------------------------------------
# predictions (falsifiable, pre-registered BEFORE the C_S data)
# ---------------------------------------------------------------------------
results["predictions"] = {
    "P5_chain_test": "correlate published C_S/C_S,Lilly with independently "
                     "measured N = L_coh/d against cos^(alpha N) theta_b "
                     "(alpha = 0.39195 derived); no correlation refutes the "
                     "chain reading; the parallel universal 0.195%/cycle stands either way",
    "P6_drift_ratio": "per captured tracer: drift of the orbit centre per "
                      "cycle / mean particle speed separates T1 0.0624 / "
                      "T2 0.108 / T3 0.054; caveats: perturbed trunk required "
                      "(stationary-triad orbits are closed in the co-rotating "
                      "frame), the drift belongs to the tracer orbit centre "
                      "not to the rigid triad (LagrangeScrew)",
    "P7_topology_mix": "per-flow transit-path distributions peak at the "
                       "dominant topology (16.03 / 8.02 / 24.05); the measured "
                       "weights predict b_eff(flow) BEFORE the C_S comparison",
}

_drift_share = mp.mpf(results["drift_ratio_check"]["two-chord displacement / path"])
_ok = (
    results["constant"]["exact_match_with_repo"]
    and results["three_chords"]["exact"] == "True"
    and results["two_chords"]["exact modulus"] == "True"
    and results["two_chords"]["middle chord purely vertical"] == "True"
    and results["drift_candidates"]["pairwise distinct"] == "True"
    and abs(_drift_share - T2) < mp.mpf(10) ** -40
    and results["derived_alpha"]["bound 1/3 < alpha < 2/5"] == "True"
    and results["bridge_u4"]["eps = w^3 / (C_K^(3/2) k^2) consistency"] == "True"
    and abs(mp.mpf(results["coupling_ck"]["roundtrip residual"])) < mp.mpf(10) ** -30
    and results["biot_savart"]["halving linearity u(d/2) = 2 u(d)"] == "True"
)
results["ok"] = bool(_ok)

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=1, ensure_ascii=False)

# ---------------------------------------------------------------------------
print("=" * 74)
print("verify_wave_coupling.py — Paper 3: scope, coupling, pre-registered tests")
print("=" * 74)
print(f"b = R/P                      = {b_str}")
print(f"1 + w + w^2 residual         = {mp.nstr(res_onesum, 5)}  (exact identity)")
print(f"three chords net displacement= {mp.nstr(abs(net3), 5)}  ((3,3) cannot brake)")
print(f"two chords |R(w^2-1)|/R      = {mp.nstr(abs(pair), 20)} = sqrt(3)")
print(f"  argument deg               = {mp.nstr(mp.arg(pair) * 180 / PI, 10)}")
print(f"middle chord                 = {mp.nstr(chord2, 20)}  (purely vertical)")
print()
print("drift candidates (per cycle, over particle speed):")
print(f"  T1 tangency                = {mp.nstr(T1, 20)}")
print(f"  T2 chord sum  = sqrt(3) b  = {mp.nstr(T2, 20)}")
print(f"  T3 vertical   =(sqrt3/2) b = {mp.nstr(T3, 20)}")
print()
print(f"alpha = 1/(2 + sqrt(3)/pi)   = {mp.nstr(alpha, 12)}  (derived, bounds 1/3 < alpha < 2/5)")
print(f"per-cycle / per-revolution   = {mp.nstr(dec_cycle_1m * 100, 8)}% / {mp.nstr(dec_rev * 100, 8)}%"
      f"  (e-fold {mp.nstr(T_ratio / dec_cycle, 8)} revolutions)")
print()
print("chain table (decrement per turnover):")
for k_, v in chain.items():
    print(f"  {k_:>6}: parallel {v['parallel decrement (any N)']:>9}% | "
          f"alpha=1 {v['chain decrement, alpha=1 (reviewer) %']:>9}% | "
          f"alpha derived {v['chain decrement, alpha derived %']:>9}%")
print(f"  review's alpha=1 fit: cos^280 = {mp.nstr(cos_tb**280, 6)}; "
      f"same ratio at derived alpha needs N = {mp.nstr(N_equiv, 6)}")
print()
print(f"c_Gamma = (2 pi)^(5/3) sqrt(C_K=1.5) = {mp.nstr(cG, 12)} "
      f"(roundtrip residual {mp.nstr(abs(cG_roundtrip - CK), 3)})")
print(f"bare triad benchmark 1/(8 pi^3)      = {mp.nstr(cG_triad, 12)}  (O1: convention open)")
print(f"bridge U4 consistency residual       = {mp.nstr(abs(eps_back - eps), 5)}")
print(f"Biot–Savart halving linearity        = {results['biot_savart']['halving linearity u(d/2) = 2 u(d)']}")
print()
print(f"mix 70/20/10: b_eff = {mp.nstr(mix1, 12)} ({mp.nstr((mix1/b-1)*100, 6)}% vs repo b)")
print(f"mix 40/40/20: b_eff = {mp.nstr(mix2, 12)} ({mp.nstr((mix2/b-1)*100, 6)}% vs repo b)")
print()
print("ok =", results["ok"], "| JSON:", OUT)
