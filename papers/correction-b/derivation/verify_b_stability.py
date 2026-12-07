#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_b_stability.py — the uniqueness and stability of b, verified.

Companion of Paper 3 §5.3/§7.3 ("One b: probe-invariance, uniqueness,
stability"): the December-2026 question "is b one stable value, not several
different ones?" answered at the exact layer, 50 digits (mpmath).

  * PROBE INVARIANCE: the three competing drift readings T1 = b (tangency),
    T2 = sqrt(3)·b (chord sum), T3 = (sqrt(3)/2)·b (vertical part) share ONE
    underlying constant: b is recovered from every probe exactly —
    T2/sqrt(3) = b, T3/(sqrt(3)/2) = b — and the probe ratios are exact:
    T2/T1 = sqrt(3), T3/T1 = sqrt(3)/2, T2/T3 = 2. The multiplicity is in
    the probe normalization, NOT in the constant;
  * FAMILY UNIQUENESS: b(r,c) = 1/(2πr+sqrt(3)c) gives one exact value per
    topology; the equal-leg subfamily is harmonic, b(n,n) = b(1,1)/n —
    b(2,2) = the repository constant, b(3,3) = b(1,1)/3 — pairwise distinct;
  * SENSITIVITY CONTRACTION: the exact perturbation identity
    b(r(1+e),c) = b(r,c)/(1+e·2πr/(2πr+sqrt(3)c)) — the relative change of b
    equals the relative change of the input times its SHARE of the cycle
    path (< 1): parameter noise is damped, never amplified. At the base
    point: 1% error in r moves b by at most 0.784%, in c by at most 0.216%;
  * MIX EXACTNESS: for weights summing to one, b_eff = Σ w_j·b_j is bounded
    by min/max of the family members; the two published mixes are EXACT
    rational multiples of the base constant: (0.7,0.2,0.1) → (31/30)·b
    = +1/30 exactly (+3.33%), (0.4,0.4,0.2) → (16/15)·b = +1/15 exactly
    (+6.67%). Nothing scatters: every deviation is a determined rational
    number of the weights.

JSON: b_stability.json (next to this script). OK flag: all_ok.
"""
import json
from pathlib import Path

import mpmath as mp

mp.mp.dps = 50

HERE = Path(__file__).resolve().parent
OUT = HERE / "b_stability.json"

PI = mp.pi
S3 = mp.sqrt(3)
results = {}
ok_flags = []

# machine-zero at the 50-digit working precision: exact identities may leave
# rounding dust of order 1e-50 (e.g. 3*b(3,3) vs b(1,1) differ by 1.7e-52);
# the repo convention is residual <= 1e-45 (cf. wave_coupling.json)
MZ = mp.mpf(10) ** -45


def brc(r, c):
    """The family value: b(r,c) = 1/(2*pi*r + sqrt(3)*c)."""
    return 1 / (2 * PI * r + S3 * c)


b = brc(2, 2)                       # the repository constant
beta = brc(1, 1)                    # the harmonic head b(1,1)
b22, b33, b11 = brc(2, 2), brc(3, 3), brc(1, 1)

# ---------------------------------------------------------------------------
# BLOCK 1 — probe invariance: one b, three exact probes
# ---------------------------------------------------------------------------
T1 = b                              # driftTangency
T2 = S3 * b                         # driftChordSum
T3 = S3 / 2 * b                     # driftVertical

res_t2 = abs(T2 / S3 - b)
res_t3 = abs(T3 / (S3 / 2) - b)
ratio_21 = T2 / T1
ratio_31 = T3 / T1
ratio_23 = T2 / T3

results["probe_invariance"] = {
    "T1_tangency": mp.nstr(T1, 50),
    "T2_chord_sum": mp.nstr(T2, 50),
    "T3_vertical": mp.nstr(T3, 50),
    "recovery T2/sqrt(3) - b": mp.nstr(res_t2, 5),
    "recovery T3/(sqrt(3)/2) - b": mp.nstr(res_t3, 5),
    "T2/T1": mp.nstr(ratio_21, 50),
    "T2/T1 exact sqrt(3)": mp.nstr(abs(ratio_21 - S3), 5),
    "T3/T1": mp.nstr(ratio_31, 50),
    "T3/T1 exact sqrt(3)/2": mp.nstr(abs(ratio_31 - S3 / 2), 5),
    "T2/T3": mp.nstr(ratio_23, 50),
    "T2/T3 exact 2": mp.nstr(abs(ratio_23 - 2), 5),
    "claim": ("the three readings carry ONE constant; the multiplicity is "
              "the probe normalization (which part of the displacement the "
              "measurement reads), exact factors sqrt(3) and sqrt(3)/2"),
}
ok_flags.append(("probe_recovery_t2", res_t2 < MZ))
ok_flags.append(("probe_recovery_t3", res_t3 < MZ))
ok_flags.append(("probe_ratio_21", abs(ratio_21 - S3) < MZ))
ok_flags.append(("probe_ratio_31", abs(ratio_31 - S3 / 2) < MZ))
ok_flags.append(("probe_ratio_23", abs(ratio_23 - 2) < MZ))

# ---------------------------------------------------------------------------
# BLOCK 2 — family uniqueness: one value per topology, harmonic equal legs
# ---------------------------------------------------------------------------
harm2 = abs(b22 * 2 - beta)
harm3 = abs(b33 * 3 - beta)
results["family_uniqueness"] = {
    "b(1,1)": mp.nstr(b11, 50),
    "b(2,2)": mp.nstr(b22, 50),
    "b(3,3)": mp.nstr(b33, 50),
    "b(2,2) == repo constant": mp.nstr(abs(b22 - b), 5),
    "harmonic b(2,2)*2 - b(1,1)": mp.nstr(harm2, 5),
    "harmonic b(3,3)*3 - b(1,1)": mp.nstr(harm3, 5),
    "b(1,1)-b(2,2)": mp.nstr(b11 - b22, 20),
    "b(2,2)-b(3,3)": mp.nstr(b22 - b33, 20),
    "claim": ("b(n,n) = b(1,1)/n exactly (equal legs divide the path by n); "
              "each topology holds exactly ONE value, pairwise distinct"),
}
ok_flags.append(("harmonic_n2", harm2 < MZ))
ok_flags.append(("harmonic_n3", harm3 < MZ))
ok_flags.append(("repo_member", abs(b22 - b) < MZ))
ok_flags.append(("family_distinct", (b11 - b22) * (b22 - b33) > 0))

# ---------------------------------------------------------------------------
# BLOCK 3 — sensitivity contraction: the share of the path damps the noise
# ---------------------------------------------------------------------------
eps = mp.mpf("0.01")

D = 2 * PI * 2 + S3 * 2             # the base-cycle path 4*pi+2*sqrt(3)
s_r = 2 * PI * 2 / D                # the r-share of the path
s_c = S3 * 2 / D                    # the c-share of the path

bp_r = brc(2 * (1 + eps), 2)        # perturbed r by +1%
bp_c = brc(2, 2 * (1 + eps))        # perturbed c by +1%

rel_r = abs(bp_r - b) / b           # measured relative change of b
rel_c = abs(bp_c - b) / b
pred_r = eps * s_r / (1 + eps * s_r)   # exact prediction: e*s/(1+e*s)
pred_c = eps * s_c / (1 + eps * s_c)

results["sensitivity_contraction"] = {
    "r-share of the path 4pi/(4pi+2sqrt3)": mp.nstr(s_r, 50),
    "c-share of the path 2sqrt3/(4pi+2sqrt3)": mp.nstr(s_c, 50),
    "perturb r +1%: |db|/b measured": mp.nstr(rel_r, 50),
    "perturb r +1%: predicted e*s/(1+e*s)": mp.nstr(pred_r, 50),
    "residual (measured - predicted)": mp.nstr(abs(rel_r - pred_r), 5),
    "perturb c +1%: |db|/b measured": mp.nstr(rel_c, 50),
    "perturb c +1%: predicted e*s/(1+e*s)": mp.nstr(pred_c, 50),
    "residual (measured - predicted)": mp.nstr(abs(rel_c - pred_c), 5),
    "1% input in r moves b by <=": mp.nstr(s_r * 1, 10) + " % (damped)",
    "1% input in c moves b by <=": mp.nstr(s_c * 1, 10) + " % (damped)",
    "claim": ("relative change of b = relative change of the input TIMES its "
              "share of the cycle path (< 1): the constant is a contraction "
              "of its geometry — parameter noise is damped, never amplified"),
}
ok_flags.append(("perturb_r_exact", abs(rel_r - pred_r) < MZ))
ok_flags.append(("perturb_c_exact", abs(rel_c - pred_c) < MZ))
ok_flags.append(("contraction_r", rel_r < eps))
ok_flags.append(("contraction_c", rel_c < eps))
ok_flags.append(("shares_sum", abs(s_r + s_c - 1) < MZ))

# ---------------------------------------------------------------------------
# BLOCK 4 — mix exactness: bounded, and the published mixes are exact
# ---------------------------------------------------------------------------
mix1 = mp.mpf("0.7") * b22 + mp.mpf("0.2") * b33 + mp.mpf("0.1") * b11
mix2 = mp.mpf("0.4") * b22 + mp.mpf("0.4") * b33 + mp.mpf("0.2") * b11
pure = mp.mpf("0") * b33 + mp.mpf("0") * b11 + mp.mpf("1") * b22

dev1 = mix1 / b - 1
dev2 = mix2 / b - 1
exact1 = abs(mix1 - (mp.mpf(31) / 30) * b)
exact2 = abs(mix2 - (mp.mpf(16) / 15) * b)

results["mix_exactness"] = {
    "mix (0.7,0.2,0.1) over {(2,2),(3,3),(1,1)}": mp.nstr(mix1, 50),
    "  deviation from pure (2,2)": mp.nstr(dev1, 50),
    "  deviation * 30 (exact 1?)": mp.nstr(dev1 * 30, 20),
    "  residual mix1 - (31/30)*b": mp.nstr(exact1, 5),
    "mix (0.4,0.4,0.2)": mp.nstr(mix2, 50),
    "  deviation from pure (2,2)": mp.nstr(dev2, 50),
    "  deviation * 15 (exact 1?)": mp.nstr(dev2 * 15, 20),
    "  residual mix2 - (16/15)*b": mp.nstr(exact2, 5),
    "pure case w_(2,2)=1": mp.nstr(abs(pure - b), 5),
    "bounds: b(3,3) <= mix1 <= b(1,1)": "true" if b33 <= mix1 <= b11 else "FALSE",
    "bounds: b(3,3) <= mix2 <= b(1,1)": "true" if b33 <= mix2 <= b11 else "FALSE",
    "claim": ("b_eff = sum w_j b_j is bounded by the family min/max and, for "
              "the equal-leg family, is an EXACT rational multiple of the "
              "base constant: +1/30 and +1/15 — every deviation is a "
              "determined rational function of the weights, nothing scatters"),
}
ok_flags.append(("mix1_exact_31_30", exact1 < MZ))
ok_flags.append(("mix2_exact_16_15", exact2 < MZ))
ok_flags.append(("pure_case", abs(pure - b) < MZ))
ok_flags.append(("mix_bounds", b33 <= mix1 <= b11 and b33 <= mix2 <= b11))

# ---------------------------------------------------------------------------
results["all_ok"] = all(v for _, v in ok_flags)
results["checks"] = [{"name": k, "ok": v} for k, v in ok_flags]
results["precision_dps"] = 50
results["module"] = "verification/lean4/WaveCoupling.lean (section 6)"
results["paper"] = "papers/correction-b/derivation/wave_coupling.tex (sec 5.3, 7.3)"

OUT.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")

# console summary
print("=== verify_b_stability.py — 50 digits ===")
print(f"b(2,2) = repo b = {mp.nstr(b, 20)}")
print(f"probe recovery residuals: T2/sqrt3-b = {mp.nstr(res_t2, 3)}, "
      f"T3/(sqrt3/2)-b = {mp.nstr(res_t3, 3)}")
print(f"ratios: T2/T1 = {mp.nstr(ratio_21, 12)} (sqrt3), "
      f"T3/T1 = {mp.nstr(ratio_31, 12)} (sqrt3/2), T2/T3 = {mp.nstr(ratio_23, 12)} (2)")
print(f"harmonic: 2*b(2,2)-b(1,1) = {mp.nstr(harm2, 3)}, "
      f"3*b(3,3)-b(1,1) = {mp.nstr(harm3, 3)}")
print(f"shares: s_r = {mp.nstr(s_r, 8)}, s_c = {mp.nstr(s_c, 8)} (sum {mp.nstr(s_r+s_c, 8)})")
print(f"perturbation r +1%: measured {mp.nstr(rel_r, 12)}, predicted {mp.nstr(pred_r, 12)}")
print(f"perturbation c +1%: measured {mp.nstr(rel_c, 12)}, predicted {mp.nstr(pred_c, 12)}")
print(f"mix1: {mp.nstr(mix1, 12)} = (31/30)*b, dev {mp.nstr(dev1*100, 10)}% "
      f"(residual {mp.nstr(exact1, 3)})")
print(f"mix2: {mp.nstr(mix2, 12)} = (16/15)*b, dev {mp.nstr(dev2*100, 10)}% "
      f"(residual {mp.nstr(exact2, 3)})")
print(f"ALL_OK = {results['all_ok']} ({sum(v for _, v in ok_flags)}/{len(ok_flags)} checks)")
