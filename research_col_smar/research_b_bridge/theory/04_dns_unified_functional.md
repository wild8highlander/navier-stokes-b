# 04 — The unified coherent functional on P4 DNS fields: the response coefficients of a real cascade, the b-shift of the Germano numerator and the position on the universality curve

> **Program:** b-bridge / Research No. 4 (the DNS measurement promised by
> No. 3 §5.3: one pass of `germano/kappa/m3_coefficients` over the P4 DNS
> ensemble → `N_G(b)`, `M3(b)`, `κ_S(b)` and the curve position)
> **Status:** executed 2026-12-10; every number below is produced by
> `04_dns_unified_functional.py` and pinned in `p4d_dns_functional.json`
> (core gates `all_pass = true`; SHA-256 of the sources recorded).
> **Field:** forced Leray DNS of the committed `p4_dns_les.py` protocol —
> the sampled window of a slowly decaying forced-decay state (the ROADMAP
> R1 re-anchoring; 48³, ν = 0.0035, dt = 0.004, seed 424242, 24 snapshots
> × 10 steps after the pinned 1600-step spin-up), Re_λ = 167.6,
> ε = 5.70·10⁻³.
> **Machinery:** the exact response functions of Research No. 2/3
> (`02_b_response_experiment.py`) applied unchanged to DNS snapshots.

---

## 0. Executive verdict

1. **The response calculus transfers to a real cascade.** On DNS fields the
   θ = 0 coefficients of the unified functional are
   `N⁽¹⁾ = 4.57·10⁻³`, `M3⁽¹⁾ = 1.64·10⁻⁴`, `Λ₁ = 3.3·10⁻³`,
   `Λ₂ = −0.355`, and the small-s sweep verifies the linear response to
   **4·10⁻⁵** (probe-window fits, four snapshots: `c₁/N⁽¹⁾` =
   1.000040–1.000042, `c₁/M3⁽¹⁾` = 0.9993–0.9999) — the same machine-grade
   consistency No. 2/3 established on synthetic fields, now on turbulence.
2. **On the real cascade the b-shift of the Germano numerator is O(1).**
   `N_G(b) − N_G(0) = b·N⁽¹⁾` holds to 0.8 % (the cubic correction), the
   sign is forward, and — the headline — at the test filter Δ = 4dx
   `b·N⁽¹⁾/N_G(0) = 1.08–1.13` (ensemble 1.103): **the geometric coherence
   channel rivals the dynamical base**. The dynamic-procedure correction
   `ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩)` is not a small correction at this filter —
   it more than doubles the a-priori numerator.
3. **The κ_S shield holds on turbulence.** The odd part of κ_S(Δ) at θ_b is
   ≤ 7·10⁻⁵ relative (−0.0069 % worst snapshot): Route A stays b-neutral
   on the real cascade, Route B is b-active — the separation theorem of
   No. 3 survives the transfer to DNS.
4. **The curve position is measured, and the Route-A side of it is
   resolution-limited.** Route B at Δ = 4dx gives
   `C_s^B = 0.0334–0.0347` (base numerator positive on all 24 snapshots);
   Route A pairs it with an implied `C_K ≈ 11.7–12.4` against the prior
   1.5. The 5/3-based Route A cannot be consistently evaluated on this
   run: k_η = 19.1 grid units ⇒ k_max/k_η ≈ 0.84 and the fit band 4–9
   sits at k·η = 0.21–0.47 with measured slope **−3.35** — there is no
   inertial range on a 48³ grid at these parameters. The mismatch is a
   *resolution statement*, quantified and documented; a resolved run
   (96³, the P5b machinery) is the designated follow-up.
5. **Reproducibility finding.** The shipped `p4_run.log` is **not
   reproducible from the committed `p4_dns_les.py`**: the log names a
   build-tree output path (`/home/z/my-project/build/...`), and the
   committed code's deterministic trajectory differs from it by up to
   2.2·10⁻² in E from step 200 on. The committed protocol itself is
   bitwise deterministic (replay-vs-replay = 0.0e+00); its own trajectory
   is the pinned one for this research, and the mismatch is recorded in
   the protocol (`T-D0_log_mismatch`), not hidden.

---

## 1. The measurement on the real cascade

### 1.1 Field and ensemble

The pinned P4 protocol of the committed source (identical constants, IC
and rng stream; determinism verified by bitwise replay, §5):

| quantity | value |
|---|---|
| grid / ν / dt | 48³ / 0.0035 / 0.004 |
| spin-up | 1600 steps (E: 0.9950 → 0.1136) |
| ensemble | 24 snapshots × 10 steps |
| ε (ensemble) | 5.70·10⁻³ |
| u′ / Re_λ | 0.4395 / **167.6** |
| k_η (grid units) | 19.09 (k_max/k_η ≈ 0.84) |
| band-slope 4–9 (free fit) | **−3.35** |

