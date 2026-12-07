#!/usr/bin/env python3
"""Numerical verification of the one-b stability claims of WaveCoupling.lean.

Companion of `wave_coupling_check.py`: checks the numeric layer of the NEW
section 5 of `verification/lean4/WaveCoupling.lean` (the December-2026
question "is b one stable value, not several different ones?") at 80-digit
working precision. The result is results/b_stability_lean.json.

  * probe invariance (`probe_invariance`): the three competing drift
    readings T1 = b (tangency), T2 = sqrt(3) b (chord sum),
    T3 = (sqrt(3)/2) b (axial part) share ONE constant — b is recovered
    from every probe, the probe ratios T2/T1 = sqrt(3), T3/T1 = sqrt(3)/2,
    T2/T3 = 2 are exact;
  * family uniqueness (`bFamily_eq_iff_path_eq`, `bFamily_harmonic`):
    b(n,n) = b(1,1)/n exactly, the (2,2) member is the repository constant,
    the equal-leg values are pairwise distinct;
  * sensitivity contraction (`bFamily_perturb_r/_c`, `bFamily_stability_r/_c`):
    the exact perturbation identity b(r(1+e),c) = b(r,c)/(1+e·2pi r/(2pi r+sqrt3 c))
    — the relative change of b equals the relative change of the input times
    its SHARE of the cycle path (0.784 / 0.216 at the base point), strictly
    less than the perturbation itself;
  * mix exactness (`mix1_eq_31_30`, `mix2_eq_16_15`, `mix_in_bounds`):
    the published mixes are exact rational multiples of the base constant,
    +1/30 and +1/15, bounded by the family span, pure (2,2) returns b.

Run: python3 verification/lean4/b_stability_lean_check.py
"""
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 80

CHECKS = []
RESULTS = {}


def check(name, ok, detail=""):
    CHECKS.append({"name": name, "ok": bool(ok), "detail": detail})


PI = mp.pi
S3 = mp.sqrt(3)
b = 1 / (4 * PI + 2 * S3)          # the repository constant b(2,2)

T1 = b                              # driftTangency
T2 = S3 * b                         # driftChordSum
T3 = S3 / 2 * b                     # driftVertical

# --- 1. probe invariance: one b, three exact probes ------------------------------------------
check("probe_recovery_T2", abs(T2 / S3 - b) < mp.mpf(10) ** -45,
      "T2/sqrt(3) = b to machine zero (probe_invariance, conj 1)")
check("probe_recovery_T3", abs(T3 / (S3 / 2) - b) < mp.mpf(10) ** -45,
      "T3/(sqrt(3)/2) = b to machine zero (probe_invariance, conj 2)")
check("probe_ratio_T2_T1", abs(T2 / T1 - S3) < mp.mpf(10) ** -45,
      "T2/T1 = sqrt(3) exactly — an exact internal consistency check of any "
      "drift measurement (a violation refutes the chord algebra, not b)")
check("probe_ratio_T3_T1", abs(T3 / T1 - S3 / 2) < mp.mpf(10) ** -45,
      "T3/T1 = sqrt(3)/2 exactly")
check("probe_ratio_T2_T3", abs(T2 / T3 - 2) < mp.mpf(10) ** -45,
      "T2/T3 = 2 exactly")
RESULTS["probe_ratios"] = {
    "T1": mp.nstr(T1, 50), "T2": mp.nstr(T2, 50), "T3": mp.nstr(T3, 50),
    "T2/T1": mp.nstr(T2 / T1, 30), "T3/T1": mp.nstr(T3 / T1, 30),
    "T2/T3": mp.nstr(T2 / T3, 30),
}

# --- 2. family uniqueness: harmonic equal legs -----------------------------------------------
def brc(r, c):
    return 1 / (2 * PI * r + S3 * c)


b11, b22, b33 = brc(1, 1), brc(2, 2), brc(3, 3)
check("b_two_two_is_repo_constant", abs(b22 - b) < mp.mpf(10) ** -49,
      "b(2,2) IS the repository constant (bFamily_two_two_eq_bCorrection)")
check("harmonic_n2", abs(b22 * 2 - b11) < mp.mpf(10) ** -45,
      "b(2,2) = b(1,1)/2 exactly (bFamily_harmonic)")
check("harmonic_n3", abs(b33 * 3 - b11) < mp.mpf(10) ** -45,
      "b(3,3) = b(1,1)/3 exactly")
check("equal_legs_distinct", b11 > b22 > b33,
      f"0.1248 > 0.0624 > 0.0416 — each topology holds its own exact value "
      f"(bFamily_equal_legs_distinct)")
RESULTS["family"] = {
    "b(1,1)": mp.nstr(b11, 50), "b(2,2)": mp.nstr(b22, 50),
    "b(3,3)": mp.nstr(b33, 50),
}

