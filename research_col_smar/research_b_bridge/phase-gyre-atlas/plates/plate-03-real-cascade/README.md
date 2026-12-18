<div align="center">

# 🌊 Plate III — The Response Spectrum on the Real Cascade

### **The pinned DNS ensemble answers: the exact shields survive, the near-shield BREAKS**

**B·BRIDGE study №30 (upstream `P30`) · 11/11 gates pass · one deterministic run (~7 min)**

[← Atlas README](../../README.md) · [← Plate II](../plate-02-frenet-torsion/README.md) · [Next plate →](../plate-04-transport-audit/README.md) · [🇷🇺 upstream RU twin](../../../docs/P30/30_dns_response_spectrum_ru.md)

</div>

---

| | |
|---|---|
| **Pinned protocol** | [`protocol/real-cascade.protocol.json`](protocol/real-cascade.protocol.json) (upstream `p30z_dns_response_spectrum.json`) |
| **Producing engine** | [`engines/protocolith_plate03_cascade.py`](../../engines/protocolith_plate03_cascade.py) (upstream `code/30_dns_response_spectrum.py`) |
| **Figure forge** | [`forges/gyreforge_plate03_cascade.py`](../../forges/gyreforge_plate03_cascade.py) (upstream `code/make_fig30.py`) |
| **Date** | 2026-12-18 |
| **Companions** | the synthetic-track spectrum of №28 ([Plate I](../plate-01-response-spectrum/README.md)), the DNS protocol of №4 (the pinned P4 trajectory, replayed exactly), the Beltrami no-go of №28 |
| **Scope** | the pinned P4 DNS (48³, seed 424242), 24 stationary snapshots; response measurements only — the rotated field is **never evolved** (that is [Plate V](../plate-05-dynamical-brake/README.md)) |

![Plate III — the response spectrum on the real cascade](figures/fig-plate03-real-cascade.png)

## 1 · The question

№28 measured the response spectrum of `B_θ` on four synthetic fields and found: two exact shields (energy pointwise; first-order helicity `H₁ = 0`), a **near-shield** for the enstrophy (`Ω₁/Ω₀ ≤ 2.3·10⁻⁶` on the Gaussian class), and the cubic Germano channel as the only strong `O(θ)` response. №4–№21 measured the b-shift of the Germano numerator on the real cascade. What no study had measured is the response **spectrum on the real cascade itself**: do the exact shields survive real turbulence, and what happens to the enstrophy near-shield when the field is a real, intermittent, cascade field?

The question matters because the two routes of the program are a response-spectrum statement: Route A lives on quadratic invariants, Route B on the cubic sector. If the shields were universal, the `O(b)` versus `O(b²)` split would hold on any field. The answer measured here is sharper and more interesting.

## 2 · The setup

The pinned P4 DNS protocol exactly as №4 runs it: **48³** periodic box, `ν = 0.0035`, `dt = 0.004`, 1600 spin-up steps, seed **424242**, the v2-g0fix engine (№27). Then the stationary ensemble: **24 snapshots, 10 steps apart** (the same ensemble on which №4 measured `N_G(0) = +4.15·10⁻⁴`).

On every snapshot the raw Rodrigues rotation about the local vorticity is applied at `θ ∈ {0.01, 0.02, 0.04, θ_b, 0.08}` and its mirror, and the odd/even response of four functionals is measured — the energy, the helicity, the enstrophy, and the cubic Germano-sector functional `F = ⟨u_i u_j S_ij⟩` — plus the exact first/second-order coefficients (`H₁, Ω₁, H₂, Ω₂, F₁`), the misalignment `μ = ⟨|n × u|/|u|⟩`, the parallel fraction `⟨|u∥|²⟩/⟨|u|²⟩`, and the b-shift of the filtered Germano numerator on 4 snapshots.

## 3 · The laws (all measured on the real cascade)