### 1.2 Ensemble statistics at the test filter Δ = 4 dx

| quantity | ensemble mean | range (24 snapshots) |
|---|---|---|
| `N_G(0)` | **+2.582·10⁻⁴** | +2.433 … +2.726·10⁻⁴ (100 % forward) |
| `κ_S(Δ)` (filtered) | **1.1385** | 1.1385 ± 0.0001 |
| `κ_S` (raw) | 1.1421 | — |
| `⟨\|S̄\|³⟩(Δ)` | 0.8116 | — |
| `M3(0)` | 3.437·10⁻³ | — |
| `N⁽¹⁾` | 4.566·10⁻³ | 4.199 … 4.956·10⁻³ |
| `M3⁽¹⁾` | 1.644·10⁻⁴ | — |
| `Λ₁ / Λ₂` | +3.32·10⁻³ / −0.355 | — |

Two structural observations. First, `N_G(0) > 0` on every snapshot: the
real cascade carries a forward Germano correlation at Δ = 4dx — the
dynamical coherence base whose synthetic absence motivated the whole
b-bridge (P3). Second, `κ_S(Δ) = 1.1385` sits within 0.3 % of the Gaussian
benchmark 1.141839 (No. 1 §4): at a test filter whose cutoff k_c = 6 sits
at k·η ≈ 0.31, the filtered strain amplitude is statistically
near-Gaussian — the intermittency that lowers the Lilly constant lives at
smaller scales than this filter resolves on this grid.

---

## 2. T-D1 — the response coefficients on a real cascade

The θ = 0 functionals of the unified coherent functional (the *same
functions* as No. 2/3, applied unchanged) are well-defined on DNS fields,
and the small-s sweep (s = 0, ±b, ±2b, ±3b, raw rotation) verifies the
linear response per snapshot:

| snapshot | `c₁/N⁽¹⁾` (probe fit) | `c₁/M3⁽¹⁾` (probe fit) |
|---|---|---|
| 0 | 1.000040 | 0.999702 |
| 8 | 1.000040 | 0.999852 |
| 16 | 1.000041 | 0.999700 |
| 23 | 1.000042 | 0.999334 |

— 4·10⁻⁵ agreement for the Germano carrier and 3·10⁻⁴ for the triad
carrier, on fields with real small-scale structure. The one notable
quantitative change against the synthetic protocol: the cubic channel is
**46× weaker** on DNS (`c₃ = −0.0100` vs −0.459 on synthetic Gaussians) —
within the b-family window the DNS response is essentially purely linear,
so the synthetic w³-turnover (No. 3 §3.2) is far outside the DNS window.

---

## 3. T-D2 — the b-shift of the Germano numerator on the real cascade

At `s = b = 0.0623811941` (θ_b = 0.0624217236 rad), per snapshot:

| snapshot | `N_G(0)` | `b·N⁽¹⁾` predicted | odd part measured | ratio | `b·N⁽¹⁾/N_G(0)` |
|---|---|---|---|---|---|
| 0 | +2.726·10⁻⁴ | 3.093·10⁻⁴ | 3.069·10⁻⁴ | 0.9922 | **1.134** |
| 8 | +2.631·10⁻⁴ | 2.915·10⁻⁴ | 2.892·10⁻⁴ | 0.9920 | **1.108** |
| 16 | +2.518·10⁻⁴ | 2.755·10⁻⁴ | 2.732·10⁻⁴ | 0.9918 | **1.094** |
| 23 | +2.433·10⁻⁴ | 2.620·10⁻⁴ | 2.598·10⁻⁴ | 0.9917 | **1.076** |

(ensemble `b·N⁽¹⁾/N_G(0) = 1.103`; the 0.8 % deficit of the ±b pair
against the prediction is exactly the DNS cubic term, `c₃b³`.)

**Reading.** At Δ = 4dx the geometric coherence injection at the physical
angle is of the same order as the dynamical base: applying B_{θ_b} to a
DNS snapshot *more than doubles* its Germano numerator, in the forward
(dissipative) direction. Two consequences:

* The dynamic procedure gets an O(1) b-correction at this filter:
  `ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩) = 1.160·10⁻³ − B(0)·…` — concretely, Route B
  moves from `C_s^B(0) = 0.0334–0.0347` to `C_s^B(b)` with
  `B(b) ≈ B(0)·(1 + 1.10)`. Any dynamic-Smagorinsky evaluation that
  ignores the coherence channel at coarse test filters misses an O(1)
  term.
