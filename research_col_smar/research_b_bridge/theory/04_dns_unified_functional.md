# 04 — The unified coherent functional on P4 DNS fields: the response coefficients of a real cascade, the b-shift of the Germano numerator and the position on the universality curve

> **Program:** b-bridge / Research No. 4 (the DNS measurement promised by
> No. 3 §5.3: one pass of `germano/kappa/m3_coefficients` over the P4 DNS
> ensemble → `N_G(b)`, `M3(b)`, `κ_S(b)` and the curve position)
> **Status:** executed 2026-12-10; every number below is produced by
> `04_dns_unified_functional.py` and pinned in `p4d_dns_functional.json`
> (gates: 7 pass, `TD1_m31` filed — a first-class result, see §2;
> SHA-256 of the sources recorded).
> **Field:** forced Leray DNS of the committed `p4_dns_les.py` protocol —
> the sampled window of a slowly decaying forced-decay state (the ROADMAP
> R1 re-anchoring; 48³, ν = 0.0035, dt = 0.004, seed 424242, 24 snapshots
> × 10 steps after the pinned 1600-step spin-up), Re_λ = 119.5,
> ε = 2.64·10⁻³.
> **Machinery:** the exact response functions of Research No. 2/3
> (`02_b_response_experiment.py`) applied unchanged to DNS snapshots.

---

## 0. Executive verdict

1. **The response calculus transfers to a real cascade.** On DNS fields the
   θ = 0 coefficients of the unified functional are
   `N⁽¹⁾ = 8.35·10⁻⁴`, `M3⁽¹⁾ = 5.87·10⁻⁵`, `Λ₁ = 3.70·10⁻²`,
   `Λ₂ = −0.796`, and the small-s sweep verifies the linear response to
   **4·10⁻⁵** (probe-window fits, four snapshots: `c₁/N⁽¹⁾` =
   1.000040–1.000043) — the same machine-grade consistency No. 2/3
   established on synthetic fields, now on turbulence.
2. **On the real cascade the b-shift of the Germano numerator is a
   double-digit-percent correction.** `N_G(b) − N_G(0) = b·N⁽¹⁾` holds to
   ~1 % (the odd-part ratio 0.990–0.991), the sign is forward, and — the
   headline — at the test filter Δ = 4dx
   `b·N⁽¹⁾/N_G(0) = 0.114–0.138`: **the geometric coherence channel adds
   11–14 % of the dynamical base**, stably across the swept snapshots.
   The dynamic-procedure correction
   `ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩)` is a double-digit-percent term at this
   filter (No. 6 gives its exact form).
3. **The κ_S shield holds on turbulence.** The odd part of κ_S(Δ) at θ_b is
   ≤ 5.6·10⁻⁴ relative (max over the four swept snapshots): Route A stays
   b-neutral at the per-mille level on the real cascade, Route B is
   b-active — the separation theorem of No. 3 survives the transfer to DNS.
4. **The curve position is measured, and the Route-A side of it is
   resolution-limited.** Route B at Δ = 4dx gives
   `C_s^B = 0.1127` (ensemble; range 0.1091–0.1161, base numerator positive
   on all 24 snapshots); the universality-curve inversion pairs it with
   `C_K-implied = 2.33–2.52` (ensemble 2.42) against the prior 1.5. Route
   A on the same field: 0.1614 with the prior (1.43× above Route B),
   0.1224 with the measured band-fit `C_K = 2.17` (1.09× above). The fit
   band k = 4–9 sits at k·η < 1 — inside the dissipation-eddy range — with
   measured slope **−2.85**: there is no inertial range on a 48³ grid at
   these parameters, so the 5/3-based Route A is ill-posed here. The
   mismatch is a *resolution statement*, quantified and documented; the
   resolved 96³ window (No. 13) and the viscosity ladder (No. 9) are the
   designated continuations.