**L1 — the energy shield survives (exact).** `|B_θ u| = |u|` pointwise; worst relative energy change over 24 snapshots × 5 angles: **4.0·10⁻¹⁶**. Identical to the synthetic track: the shield is a pointwise isometry, state-independent.

**L2 — the helicity shield survives (exact at first order).** `H₁ = 0` identically (`(n × u) ⊥ ω`); measured `|H₁|/H_scale ≤ 9.4·10⁻¹⁷`. The odd part is cubic (exponent **3.00** on every snapshot), the leading change is `θ² H₂` (even, exponent 2.00), and the `H₂` law holds to **≤ 7.4·10⁻⁴** relative (at the angles where the quadratic is well-conditioned; see the honest-calibration note in §5).

**L3 — the enstrophy near-shield BREAKS.** This is the study's headline. On the synthetic Gaussian field of №28 the odd enstrophy coefficient was `Ω₁/Ω₀ = 2.3·10⁻⁶` — a near-shield. On the real cascade:

```text
Ω₁/Ω₀ = −0.289 ± 0.004,  consistently negative on 24/24 snapshots,
the odd part DOMINATES the even at θ_b (odd/even = 4.03 ± 0.04).
```

The orders stay clean — `Ω_odd ∝ θ¹` (exponent 0.999) and `Ω_even ∝ θ²` (exponent 2.000), and the `Ω₂` law holds to **≤ 3.9·10⁻⁴** — but the suppression is gone: the enstrophy **joins the cubic channel as an `O(θ)` responder** on real turbulence. The near-shield of №28 is a property of sign-symmetric synthetic fields, not of the real cascade. The sign is stable across the whole decay window (−0.284 → −0.296): the break is not a fluctuation of one snapshot.

**L4 — the cubic channel.** `F₁ = −5.84·10⁻³ ± 4.3·10⁻⁴` — the Germano-sector functional **decreases** under the forward rotation. The odd exponent is 1.00, the even part is suppressed (even/odd at `θ_b` `≤ 8.9·10⁻⁴`), and the direct `F₁` agrees with the odd-slope estimate to ≤ 0.6 %. The filtered Germano numerator at `Δ = 4dx` shifts **forward** (positive) on 4/4 swept snapshots, by a relative `+0.114 → +0.139` through the decay window — the module's coherence channel, now measured inside the same protocol, and numerically identical to №4's pinned range (0.114–0.138).

**L5 — the fixed-point decomposition.** The vorticity-parallel part `u∥ = (u·n̂)n̂` is a **pointwise fixed component** of the operator: `n̂ × u∥ = 0`, so `B_θ[u∥] = u∥` for every `θ`. On the real cascade `⟨|u∥|²⟩/⟨|u|²⟩ = 0.354`: **35.4 % of the energy sits in the fixed component, and the whole `O(θ)` response lives in the misaligned 64.6 %.** The misalignment `μ = 0.778` — the real cascade sits deep in the misaligned class, far from the Beltrami no-go of №28 (`μ = 0` there). This is the real-turbulence image of the №28 fixed-point no-go: not a binary "Beltrami / not Beltrami", but a measured decomposition of the field into a fixed part and the responding part.

**L6 — universality across snapshots.** The exact shields and the orders hold on every snapshot; the quantitative coefficients (`H₂`, `Ω₂`, `F₁`, `Ω₁/Ω₀`, `μ`, the parallel fraction) drift with the decaying state — `Ω₁/Ω₀` moves from −0.284 to −0.296 while `Ω₀` decays 0.316 → 0.240 — but keep their signs and orders. The `μ` and the parallel fraction are essentially constant (0.778 ± 0.0003; 0.354 ± 0.0006): the decomposition is a property of the cascade geometry, not of its energy level.

## 4 · The response spectrum on the real cascade