* The triad carrier barely moves (`b·M3⁽¹⁾/M3(0) = 0.3 %`) while the
  Germano carrier moves O(1): the unified functional partitions the
  b-response very differently on DNS (`N⁽¹⁾/M3⁽¹⁾ = 27.8`) than on the
  synthetic fields (2.0 Gaussian, 0.44 coherent) — the partition is a
  field-class diagnostic, not a universal constant, exactly as No. 3
  concluded.

---

## 4. T-D3 — the κ_S shield on turbulence

The odd part of κ_S(Δ) at θ_b (direct ±b pairs):

| snapshot | κ_S odd shift at b |
|---|---|
| 0 | −0.0069 % |
| 8 | −0.0057 % |
| 16 | −0.0049 % |
| 23 | −0.0049 % |

— three orders below the Route-B shift, confirming on a real cascade the
selection-rule shield (T3) and the Route-A b-neutrality of No. 2/3. The
even shift is carried by `Λ₂b² = −1.38·10⁻³` (−0.14 %, the predicted
even coefficient), with the projection bookkeeping of No. 2 §1.3 on top.

---

## 5. T-D4 — the position on the universality curve, and its resolution limit

Route B (per snapshot, Δ = 4dx): `B(0) = N_G(0)/(Δ²⟨|S̄|³⟩)`, ensemble
`B(0) = 1.161·10⁻³` ⇒ **`C_s^B = 0.0341`** (range 0.0334–0.0347). The
universality-curve inversion pairs it with **`C_K-implied = 11.7–12.4`**.

Route A evaluated on the same field:
* with the classical prior `C_K = 1.5`: `C_s,A = 0.1624` — 4.8× above the
  Route-B value;
* with the band-fit amplitude `C_K^fit = 3.30`: `C_s,A = 0.0081` — 4.2×
  below it.

The two Route-A evaluations *bracket* Route B from both sides, and the
reason is measurable: the fit band 4–9 has slope **−3.35**, not −5/3.
With k_η = 19.09 the resolved band k ≤ 16 lies entirely in the
dissipation-eddy range (k·η ≈ 0.2–0.5 at k = 4–9): **a 48³ run at these
parameters has no inertial range, so its "C_K" is a band amplitude, not a
Kolmogorov constant, and the 5/3-based Route A is ill-posed.** The
curve-position mismatch is therefore a *resolution statement*, not a
falsification of the two-route consistency. The designated fix is the
P5b machinery (96³, and/or lower ν at 48³ with k_max/k_η ≥ 2): rerun this
experiment unchanged on a resolved field — the Route-A side then becomes
meaningful and the real cascade's distance from the classical point
becomes a number.

---

## 6. Reproducibility of the P4 artifacts (T-D0)

* **Determinism of the committed protocol:** two independent replays of
  the first 200 steps produce bitwise identical spectra
  (`max|Δû| = 0.0e+00`), and the replay matches the main run's step-200
  state bitwise. The committed source pins its trajectory completely.
* **The shipped `p4_run.log` is a variant artifact:** its final line names
  `/home/z/my-project/build/research_col_smar/...` — a build-tree copy
  whose `p4_dns_les.py` differed from the committed one (the tree does not
  survive). The committed code's trajectory differs from the log from
  step 200 on (E: 0.4633 vs 0.4777; max |ΔE| = 2.2·10⁻²), and its own
  stationarity values are `Re_λ = 167.6`, `ε = 5.70·10⁻³` (log: 145.5,
  2.61·10⁻² — consistent with a different forcing/dissipation balance in
  the variant). All statistics in this research come from the committed
  source; the mismatch table is pinned in the protocol
  (`provenance.T-D0_log_mismatch`). Future P4-based work should treat the
  committed-code trajectory as the canonical one.

---

## 7. Consequences for the b-bridge program

1. **The dynamic-procedure correction is the deliverable.** The measured
   `ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩)` on DNS at Δ = 4dx equals ~1.10 × the base
   `B(0)` — an O(1) forward-signed correction that any dynamic-Smagorinsky
   evaluation at coarse test filters must carry. This is the first
   DNS-level quantification of the phase-coherence channel.
2. **The separation theorem survives the transfer:** κ_S shield ≤ 7·10⁻⁵
   against a Route-B shift of O(1) relative — the b-input remains
   detectable in exactly one channel, on turbulence as on synthetics.
3. **The coherence base is measured:** `N_G(0) = 2.58·10⁻⁴` at Δ = 4dx
   (forward, 24/24 snapshots) — the object that supplies the "remaining
   79 %" of No. 3's synthetic-field framing. Its filter-width dependence
   (Δ = 2, 3, 4, 6 dx, sharp and Gaussian) is the next measurement axis;
   the repo's a-priori machinery already evaluates it per filter.
