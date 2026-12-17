# NUMBERS_GUIDE.md — how to read, interpret and verify every number of this module

> **Audience:** the module owner and any reviewer who receives the archive
> and asks the three practical questions: *what do these numbers mean, which
> tests must be run, and how does all of this land in the repository.*
> **Contract:** every number printed in `README.md` / `README.ru.md` is
> registered in `docs/CLAIMS.json` (protocol → JSON pointer → tolerance) and
> re-derived by `bb claims`. This guide explains what the numbers *say*, not
> what they *are* — the values live in `data/`, and nothing here overrides
> them.

---

## 1. Where every number lives

The module has four number layers. Never quote a number that cannot be
traced through all four:

| layer | file | what it holds |
|---|---|---|
| measurement | `data/p*.json` (12 protocols) | the raw pinned values, gates, `all_pass`, `integrity.sha256_of_code` |
| engine truth | `engine/bb_core.py` | the closed forms (master relation, two routes, universality curve) recomputed, not stored |
| claims ledger | `docs/CLAIMS.json` (98 claims) | every README headline with its protocol, JSON pointer and tolerance |
| documentation | `README.md`, `README.ru.md`, `theory/` | the prose that must match the ledger (drift is a bug) |

The trace of one number, end to end (the Lilly anchor):

```
data/p1a_kappa_audit.json  →  reference_point.C_s_lilly_1966 = 0.17326
docs/CLAIMS.json           →  id "n1_lilly", tol 1e-4
engine/bb_cli.py claims    →  recomputes the protocol value, reports the drift
README.md                  →  "C_s(κ_S = 1) = 0.17327 vs Lilly 0.17326 (Δ = 6·10⁻⁶)"
```

If any link disagrees, the ledger flags it (`verify` reports `drifted`);
the fix is always made in the *documentation*, never by re-typing the
protocol.

## 2. How to read a protocol JSON

Every `data/p*.json` carries the same skeleton:

* `gates` — the pre-registered thresholds; `gate_results` — the measured
  values; `all_pass` — the verdict;
* `provenance` / `integrity.sha256_of_code` — which exact source produced
  the numbers (hash it back before you trust a rerun);
* **gate register** — each gate's threshold, measured value and verdict,
  with its diagnosis. A protocol without a visible gate verdict is not
  "better"; an explicit register is the module's honesty marker.

## 3. The headline numbers and what they mean

### 3.1 The constant and the two routes (№1–№3) — confirmed, machine-level

* `b = 1/(4π + 2√3) = 0.0623811941`, `θ_b = arcsin(b) = 0.0624217236` —
  the geometric input of the whole program.
* κ_S ladder: Gaussian exact **1.1418394**, DNS(TG, t = 6) **1.6058**
  (protocol MC 1.141818, rel err 1.9·10⁻⁵).
* `C_s(κ_S = 1) = 0.17327` vs Lilly 1966/67 **0.17326** (Δ = 6·10⁻⁶) —
  the master relation reproduces the classical constant at the classical
  intermittency.
* №2's theorem checks are at 10⁻¹⁵…10⁻¹⁶ (T1 3.6·10⁻¹⁶, T2 1.4·10⁻¹⁵,
  T4 8.2·10⁻¹⁶) and the N_G probe linear at **4.3·10⁻¹⁰** — the response
  machinery is exact, not fitted.
* №3: J1 two-route determinism **6.7·10⁻¹⁶**; the injected share of Route B
  **20.9–22.4 %**; the route separation **×51–2080**.

**Interpretation:** the *algebra* of the program is machine-exact. Nothing
in №1–№3 is a statistical claim; do not attach error bars to them.

### 3.2 The DNS measurement (№4, №8) and its honest uncertainty (№10)

№4 pins `N_G(0) = +4.15·10⁻⁴` on 24/24 snapshots, b-shift 0.114–0.138,
`C_s^B = 0.113` (ensemble mean; the Δ = 4dx curve position reads 0.116),
C_K-implied 2.33–2.42. №8 shows the forcing stream is a first-order
input (between-stream spread ±6 % on the committed four-stream pool;
±55 % was the pre-extension spread).

№10 turns that into the inferential statement — **read it as follows**:

* the **sign** of the coherent base is resolved: 96/96 snapshots, 100 % of
  4000 bootstrap replicates, all four leave-one-stream-out subsets positive
  (b-shift 0.114 / 0.117 / 0.116 / 0.120);
* the **magnitude is resolved too**: the two-stage 95 % interval of
  `N_G(0)` is **[+3.02, +4.75]·10⁻⁴** (t = 14.3) and of the b-shift
  **[0.091, 0.143]** — both exclude zero;
* the variance decomposition says *why*: η²_between = 0.34 on the
  coherence base N_G(0) itself (0.87 on N⁽¹⁾, 0.056 for ε) — the forcing
  stream is a first-order input of the magnitude;
* the positive control works: the κ_S interval [1.1424, 1.1701] sits on the
  measured plateau; the interval [1.1198, 1.1618] also contained
  the exact Gaussian 1.1418394.

**Interpretation:** quote *"N_G(0) = +3.88·10⁻⁴, two-stage CI
[+3.02, +4.75]·10⁻⁴, t = 14.3 — sign and magnitude resolved"* — never
the bare point without the interval. The cluster bootstrap is correct
in leading order (No.22); the recommended interval is the two-stage t(3). This is the program's most important
negative result, and it designates the next experiment (more forcing
streams, ROADMAP R5).

### 3.3 The filter axis (№5, №11) — the channel is real, and it decays

* №5: κ_S plateau [1.1385, 1.1467]; Route-B share grows 0.035 → 0.920
  with Δ (sharp; Gaussian 0.63 → 0.70); forward fraction 100 % at every
  Δ ≥ 2.
* №11: the b-shift ratio `r(Δ)` is O(1) at every *resolved* width
  (sharp Δ = 2/3/4 dx: **0.29 / 0.17 / 0.13**; Gaussian 2/4/6:
  **0.10 / 0.08 / 0.06**) and decays to **0.061** at Δ = 6 dx sharp.
  The blanket hypothesis `r ≥ 0.5` everywhere was
  **refuted by the measurement** and re-registered as the defensible
  "the channel does not vanish" (`r ≥ 0.25`).
* Δ = dx is the **Leonard structural zero** (base and odd coefficient
  vanish together) — reported, never gated, excluded from the response
  gates by an explicit rule in the protocol.

**Interpretation:** "O(1) on resolved widths, decaying on coarsened ones"
is the *measurement*; a constant-channel claim would be wrong. The κ_S
shield is ≤ 9.35·10⁻⁴ — the claims ledger caught the stale 9.3·10⁻⁴ quote
in this very pass; that is the ledger doing its job.

### 3.4 The ladder (№9) — the negative result that designates the next run

Re_λ 166.9 → 119.7 → 81.5 → **61.7** (−63 %) buys k_max/k_η 1.24 → **3.32**;
the fit band goes *steeper*, not Kolmogorov-like (slope −3.34 → **−9.73**,
C_K fit 3.19 → 0.11, residual 0.50 → 2.29); the coherent base falls
**18.7×** while its sign survives 48/48.

**Interpretation:** the Route-A side of the universality curve **cannot be
repaired at 48³** by trading viscosity for resolution. The only way to the
Route-A side of the curve position is the 96³ run (P5b) — the ladder
quantifies exactly what it costs.

### 3.5 The environment qualifier — 8.5·10⁻¹⁴ is not an error

