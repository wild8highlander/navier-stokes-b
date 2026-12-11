# code/ — the b-bridge research track (Research No. 1–18)

The executable layer of the phase-coherence program: deriving the
Smagorinsky–Kolmogorov constants from the geometric correction
`b = 1/(4π + 2√3)` through the chain
**`b → phase coherence → transport statistics → (C_K, C_s)`**,
with the κ_S-corrected master relation
`C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S)` as the hub.

NumPy-only for the studies; Matplotlib for the figures. No network,
no tuning, no environment variables. Every script writes a pinned,
SHA-256-stamped protocol.

The sibling folder `../engine/` is the **management and calculation
layer** over these studies: a single source of truth (`bb_core.py`), a
protocol registry with normalised gate forms (`bb_registry.py`), a
claims ledger that keeps the prose honest (`bb_claims.py`), and a web
exporter (`bb_export.py`). It never re-runs or rewrites a pinned study —
it reads the committed protocols and re-derives their numbers.

| File | Role | Runtime | Output |
|------|------|---------|--------|
| `01_audit_kappa.py` | **No.1** — executable κ_S moment-closure audit: the two error sites of the master relation, the exact Gaussian benchmark, Route A vs Route B. Locates the master-track tensor dumps by upward search from its own placement (or `B_BRIDGE_RESULTS`) | seconds | `p1a_kappa_audit.json` (→ the master-track `results/`) |
| `sk_core_kappa.py` | **No.1** — additive κ_S-explicit patch of the master-relation core (non-breaking; `master_cs(C_K, kappa_s)` reproduces `sk_core.lilly_cs` at `κ_S = 1` bit-for-bit) | import-time | — |
| `sk_core.py` | **No.1/№4** — pinned byte-identical copy of the master-track core (`SHA-256 263c64b0…`); the dependency of `p4_dns_les.py`, shipped so №4 runs self-contained | import-time | — |
| `02_b_response_experiment.py` | **No.2** — THE module: exact structure of `B_θ`, symmetry theorems (odd–even split, O(3)-equivariance), the response calculus (`A₂, A₃, B₂, B₃, Λ₁, Λ₂, M3⁽¹⁾`), the unified coherence functional; grid 48³, seed 20261210, four protocol fields | ~1–2 min | `p2b_b_response.json` |
| `03_joint_universality.py` | **No.3** — theorems J1–J4: two-route determinism, the b-response of the curve, the balance angle, the physical-angle verdict (imports `02` by path, same fields) | ~2–3 min | `p3c_joint_universality.json` |
| `04_dns_unified_functional.py` | **No.4** — the unified coherent functional on P4 DNS: `germano/kappa/m3_coefficients` over the stationary ensemble, the b-shift of the Germano numerator, the κ_S shield, the curve position (imports `02` + `p4_dns_les.py` by path) | ~5–7 min | `p4d_dns_functional.json` |
| `05_filter_scaling.py` | **No.5** — the filter-width axis (the №1 §5 / №4 §7.3 follow-up): κ_S(Δ), N_G(Δ) and the two-route gap over Δ/dx ∈ {1,2,3,4,6} × {sharp, gaussian}; gate G1 = bitwise reproduction of the pinned №4 ensemble | ~3–4 min | `p5e_filter_scaling.json` |
| `06_dynamic_b_procedure.py` | **No.6** — the b-response of the dynamic Germano-Lilly constant: the exact O(s) insertion theorem `dC = (A₁D − AD₁)/D²` (T-6B, verified to 1.1·10⁻⁷), the measured O(10) b-shift, the backscatter-fraction honesty report | ~5–6 min | `p6f_dynamic_b_procedure.json` |
| `07_ensemble_robustness.py` | **No.7** — 16 fresh realizations (8 gauss + 8 coherent, seed 20261211): the manufactured constant, the w³-turnover coefficient and the even-channel spread as ensemble distributions | ~5–7 min | `p7g_ensemble_robustness.json` |
| `09_viscosity_ladder.py` | **No.9** — the viscosity ladder (the 48³-accessible subset of ROADMAP R1): the P4 protocol re-run at ν ∈ {0.0035, 0.005, 0.0075, 0.01}, trading Re_λ for resolution; the canonical rung is cross-checked against the pinned №4 ensemble (gate V1, 5 %); Re_λ and k_max/k_η must move monotonically (V2, V3). **Resumable**: every finished rung is cached under `../cache/` keyed by the SHA-256 of the DNS engine | ~12–14 min per rung | `p9i_viscosity_ladder.json` |
| `10_error_budget.py` | **No.10** — the statistical error budget: a two-level ANOVA (ensemble → stream) of every headline quantity, a hierarchical bootstrap (B = 4000, seed 20261212), leave-one-stream-out, and a two-stage t(3) interval. It answers the question v2 never asked: **which numbers are statistically resolved, and which are not** (the first design of the budget failed its own E1 gate and is recorded, not hidden) | ~2–3 min | `p10j_error_budget.json` |
| `11_b_response_filter_axis.py` | **No.11** — the b-response of Route B along the filter-width axis: the coherence channel r(Δ) = b·N⁽¹⁾/N_G(0) on the **real cascade**, over eight test-filter configurations (sharp/gaussian × Δ/dx ∈ {1,2,3,4,6}); gates K1–K6, of which two (K1, K6) failed at the first design and were re-registered against the resolved configurations — the failures are recorded in the protocol | ~15 min | `p11k_b_response_filter_axis.json` |
| `12_stream_extension.py` | **No.12** — the k = 10 pool (S5–S10) and the closed N_G(0) interval; the first filed finding (X2) | ~30 min | `p12l_stream_extension.json` |
| `13_resolution_96.py` | **No.13** — the 96³ P5b execution: the grid-generic diagnostics port (pinned bitwise by W0a/W0b), the resumable `--budget` checkpoint runner, the two-window spin-up study, the decay-dominated energy-budget diagnosis | ~45 min | `p13m_resolution_96.json` |
| `14_stream_campaign.py` | **No.14** — the S11–S16 campaign: the k = 16 pool, the closed-and-tighter interval (t = 5.66), the 1/16 census | ~30 min | `p14n_stream_campaign.json` |
| `15_state_conditional_r.py` | **No.15** — the state-conditional machinery: the forward-class r excludes zero at k = 10 and k = 16; the exact Clopper-Pearson census (two independent implementations); the 30–50-flow sampling plan | ~ s | `p15o_state_conditional_r.json` |
| `16_backtransfer_state.py` | **No.16** — the X2 anatomy: bitwise window-A reproduction of the pinned rows, the +1600-step extension, the transient verdict, the state diagnostics | ~27 min | `p16p_backtransfer_state.json` |
| `17_cross_method_check.py` | **No.17** — the independent RK4/rotation-form solver on the pinned protocol: the sign claim survives (24/24), the magnitudes entangled with the decay stage (filed) | ~25 min | `p17q_cross_method.json` |
| `18_control_b_nulls.py` | **No.18** — the control-constant study: c* = N_G(0)/N⁽¹⁾ = 0.0485, the selection percentile 14.6 %, b data-compatible | ~ s | `p18r_control_b.json` |
| `p4_dns_les.py` | master-track DNS engine (forced Leray 48³, IFK-RK2), **pinned copy** — SHA-256 `e87482e7…` matches the provenance record of protocol No.4 | — | — |
| `08_multistream_ensemble.py` | **No.8** — the between-run ensemble: four forcing streams of the committed P4 protocol (gate S1 = bitwise stream-0 vs the pinned №4; 96/96 forward; the b-shift with a population error) | ~18–20 min | `p8h_multistream.json` |
| `make_figures.py` | regenerates the figures in `../assets/` **from the pinned protocols only**; re-asserts `b = 1/(4π+2√3)` against all six protocols at startup. Default: fig7–9 only (the pinned fig1–6 assets stay byte-stable); `--all` regenerates everything | ~10 s | `../assets/` |

