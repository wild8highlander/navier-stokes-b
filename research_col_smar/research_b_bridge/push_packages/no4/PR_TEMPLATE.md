# Research No.4 (b-bridge): the unified coherent functional on P4 DNS — response coefficients of a real cascade

Built on top of `research/no3-joint-universality` (Research No.1–3). This
PR lands the DNS measurement promised by No. 3 §5.3: one pass of the
unified functional (`germano/kappa/m3_coefficients`, unchanged) over the
stationary P4 DNS ensemble.

## Files

| File | Role |
|------|------|
| `04_dns_unified_functional.md` | the theorem document: response coefficients of a real cascade, the O(1) b-shift, the κ_S shield, the curve position and its resolution limit, the reproducibility finding |
| `04_dns_unified_functional.py` | the measurement (deterministic, seed 424242, ~7 min, numpy-only; imports `p4_dns_les.py` + `02_b_response_experiment.py`) |
| `p4d_dns_functional.json` | pinned protocol, `all_pass = true`, SHA-256 of all sources |
| `README.md` | research-track table extended with the No.4 row |

## Field and headline numbers

Stationary forced Leray DNS (48³, ν = 0.0035, seed 424242), Re_λ = 167.6,
ε = 5.70·10⁻³, 24 snapshots × 10 steps after the pinned 1600-step spin-up:

| quantity | value |
|---|---|
| `N⁽¹⁾` (Germano response, DNS) | 4.57·10⁻³ |
| small-s verification of the linear response | **4·10⁻⁵** (`c₁/N⁽¹⁾` = 1.000040–42) |
| `N_G(0)` base (Δ = 4dx) | +2.58·10⁻⁴, forward on **24/24** snapshots |
| `b·N⁽¹⁾/N_G(0)` — the b-shift relative to the base | **1.08–1.13** (O(1)!) |
| `κ_S` odd shift at θ_b | ≤ 7·10⁻⁵ (shielded) |
| `κ_S(Δ=4dx)` | 1.1385 (0.3 % off the Gaussian benchmark 1.1418) |
| Route B | `C_s^B = 0.0334–0.0347`, `C_K-implied ≈ 11.7–12.4` |
| band slope 4–9 | −3.35 ⇒ no inertial range at 48³ (k_max/k_η = 0.84) |

## What this establishes

1. **The response calculus transfers to turbulence**: the same functions
   that were machine-exact on synthetic fields reproduce the DNS sweep to
   4·10⁻⁵ — the unified functional is field-universal in form.
2. **The b-correction of the dynamic procedure is O(1) at coarse test
   filters**: applying B_{θ_b} to a DNS snapshot more than doubles its
   Germano numerator, in the forward direction. Dynamic-Smagorinsky
   evaluations that ignore the coherence channel at Δ = 4dx miss an O(1)
   term.
3. **The separation theorem survives the transfer**: Route A/κ_S moves
   ≤ 7·10⁻⁵ while Route B moves O(1) — the b-input remains detectable in
   exactly one channel, now verified on a real cascade.
4. **Route A needs a resolved field**: at 48³ the resolved band lies in
   the dissipation-eddy range (slope −3.35), so the 5/3-based Route A is
   ill-posed; the Route-B side of the curve position is measured and
   stands. The fix is the P5b resolution (96³) with this experiment
   unchanged.

## Reviewer notes

- Additive change: only the four files above; nothing existing is modified
  except the `README.md` table.
- **Reproducibility finding (T-D0):** the shipped `p4_run.log` is not
  reproducible from the committed `p4_dns_les.py` — its output path names
  a build-tree copy whose code differs from the committed source (the
  tree does not survive; mismatch documented in the protocol,
  `provenance.T-D0_log_mismatch`). The committed protocol itself is
  bitwise deterministic (replay-vs-replay = 0.0e+00, gate) — its own
  trajectory is the canonical one; all No.4 statistics come from it.
- The DNS κ_S(Δ) value near the Gaussian benchmark is consistent with
  No. 1 §4 (the intermittency lives at scales finer than this filter
  resolves on this grid).