№5's G1 and №11's K1 compare a chaotic 48³ trajectory against the pinned
№4 rows. In the environment that produced the pinned protocols the
difference is **0.0e+00**; in another numerical environment (different
BLAS/FFT ULPs) it is **8.5·10⁻¹⁴** — one part in 10¹³ of a quantity of
order 10⁻⁴, amplified from a 1-ULP FFT difference by chaotic dynamics.
The failing rerun is **kept** (`data/p5e_environment_audit.json`,
`all_pass = false`) and the gates are registered as *machine-precision*
reproduction (≤ 10⁻¹²). Within one environment the code is exactly
deterministic (№4's replay gate = 0.0e+00).

**Interpretation:** a G1/K1 deviation at ~10⁻¹⁴ means *different computer,
same physics*. It is filed, not hidden — that is the module's convention.

### 3.6 The φ-monograph audit numbers (L17) — how to present them to the author

The companion audit (`research_col_smar/reports/PHI_MONOGRAPH_VERIFICATION.md`)
checked the advisor's monograph independently. The numbers fall into three
groups with different rhetorical weight:

1. **Confirmed at machine level (lead with these):** the φ-algebra
   (max residual 4.4·10⁻¹⁶), the Fibonacci spectrum (max |μ − φ| =
   6.97·10⁻³, identical to table X.6, Binet monotonicity 0 violations),
   the RG cascade (measured multiplier 0.381966006 vs exact 1/φ²
   0.381966011, deviation 1.4·10⁻⁸ — "the strongest result of the
   monograph"), and the cross-language Julia↔Python check (24/24 PASS,
   1.9·10⁻¹⁴).
2. **New strict theorems (offer as contributions):** for `a·b·b·c`
   quadruplets the zero-drift condition has **no solutions** (Cassini ±1
   + domination F²ₖ₊₁·m_M, root scan 0/6); for `a·a·b·b` the system
   degenerates into a one-parameter family on which the φ-geometry is
   constructive (residual 1.3·10⁻¹⁶); the appendix-B procedure numerator is
   **identically zero** under x-mirror symmetry (max |C_s²| = 2.2·10⁻¹⁸)
   and negative on **42/42** asymmetric scans (backscatter → `null`);
   the control pair (80, 120) gives C_s = 6.2·10⁻³ > 0.
3. **The two LOSSES (present as configuration-class mismatches, not as
   refutations of the program):**
   * the measured dominant shape frequency ν̂(R₂) = **4.96** vs the
     (D.5b) prediction 21.68 (off by ×4.4, tolerance 15 %) — (D.5) was
     derived for *rigid rotation*, while §2's geometry is two-parabolic
     and not a relative equilibrium at all;
   * the (D.6b)→(D.7)→(D.8) chain is internally inconsistent:
     α₂ = **0.0119** vs the stated 0.82 (×69), two forms of (D.7) give
     γ = 2.0·10⁻⁴ and 1.9·10⁻⁵ vs the stated 0.0031, so τ_φ = 1/γ ≈
     **4908** (and 52755) turnovers vs the stated 322.
   The corrected lifetime **strengthens** the monograph's longevity
   conclusion — say that explicitly. The constructive path: tie (D.5) to
   the actual ansatz, recompute (D.6b)–(D.8), replace the scale-similarity
   numerator with a dynamic (Germano) pair, and accumulate φ-statistics on
   a 2D inverse-cascade ensemble (the DNS bridge itself is validated:
   ρ̂ = 1.6164 vs φ = 1.6180, 0.10 %).

## 4. Which tests to run, in what order

The test ladder, cheapest first (all numpy-only, no network):

```bash
cd research_b_bridge/engine
python3 bb_cli.py selftest        # 16 engine checks          (~2 s)
python3 bb_cli.py verify          # manifest + claims + gates (~5 s)
python3 bb_cli.py export          # rebuild the web bundle    (~2 s)

cd ../code
python3 10_error_budget.py        # №10, ~5 s   (bootstrap over the pinned ensemble)
python3 02_b_response_experiment.py  # ~1.5 min
python3 03_joint_universality.py     # ~3 min
python3 06_dynamic_b_procedure.py    # ~6 min
python3 05_filter_scaling.py         # ~5 min (DNS trajectory is cached)
python3 11_b_response_filter_axis.py # ~6 min (same cache)

# the full ladder (re-simulates the DNS trajectories; ~35 min on a fast box)
cd .. && make studies
```

What "green" means at each rung:

| rung | green | red means |
|---|---|---|
| selftest | 16/16 | the engine and the protocols disagree — stop, do not ship |
| verify | files 0 mismatched, claims 0 drifted, studies 11/11, gates 52/52 | a file changed without a manifest regen, or a README number drifted from its protocol |
| №10 | `ALL_PASS = True` | the statistics layer broke (seed/data drift) |
| №2/№3/№6 | `ALL_PASS = True`, theorem residuals ≤ 10⁻⁷ | the algebra moved — regression in `sk_core*` |
| №5/№11 | gates OK; G1/K1 ≤ 10⁻¹² | trajectory changed; 8.5·10⁻¹⁴ = a different environment (see §3.5), not a bug |
| №1 | protocol written to the master-track `results/` | tensor dumps missing → point `B_BRIDGE_RESULTS` at `research_col_smar/results/` |

The decision rule for a red gate is the module's own convention: **file it
in the protocol, diagnose, re-register the gate only if the original
criterion was indefensible — never silently re-tune a threshold.**

## 5. How all of this lands in the repository

The folder is self-contained and lands as one directory:

```bash
# 1. copy the folder into the repository
cp -r research_b_bridge  /path/to/navier-stokes-b/research_col_smar/

# 2. verify the manifest (the audit contract)
cd /path/to/navier-stokes-b/research_col_smar/research_b_bridge
sha256sum -c MANIFEST.sha256

# 3. re-run the cheap rungs before committing
(cd engine && python3 bb_cli.py selftest && python3 bb_cli.py verify)

# 4. commit
git add research_col_smar/research_b_bridge && git commit -m "research_b_bridge v3.1"
```

After **any** future edit: regenerate the manifest, re-export the web
bundle, re-verify:

```bash
(cd engine && python3 bb_cli.py manifest --build && python3 bb_cli.py export \
 && python3 bb_cli.py verify)
```

The web front-end (`web/`) needs no build step — it works from `file://`
and reads `web/data/bundle.js`, which `bb export` regenerates from the
pinned protocols. **No number in the site is typed by hand**, so the site
cannot drift from the data. The gallery carries the SVG figures and the
six animated GIFs (`"gif": true` in the bundle).

## 6. One-paragraph summary for the reviewer

The algebra (№1–№3) is machine-exact; the DNS channel (№4/№8/№11) is real,
forward, O(1) on resolved filter widths and decaying on coarsened ones;
the statistics (№10) resolve the *sign* of the coherent base and honestly
leave its *magnitude* open at four streams, designating more streams as
the next experiment; the ladder (№9) shows the 48³ route cannot repair the
Route-A side; the engine (`bb verify`) keeps the documentation and the
data from drifting; the monograph audit confirms the φ-core at machine
precision, contributes three theorems and two honest LOSSES that are
configuration-class mismatches — with the corrected lifetime (τ_φ ≈ 4908
turnovers) *strengthening* the monograph's own conclusion.


## The v4 numbers (No.13–No.18)

| number | protocol pointer | value | reading |
|---|---|---|---|
| `k_max/k_eta` (96³, Nyquist) | `p13m…stationary_diagnostics.kmax_over_keta_nyquist` | 4.861 | the resolution corner is reached (W2) |
| forward fraction (96³, window B) | `p13m…coherence_channel.NG0_positive_fraction` | 1.00 | the sign claim is energy-scale invariant (W3) |
| energy-budget ratio (probe / windows) | `p13m…energy_budget_diagnosis` | −1.99 / −3.69 / −3.14 | the protocol is decay-dominated — the W1/W4 cause |
| `N_G(0)` pooled (k = 16) | `p14n…intervals.NG0.point` | +3.978·10⁻⁴ | the magnitude, resolved |
| hierarchical CI (k = 16) | `p14n…intervals.NG0.two_stage_hierarchical.{lo,hi}` | [+3.778, +4.178]·10⁻⁴ | closed, t = 42.3 at df = 15 |
| forward census | `p14n…backscatter_census.forward_fraction_of_streams` | 16/16 | no backscatter draw in the pool |
| conditional r (k = 10 / 16) | `p15o…conditional.b_shift_ratio.point_forward` (+ `k16_pair`) | 0.122 / 0.120 | the forward-class response ratio |
| CP census interval (k = 10) | `p15o…census.cp_interval` | [0, 0.308] | the exact two-implementation interval |
| c\* = N_G(0)/N⁽¹⁾ | `p15o…data_selected_constant.c_star` | 0.5145 | the b-free data-selected constant |
| S5 window-B forward fraction | `p16p…persistence.424246.fwd_fraction_B` | 1.00 | the X2 state is a transient |
| cross-method forward fraction | `p17q…cross_method.forward_fraction` | 1.00 | the sign claim is solver-independent |
| selection percentile of b | `p18r…selection_percentile.value` | 0.6715 | b is unremarkable: the №25 closed form saturates at 2/3 |

The interpretation rules of the earlier sections (interval vs point, the
state qualifier, the "filed ≠ hidden" convention) apply unchanged.