5. **Reproducibility finding.** The committed protocol is bitwise
   deterministic (replay-vs-replay = 0.0e+00, replay-vs-main = 0.0e+00);
   its own trajectory is the pinned one for this research. The shipped
   `p4_run.log` is a variant artifact (a build-tree copy whose trajectory
   differs from the committed code, max |ΔE| = 0.114 at step 400); the
   mismatch table is pinned in the protocol (`T-D0_log_mismatch`), not
   hidden.

---

## 1. The measurement on the real cascade

### 1.1 Field and ensemble

The pinned P4 protocol of the committed source (identical constants, IC
and rng stream; determinism verified by bitwise replay, §6):

| quantity | value |
|---|---|
| grid / ν / dt | 48³ / 0.0035 / 0.004 |
| spin-up | 1600 steps (E: 0.9950 → 0.0546) |
| ensemble | 24 snapshots × 10 steps |
| ε (ensemble) | 2.637·10⁻³ |
| u_rms / Re_λ | 0.306 / **119.5** |
| band-slope (free fit) | **−2.85** |

### 1.2 Ensemble statistics at the test filter Δ = 4 dx

| quantity | ensemble mean | range (24 snapshots) |
|---|---|---|
| `N_G(0)` | **+4.152·10⁻⁴** | +3.556 … +4.813·10⁻⁴ (100 % forward) |
| `κ_S(Δ)` (filtered) | **1.1527** | 1.1507 … 1.1548 |
| `κ_S` (raw) | 1.2110 | 1.2090 … 1.2131 |
| `⟨\\|S̄\\|³⟩(Δ)` | 0.1190 | 0.1089 … 0.1301 |
| `M3(0)` | −9.34·10⁻⁴ | −1.02 … −0.87·10⁻³ |
| `N⁽¹⁾` | 8.35·10⁻⁴ | 7.86 … 8.81·10⁻⁴ |
| `M3⁽¹⁾` | 5.87·10⁻⁵ | −1.56 … +13.7·10⁻⁵ |
| `Λ₁ / Λ₂` | +3.70·10⁻² / −0.796 | — |
| `C_K` band fit | 2.170 | 2.090 … 2.245 |

Two structural observations. First, `N_G(0) > 0` on every snapshot: the
real cascade carries a forward Germano correlation at Δ = 4dx — the
dynamical coherence base the b-program measures against. Second,
`κ_S(Δ) = 1.1527` sits 0.95 % above the exact Gaussian benchmark
1.141839 (No. 1 §4): at the test filter Δ = 4dx the filtered strain
amplitude is close to the Gaussian benchmark — the intermittency excess
is at the one-percent level on this grid.

---

## 2. T-D1 — the response coefficients on a real cascade

The θ = 0 functionals of the unified coherent functional (the *same
functions* as No. 2/3, applied unchanged) are well-defined on DNS fields,
and the small-s sweep (s = 0, ±b, ±2b, ±3b, raw rotation) verifies the
linear response per snapshot:

| snapshot | `c₁/N⁽¹⁾` (probe fit) | `c₁/M3⁽¹⁾` (probe fit) |
|---|---|---|
| 0 | 1.000040 | 1.000026 |
| 8 | 1.000041 | **0.9674 — filed** |
| 16 | 1.000042 | 0.999847 |
| 23 | 1.000043 | 1.000071 |

— 4·10⁻⁵ agreement for the Germano carrier on every swept snapshot. The
triad carrier holds the ratio at 1.0000 to within 3.3·10⁻⁴ on snapshots
0, 16 and 23; snapshot 8 is **filed, not tuned** (`TD1_m31`): its `M31 ≈
1.6·10⁻⁶` sits near zero, so the `c₁/M31` ratio is noise-dominated —
an ill-conditioned ratio, not a broken law. The pre-registered 5·10⁻³
band stays as registered; excluding near-zero-M31 snapshots from the
ratio is a new pre-registered criterion, not a tuning of this gate.