| functional | synthetic track (№28, Gaussian) | real cascade (№30, 24 snapshots) |
|---|---|---|
| energy `E` | exact, `9.0·10⁻¹⁶` | **exact, `4.0·10⁻¹⁶`** — the shield survives |
| helicity `H` | `H₁ = 0` (`1.3·10⁻¹⁸`); odd `θ³` | **`H₁ = 0` (`9.4·10⁻¹⁷`); odd `θ³` — the shield survives** |
| enstrophy `Ω` | near-shield, `Ω₁/Ω₀ = 2.3·10⁻⁶` | **the shield breaks: `Ω₁/Ω₀ = −0.289`, odd/even ≈ 4** |
| Germano `F` | `F₁ = −6.1·10⁻⁶`, odd `θ¹` | **`F₁ = −5.8·10⁻³`, odd `θ¹` — the channel survives, ×10³ stronger** |
| the fixed point | Beltrami no-go (`μ = 0`) | **`μ = 0.778`, parallel fraction 0.354 — the measured image** |

The table is the study's headline: **the two exact shields are state-independent; the near-shield is not.** On the real cascade the enstrophy is a first-order responder, and the "only strong `O(θ)` channel" statement of №28 must be read as: *on the real cascade there are two — the enstrophy and the cubic Germano sector — while the energy and the helicity stay exactly shielded.*

## 5 · Gates

| gate | band | verdict |
|---|---|---|
| RS1 determinism (200-step replay) | bitwise `≤ 1e-14` | ✅ (0.0, 0.0) |
| RS2 energy shield | `≤ 1e-13` relative | ✅ (4.0e-16) |
| RS3 helicity `H₁` | `≤ 1e-12` relative | ✅ (9.4e-17) |
| RS4 orders | H odd `3±0.35`, H even `2±0.35`, Ω odd `1±0.35`, Ω even `2±0.35`, F odd `1±0.25` | ✅ (2.999/2.000/0.999/2.000/0.996 worst) |
| RS5 second-order laws | `≤ 5e-3` relative (conditioned) | ✅ (H ≤ 7.4e-4, Ω ≤ 3.9e-4) |
| RS6 cubic channel | `F₁ ≠ 0`, even/odd `≤ 1e-2`, direct vs slope `≤ 2 %` | ✅ (8.9e-4, 0.5 %) |
| RS7 the near-shield break | `Ω₁/Ω₀ ≤ −0.01` on every snapshot | ✅ (−0.296 … −0.284, 24/24) |
| RS8 fixed-point decomposition | `μ ∈ [0.5, 1]`, parallel fraction `∈ [0.1, 0.6]` | ✅ (0.778, 0.354) |
| RS9 Germano b-shift | positive on 4/4, relative `≥ 0.02` | ✅ (+0.114 … +0.139) |
| RS10 universality | every applicable sub-verdict | ✅ |
| RS11 measurement determinism | bitwise rerun | ✅ |

`all_pass = true` — **11/11**.

**Honest calibration note (recorded in the protocol).** The `H₂` relative law is conditioned: `H₂` crosses zero inside the decay window (snapshots 12–14), where the `θ⁴` channel dominates the degenerate quadratic. The gate is taken relative when `|2θ²H₂| ≥ 1 %` of `|H₀|` and absolutely against the 1 % helicity floor otherwise. The scoping was calibrated on the pilot run before the executed run and is recorded in the protocol (the №26 convention). The `Ω₂` law needs no conditioning — `Ω₂` stays `0.27–0.36` across the window.

**What RS7 means.** The gate direction was fixed before the run: a value above −0.01 would mean the shield holds; a positive value would mean the break has the opposite sign. The measured −0.29 (24/24, spread ±0.004) is a **pre-registered falsifier of the near-shield's universality**, not a tuned band: the synthetic near-shield of №28 does not survive on the real cascade.

## 6 · What this means for the program