4. **Route A needs a resolved field.** The 48³ committed run has no
   inertial range (k_max/k_η = 0.84); the two-route consistency on the
   real cascade becomes testable on the P5b resolution. Until then the
   curve position of the real cascade is quantified by Route B alone
   (`C_s^B = 0.034`, `C_K-implied ≈ 12` — the value Route A *would* need
   from the spectrum).

---

## 8. Reproduction

```
cd <repo root>/research_col_smar/code/python
python3 04_dns_unified_functional.py     # ~6-8 min, numpy-only, deterministic
```

imports `p4_dns_les.py` and `02_b_response_experiment.py` from the same
directory (SHA-256 of both recorded as provenance) and writes
`p4d_dns_functional.json`: spin-up E-track, determinism check, log-mismatch
table, 24-snapshot ensemble, the four sweep blocks (raw-rotation rows,
probe/b-family fits), the curve block, gates, `all_pass`, source hash.
Reference output of the 2026-12-10 run:

```
[P4-D] determinism: replay-vs-replay 0.0e+00, replay-vs-main 0.0e+00
[P4-D] ensemble: eps=0.0057 Re_lam=167.6 NG0=+2.5823e-04 kappa_f=1.1385
       N1=+4.5660e-03 CK_fit=3.300
[P4-D] sweep snap  0: fit c1/N1=1.000040  NG_odd(b)/pred=0.9922  k_odd(b)=-0.0069%
[P4-D] gate T-D0_determinism: OK     ... (TD1-TD4 all OK)
[P4-D] ALL_PASS = True
```

Conventions: those of No. 2/3 (kinetic E(k), `|S̄| = √(2 S:S)`, sharp test
filter Δ = 4dx, Leonard-form `N_G`, zero-Nyquist derivatives,
ε-regularized ω̂) applied to the committed P4 protocol (rfft half-grid DNS,
2/3-dealiased, white-in-time solenoidal forcing, `P_INJECT = 0.1`,
`FCUT = 2.5`).

---

## 9. v2 extension (2026-12-11): the measurement program around the DNS ensemble

The four designated follow-ups of §7 are now executed — all on the same
pinned trajectory, which Research No. 5 reproduces **bitwise** against
the §1.1 ensemble (gate G1: max abs diff = 0.0 against the committed
protocol).

### 9.1 The filter-width axis, measured (Research No. 5)

§7.3 named the Δ-dependence of N_G(0) and κ_S(Δ) the next measurement
axis. No. 5 sweeps ten filter configurations (Δ/dx ∈ {1,2,3,4,6} ×
{sharp, gaussian}): κ_S(Δ) sits on the near-Gaussian plateau
[1.1385, 1.1467] everywhere resolved (the §1.2 near-Gaussian value
1.1385 is the plateau's center of mass, not a lone point); N_G(Δ) grows
monotonically on the sharp family (5.18·10⁻⁵ → 2.99·10⁻⁴ over Δ = 2→6,
with the structural Leonard zero +5.3·10⁻⁹ at Δ = dx) and stays
width-robust on the Gaussian family; the Route-B share C_s^B/C_s,A
climbs 0.125 → 0.335, and the C_K-implied inversion falls
4562 → 6.4 — the §5 resolution statement as a directed curve.

### 9.2 The dynamic-procedure b-correction, delivered (Research No. 6)

§7.1 named `ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩)` "the deliverable". No. 6 derives
the exact O(s) response of the full dynamic Germano-Lilly constant —
`dC = (A₁D − AD₁)/D²` with explicit insertion functionals for the L and
M kernels at both filter levels — and verifies it to **1.1·10⁻⁷** on
these DNS snapshots. The measured b-shift of the dynamic constant,
`dC·b ≈ −(0.96–1.11)·10⁻⁴`, exceeds the dynamic base magnitude by
factors 8.4–136: at coarse test filters the coherence channel is the
leading response of the procedure, and the even channel stays ≤ 0.3 %.
The §3 statement ("the triad carrier barely moves while the Germano
carrier moves O(1)") extends to the dynamic level unchanged.

### 9.3 The statistical frame (Research No. 7)

The synthetic anchor of the transfer (the 4-field protocol) gains
population form on 16 fresh realizations: the manufactured-constant
fraction `0.208 ± 0.011` (16/16 in band — the pinned 0.209–0.224
inside), the w³-turnover `c₃ = −0.432 ± 0.030` (so the §2 contrast
"DNS cubic channel 46× weaker" becomes a ~14σ population statement),
forward sign 16/16, κ_S shield ≤ 0.13 % worst case.

### 9.4 What remains open

The one axis this trajectory cannot supply is **between-run scatter**:
all v2 measurements inherit the single forcing realization of the
committed P4 protocol. An ensemble over independent forcing streams
(same engine, different seeds) is the designated No. 8 — the machinery
of No. 4–7 runs on it unchanged.