The one notable quantitative change against the synthetic protocol: the
cubic channel is **two orders of magnitude weaker** on DNS
(`c₃ ≈ −2.0·10⁻³` on the swept snapshots vs −0.42…−0.46 on the synthetic
fields) — within the b-family window the DNS response is essentially
purely linear, so the synthetic w³-turnover (No. 3 §3.2) is far outside
the DNS window.

---

## 3. T-D2 — the b-shift of the Germano numerator on the real cascade

At `s = b = 0.0623811941` (θ_b = 0.0624217236 rad), per snapshot:

| snapshot | `N_G(0)` | `b·N⁽¹⁾` predicted | odd part measured | ratio | `b·N⁽¹⁾/N_G(0)` |
|---|---|---|---|---|---|
| 0 | +4.813·10⁻⁴ | 5.494·10⁻⁵ | 5.443·10⁻⁵ | 0.9907 | **0.114** |
| 8 | +4.329·10⁻⁴ | 5.301·10⁻⁵ | 5.251·10⁻⁵ | 0.9905 | **0.122** |
| 16 | +3.896·10⁻⁴ | 5.097·10⁻⁵ | 5.048·10⁻⁵ | 0.9903 | **0.131** |
| 23 | +3.556·10⁻⁴ | 4.901·10⁻⁵ | 4.853·10⁻⁵ | 0.9901 | **0.138** |

(ensemble `b·N⁽¹⁾/N_G(0) = 0.114–0.138`; the ~1 % deficit of the ±b pair
against the prediction is exactly the DNS cubic term, `c₃b³`.)

**Reading.** At Δ = 4dx the geometric coherence injection at the physical
angle adds 11–14 % of the dynamical base, in the forward (dissipative)
direction, stably across the swept snapshots. Two consequences:

* The dynamic procedure gets a double-digit-percent b-correction at this
  filter: `ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩) ≈ (0.11–0.14)·B(0)`. Any
  dynamic-Smagorinsky evaluation at coarse test filters carries this term
  (No. 6 derives its exact insertion form).
* The triad carrier barely moves (`b·M3⁽¹⁾/M3(0) ≈ 0.4 %` at the ensemble
  level) while the Germano carrier moves 11–14 % of its base: the unified
  functional partitions the b-response very differently on DNS
  (`N⁽¹⁾/M3⁽¹⁾ = 14.2`) than on the synthetic fields (2.0–2.7 Gaussian,
  0.44–0.54 coherent) — the partition is a field-class diagnostic, not a
  universal constant, exactly as No. 3 concluded.

---

## 4. T-D3 — the κ_S shield on turbulence

The odd part of κ_S(Δ) at θ_b (direct ±b pairs):

| snapshot | κ_S odd shift at b |
|---|---|
| 0 | +0.037 % |
| 8 | +0.043 % |
| 16 | +0.052 % |
| 23 | +0.056 % |

— ≤ 5.6·10⁻⁴ relative (gate `TD3_kappa_odd`), more than two orders below
the Route-B shift (0.114–0.138), confirming on a real cascade the
selection-rule shield (T3) and the Route-A b-neutrality of No. 2/3. The
Route-A shield built from the same response coefficients: quadratic part
`b²·|Λ₂|/κ_S = 2.687·10⁻³`, linear part `b·|Λ₁|/κ_S = 2.005·10⁻³` (ratio
1.34 — the measured shield of atlas chain A3), with the measured odd
shift at θ_b sitting well inside that bound.

---

## 5. T-D4 — the position on the universality curve, and its resolution limit

Route B (per snapshot, Δ = 4dx): `B(0) = N_G(0)/(Δ²⟨|S̄|³⟩)`, ensemble
`B(0) = 1.270·10⁻²` ⇒ **`C_s^B = 0.1127`** (range 0.1091–0.1161). The
universality-curve inversion pairs it with **`C_K-implied = 2.42`**
(range 2.33–2.52).