# --- 3. sensitivity contraction: the share of the path damps the noise ----------------------
eps = mp.mpf("0.01")
D = 4 * PI + 2 * S3
s_r = 4 * PI / D
s_c = 2 * S3 / D
bp_r = brc(2 * (1 + eps), 2)
bp_c = brc(2, 2 * (1 + eps))
rel_r = abs(bp_r - b) / b
rel_c = abs(bp_c - b) / b
pred_r = eps * s_r / (1 + eps * s_r)
pred_c = eps * s_c / (1 + eps * s_c)
check("perturb_identity_r", abs(rel_r - pred_r) < mp.mpf(10) ** -45,
      "b(r(1+e),c) = b(r,c)/(1+e*2pi r/(2pi r+sqrt3 c)) exact "
      "(bFamily_perturb_r)")
check("perturb_identity_c", abs(rel_c - pred_c) < mp.mpf(10) ** -45,
      "b(r,c(1+e)) = b(r,c)/(1+e*sqrt3 c/(2pi r+sqrt3 c)) exact "
      "(bFamily_perturb_c)")
check("stability_damping_r", rel_r < eps and rel_c < eps,
      "the relative change of b is strictly less than the relative change "
      "of the input (bFamily_stability_r/_c)")
check("shares_sum_to_one", abs(s_r + s_c - 1) < mp.mpf(10) ** -45
      and abs(s_r - mp.mpf("0.7839")) < mp.mpf("1e-4"),
      "the r-share of the path is 4pi/(4pi+2sqrt3) = 0.783905, the c-share "
      "2sqrt3/(4pi+2sqrt3) = 0.216095: 1% input error moves b by at most "
      "0.784% / 0.216% — noise is damped, never amplified")
RESULTS["sensitivity"] = {
    "share_r": mp.nstr(s_r, 30), "share_c": mp.nstr(s_c, 30),
    "perturb_r_1pct": mp.nstr(rel_r, 30), "perturb_c_1pct": mp.nstr(rel_c, 30),
}

# --- 4. mix exactness: bounded, exact rational deviations ------------------------------------
mix1 = mp.mpf("0.7") * b22 + mp.mpf("0.2") * b33 + mp.mpf("0.1") * b11
mix2 = mp.mpf("0.4") * b22 + mp.mpf("0.4") * b33 + mp.mpf("0.2") * b11
pure = mp.mpf("1") * b22
check("mix1_exact_31_30", abs(mix1 - (mp.mpf(31) / 30) * b) < mp.mpf(10) ** -45,
      "(0.7,0.2,0.1) over {(2,2),(3,3),(1,1)} = (31/30)*b — +1/30 EXACT "
      "(mix1_eq_31_30)")
check("mix2_exact_16_15", abs(mix2 - (mp.mpf(16) / 15) * b) < mp.mpf(10) ** -45,
      "(0.4,0.4,0.2) = (16/15)*b — +1/15 EXACT (mix2_eq_16_15)")
check("mix_in_family_bounds", b33 <= mix1 <= b11 and b33 <= mix2 <= b11,
      "both mixes stay inside the family span [b(3,3), b(1,1)] "
      "(mix_in_bounds)")
check("mix_pure_two_two", abs(pure - b) < mp.mpf(10) ** -45,
      "weight 1 on (2,2) returns the repository constant exactly "
      "(mix_pure_two_two)")
RESULTS["mixes"] = {
    "mix1": mp.nstr(mix1, 50), "mix1_dev": mp.nstr((mix1 / b - 1) * 100, 30),
    "mix2": mp.nstr(mix2, 50), "mix2_dev": mp.nstr((mix2 / b - 1) * 100, 30),
}

# --- summary -----------------------------------------------------------------------------------
passed = sum(1 for c in CHECKS if c["ok"])
failed = sum(1 for c in CHECKS if not c["ok"])
ok_all = failed == 0
out = {
    "module": "verification/lean4/WaveCoupling.lean (section 5: one b)",
    "paper": "papers/correction-b/derivation/wave_coupling.tex (sec 5.3, 7.3)",
    "companion": "verification/lean4/wave_coupling_check.py",
    "precision_dps": mp.mp.dps,
    "all_ok": ok_all,
    "passed": passed,
    "failed": failed,
    "results": RESULTS,
    "checks": CHECKS,
}
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "results/b_stability_lean.json")
os.makedirs(os.path.dirname(dst), exist_ok=True)
json.dump(out, open(dst, "w"), indent=1, ensure_ascii=False)
print(f"\n{'ALL OK' if ok_all else 'FAILURES PRESENT'} — "
      f"{passed}/{len(CHECKS)} checks passed")
print(f"results: {dst}")
sys.exit(0 if ok_all else 1)