**The two routes are a response-spectrum statement with a state-dependent middle.** Route A lives on the quadratic invariants; of those, the energy and the helicity are exactly shielded on every field — synthetic and real. The enstrophy is the middle case: shielded on sign-symmetric synthetic fields (№28), a first-order responder on the real cascade (this study). Route B lives on the cubic sector, which responds at `O(θ)` on every field — and on the real cascade the measurable image of that response is the forward Germano b-shift, `+0.114 → +0.139`, reproduced inside this protocol.

**The fixed-point decomposition gives the channel a geometric address.** The operator acts only on the misaligned 64.6 % of the energy; the parallel 35.4 % is a pointwise fixed component. The `μ = 0.778` and the fraction 0.354 are constant across the decay window — the decomposition is a property of the cascade geometry, not of its energy. The registered continuation is a DNS-side Beltrami-controlled class: a run whose forcing injects a strongly parallel (Beltrami-like) component, to see the channel close as `μ → 0` — the turbulence-side image of the №28 no-go.

**The program-level correction.** The №28 statement "a near-shield (enstrophy)" is now scoped: it is a synthetic-track result. Every future statement of the shields must carry the field class — "exact on any field" (energy, first-order helicity), "class-dependent" (enstrophy). The claims ledger now registers both: `n28_o1` (synthetic, 2.3·10⁻⁶) and `n30_o1_over_o0` (real cascade, −0.289).

## 7 · Reproduction

```bash
python3 phase-gyre-atlas/engines/protocolith_plate03_cascade.py
    # → plates/plate-03-real-cascade/protocol/real-cascade.protocol.json   (~7 min: DNS + audit)
python3 phase-gyre-atlas/forges/gyreforge_plate03_cascade.py
    # → plates/plate-03-real-cascade/figures/fig-plate03-real-cascade.{png,svg}
python3 engine/bb_cli.py verify        # upstream registry + gates + manifest + claims
```

The DNS is deterministic: the 200-step replay is bitwise (gate RS1), the measurement row of snapshot 0 is bitwise reproducible (gate RS11). The protocol records the SHA-256 of the study, of `02_b_response_experiment.py` and of `p4_dns_les.py` in `integrity`. Those pinned sources are resolved from the parent module's `code/` directory (override: `BB_BRIDGE_CODE=<path to code>`).

## 8 · Scope: what this study does NOT measure (added 2026-12-18, post-№31)

The discipline the discussion above already carries, stated once more as a scope block. Three things this protocol must NOT be read as:

1. **`Ω₁/Ω₀` is a sensitivity coefficient, not a braking force.** It says the enstrophy responds linearly to the phase geometry; it does NOT say the enstrophy (or the correction) brakes the cascade. Enstrophy and braking are related only indirectly (more small-scale gradients means more viscous drainage), and №30 measures neither the enstrophy level nor any braking force.
2. **The Germano b-shift is forward (positive), not suppressive.** It is a coherence measurement of the module on the real cascade; it is not a demonstration that `b` slows anything down.
3. **`b` is not a friction term.** In the program `b` enters through the phase-coherence geometry and the transport statistics; №30 measured the response of functionals to the phase rotation, not a cascade deceleration.

The braking question is answered at probe level by **№31** ([Plate IV](../plate-04-transport-audit/README.md), `transport-audit.protocol.json`): the energy spectrum, the spectral flux and the dissipation under the b-rotation on this same ensemble — brake-signed for the forward branch at probe level (−1.52 % core flux at `θ_b`, 24/24), odd, and with the compressive channel isolated; the dynamical statement is executed in **№32** ([Plate V](../plate-05-dynamical-brake/README.md)).

---

<div align="center">

**Plate III of V** — [← Atlas](../../README.md) · [← Plate II](../plate-02-frenet-torsion/README.md) · [Plate IV — the transport audit →](../plate-04-transport-audit/README.md)

*Upstream provenance: B·BRIDGE study №30, protocol `p30z`, produced 2026-12-18. Nothing of the source was dropped in this edition — see the [atlas MANIFEST](../../MANIFEST.md).*

</div>