Route A evaluated on the same field:
* with the classical prior `C_K = 1.5`: `C_s,A = 0.1614` — 1.43× above
  the Route-B value;
* with the band-fit amplitude `C_K^fit = 2.17`: `C_s,A = 0.1224` — 1.09×
  above it.

The reason the two Route-A evaluations do not close onto Route B is
measurable: the fit band has slope **−2.85**, not −5/3, and sits at
k·η < 1 — inside the dissipation-eddy range: **a 48³ run at these
parameters has no inertial range, so its "C_K" is a band amplitude, not
a Kolmogorov constant, and the 5/3-based Route A is ill-posed.** The
curve-position mismatch is therefore a *resolution statement*, not a
falsification of the two-route consistency. The designated continuations
are the resolved 96³ window (No. 13) and the viscosity ladder (No. 9,
k_max/k_η 1.50 → 3.50): rerun this experiment unchanged on a resolved
field — the Route-A side then becomes meaningful and the real cascade's
distance from the classical point becomes a number.

---

## 6. Reproducibility of the P4 artifacts (T-D0)

* **Determinism of the committed protocol:** two independent replays
  produce bitwise identical spectra (`max|Δû| = 0.0e+00`), and the replay
  matches the main run bitwise. The committed source pins its trajectory
  completely (gate `T-D0_determinism`).
* **The shipped `p4_run.log` is a variant artifact:** it names a
  build-tree output path; the committed code's trajectory differs from
  the log from step 200 on (E: 0.4086 vs 0.4777 at step 200; max
  |ΔE| = 0.114 at step 400), and its own stationarity values are
  `Re_λ = 119.5`, `ε = 2.64·10⁻³` (log: 145.5). All statistics in this
  research come from the committed source; the mismatch table is pinned
  in the protocol (`provenance.T-D0_log_mismatch`). Future P4-based work
  should treat the committed-code trajectory as the canonical one.

---

## 7. Consequences for the b-bridge program

1. **The dynamic-procedure correction is the deliverable.** The measured
   `ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩)` on DNS at Δ = 4dx equals
   (0.11–0.14)·B(0) — a double-digit-percent forward-signed correction
   that any dynamic-Smagorinsky evaluation at coarse test filters must
   carry. No. 6 delivers its exact insertion form.
2. **The separation theorem survives the transfer:** κ_S shield ≤ 5.6·10⁻⁴
   against a Route-B shift of 0.114–0.138 relative — the b-input remains
   detectable in exactly one channel, on turbulence as on synthetics.
3. **The coherence base is measured:** `N_G(0) = 4.15·10⁻⁴` at Δ = 4dx
   (forward, 24/24 snapshots). Its filter-width dependence
   (Δ = 1, 2, 3, 4, 6 dx, sharp and Gaussian) is measured by No. 5 —
   bitwise against this ensemble.
4. **Route A needs a resolved field.** The 48³ committed run has no
   inertial range (band slope −2.85); the two-route consistency on the
   real cascade becomes testable on the resolved windows. Until then the
   curve position of the real cascade is quantified by Route B alone
   (`C_s^B = 0.1127`, `C_K-implied = 2.42` — the value Route A *would*
   need from the spectrum).

---

## 8. Reproduction

```
cd <repo root>
python3 code/04_dns_unified_functional.py   # ~6-8 min, numpy-only, deterministic
```

imports `p4_dns_les.py` and `02_b_response_experiment.py` from the same
directory (SHA-256 of both recorded as provenance) and writes
`p4d_dns_functional.json`: spin-up E-track, determinism check, log-mismatch
table, 24-snapshot ensemble, the four sweep blocks (raw-rotation rows,
probe/b-family fits), the curve block, gates, filed finding, source hash.
Reference output of the 2026-12-10 run:

```
[P4-D] determinism: replay-vs-replay 0.0e+00, replay-vs-main 0.0e+00
[P4-D] ensemble: eps=0.00264 Re_lam=119.5 NG0=+4.1515e-04 kappa_f=1.1527
       N1=+8.3466e-04 CK_fit=2.170
[P4-D] sweep snap  0: fit c1/N1=1.000040  NG_odd(b)/pred=0.9907  k_odd(b)=+0.037%
[P4-D] gate T-D0_determinism: OK  ... TD2-TD4 OK;  TD1_m31 FILED (snap 8, M31=1.6e-06)
[P4-D] ALL_PASS = False (TD1_m31 filed)
```

Conventions: those of No. 2/3 (kinetic E(k), `|S̄| = √(2 S:S)`, sharp test
filter Δ = 4dx, Leonard-form `N_G`, zero-Nyquist derivatives,
ε-regularized ω̂) applied to the committed P4 protocol (rfft half-grid DNS,
2/3-dealiased, white-in-time solenoidal forcing, `P_INJECT = 0.1`,
`FCUT = 2.5`).

---

## 9. Extension (2026-12-11): the measurement program around the DNS ensemble

The four designated follow-ups of §7 are executed — all on the same
pinned trajectory, which Research No. 5 reproduces **bitwise** against
the §1.1 ensemble (gate G1: max abs diff = 0.0 against the committed
protocol).

### 9.1 The filter-width axis, measured (Research No. 5)

§7.3 named the Δ-dependence of N_G(0) and κ_S(Δ) the next measurement
axis. No. 5 sweeps ten filter configurations (Δ/dx ∈ {1,2,3,4,6} ×
{sharp, gaussian}): κ_S(Δ) stays inside the registered [1.10, 1.20] band
at every resolved width Δ ≥ 2 dx (sharp 1.148–1.182, Gaussian
1.167–1.198); N_G(Δ) grows monotonically on the sharp family
(1.55·10⁻⁴ → 4.68·10⁻⁴ over Δ = 2→6, with the structural Leonard zero
+2.6·10⁻⁷ at Δ = dx) and stays width-robust on the Gaussian family; the
Route-B share C_s^B/C_s,A climbs 0.035 → 0.920 (sharp), and the
C_K-implied inversion falls 134 → 1.7 — the §5 resolution statement as a
directed curve.

### 9.2 The dynamic-procedure b-correction, delivered (Research No. 6)

§7.1 named `ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩)` "the deliverable". No. 6 derives
the exact O(s) response of the full dynamic Germano-Lilly constant —
`dC = (A₁D − AD₁)/D²` with explicit insertion functionals for the L and
M kernels at both filter levels — and verifies it to **7.1·10⁻⁸** on
these DNS snapshots (T-6A at 5.6·10⁻⁹). The measured b-shift of the
dynamic constant, `dC·b ≈ −(6.8–7.9)·10⁻⁵`, moves the dynamic constant
by −2.5…−3.1 % of its base `C_dyn²(0) ≈ +2.6·10⁻³` (positive on 24/24
snapshots — no backscatter draw); the even channel stays ≤ 1.6·10⁻².
The §3 statement ("the triad carrier barely moves while the Germano
carrier moves double-digit percent") extends to the dynamic level
unchanged.

### 9.3 The statistical frame (Research No. 7)

The synthetic anchor of the transfer (the 4-field protocol) gains
population form on 16 fresh realizations: the manufactured-constant
fraction `0.208 ± 0.011` (16/16 in band — the pinned 0.209–0.224
inside), the w³-turnover `c₃ = −0.432 ± 0.030` (so the §2 contrast
"DNS cubic channel two orders weaker" becomes a population statement),
forward sign 16/16, κ_S shield ≤ 0.13 % worst case.

### 9.4 What remains open

The one axis this trajectory cannot supply is **between-run scatter**:
all measurements above inherit the single forcing realization of the
committed P4 protocol. An ensemble over independent forcing streams
(same engine, different seeds) is the designated No. 8 — the machinery
of No. 4–7 runs on it unchanged.