## Run the whole track

```bash
python3 01_audit_kappa.py            # → p1a_kappa_audit.json   (needs the master-track tensor dumps)
python3 02_b_response_experiment.py  # → p2b_b_response.json   (all_pass = true)
python3 03_joint_universality.py     # → p3c_joint_universality.json (all_pass = true)
python3 04_dns_unified_functional.py # → p4d_dns_functional.json     (all_pass = true)
python3 05_filter_scaling.py         # → p5e_filter_scaling.json     (all_pass = true)
python3 06_dynamic_b_procedure.py    # → p6f_dynamic_b_procedure.json (all_pass = true)
python3 07_ensemble_robustness.py    # → p7g_ensemble_robustness.json (all_pass = true)
python3 08_multistream_ensemble.py   # → p8h_multistream.json (all_pass = true)
python3 09_viscosity_ladder.py       # → p9i_viscosity_ladder.json (resumable; ~50 min for the four rungs)
python3 10_error_budget.py           # → p10j_error_budget.json (all_pass = true)
python3 11_b_response_filter_axis.py # → p11k_b_response_filter_axis.json
python3 12_stream_extension.py       # → p12l_stream_extension.json
python3 13_resolution_96.py          # → p13m_resolution_96.json (resumable --budget SECONDS)
python3 14_stream_campaign.py        # → p14n_stream_campaign.json (resumable)
python3 15_state_conditional_r.py    # → p15o_state_conditional_r.json (seconds)
python3 16_backtransfer_state.py     # → p16p_backtransfer_state.json (resumable)
python3 17_cross_method_check.py     # → p17q_cross_method.json (resumable)
python3 18_control_b_nulls.py        # → p18r_control_b.json (seconds)
python3 make_figures.py              # → ../assets/{,ru/}fig7..fig18 .png/.svg  (--all: fig1..fig18)
```

Protocols are written next to the scripts; the committed copies in
`../data/` were produced by exactly these sources (the rerun audit of
2026-12-11 confirmed №2/№3/№4 byte-identically and №5's G1 gate at
diff = 0.0). When №1 runs inside the full repository it writes to the
master-track `results/` — copy the protocol to `../data/` if you want the
module's pinned copy refreshed (the 2026-12-11 regeneration changed only
the recorded code hash; all numbers are unchanged).

## The engine layer (`../engine/`)

The studies are the *measurements*; the engine is the *management and
calculation layer* over them. It is a library plus a CLI, it reads the
committed protocols and never rewrites them.

```bash
cd ../engine
python3 bb_cli.py list          # the registry: 18 studies, EN/RU titles, verification state
python3 bb_cli.py show 10       # one study: gates, numbers, figure, theory links
python3 bb_cli.py verify        # re-check every gate of every protocol against its thresholds
python3 bb_cli.py claims        # the claims ledger: 90 printed numbers vs their protocol pointers
python3 bb_cli.py calc master   # the calculators (master-relation, routes, filter axis, budget, dynamic)
python3 bb_cli.py export        # regenerate ../web/data/bundle.{json,js} + copy the figures
python3 bb_cli.py manifest --build   # rebuild ../MANIFEST.sha256
python3 bb_cli.py selftest      # the self-test of the core against the pinned protocols
```

The web interface (`../web/`) is a **static, offline, build-free**
facade over the exported bundle: no CDN, no bundler, `file://`-safe
through `bundle.js`, EN/RU, dark/light. Every number on the site comes
from `bb_export.py`; nothing is typed by hand.

## Dependencies and reproducibility notes

* **Python ≥ 3.9, NumPy**; Matplotlib only for `make_figures.py`.
* The three FFT/Leray conventions fixed during the No.2 validation are
  documented in the theory doc §4.5: independent scalar synthesis per
  component; full `fftn` spectrum with Hermitian symmetry for the
  half-plane Leray projection; Nyquist bin `_KF[N//2] = 0.0`.
* **No.4** determinism: the committed protocol is bitwise deterministic
  (replay-vs-replay = 0.0e+00, gate `T-D0_determinism`); the shipped
  `p4_run.log` of the master track is *not* reproducible from the committed
  `p4_dns_les.py` — documented in the protocol (`T-D0_log_mismatch`).
* **No.5** gate G1 cross-checks its DNS trajectory against the committed
  №4 protocol `../data/p4d_dns_functional.json` at **bitwise** level —
  any engine/filter change that breaks №4 breaks №5 first.
* **No.1 rerun** needs the master-track tensor dumps
  `p5c_tensors_{dns,gauss}.f64` (produced by the P5c ensemble run of
  `research_col_smar/code/python/`); the pinned protocol
  `../data/p1a_kappa_audit.json` ships with this module.
* `p4_dns_les.py` is a **byte-identical copy** of the master-track file
  (`research_col_smar/code/python/p4_dns_les.py` on `main`); `sk_core.py`
  is its byte-identical dependency, included for self-containment; the
  canonical copies remain in the track.

## Relationship to the canonical research track

These files are byte-identical to the ones on the branch chain
`research/no2-b-response` → `research/no3-joint-universality` →
`research/no4-dns-functional`, where the track README of
`research_col_smar/code/python/` carries the full P1–P5 + b-bridge table.
This folder mirrors them for the self-contained theory module, in the same
way `research_predictability` mirrors its own engines. Research №5–11 live
only in this module (their payloads are v2/v3 work); see
`../docs/ROADMAP.md` for the designated next experiments and
`../docs/AUDIT_2026-12-11.md` for the v2→v3 addendum.
