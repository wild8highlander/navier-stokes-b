<div align="center">

# 🗺️ Plate I — The Response Spectrum of the Phase Rotation

### **Exact shields, a near-shield, and the cubic channel — the geometric audit of the operator `B_θ` itself**

**B·BRIDGE study №28 (upstream `P28`) · 14/14 gates pass · one deterministic run, bitwise reproducible**

[← Atlas README](../../README.md) · [Next plate →](../plate-02-frenet-torsion/README.md) · [🇷🇺 upstream RU twin](../../../docs/P28/28_response_spectrum_ru.md)

</div>

---

| | |
|---|---|
| **Pinned protocol** | [`protocol/response-spectrum.protocol.json`](protocol/response-spectrum.protocol.json) (upstream `p28x_response_spectrum.json`) |
| **Producing engine** | [`engines/protocolith_plate01_spectrum.py`](../../engines/protocolith_plate01_spectrum.py) (upstream `code/28_response_spectrum.py`) |
| **Figure forge** | [`forges/gyreforge_plate01_spectrum.py`](../../forges/gyreforge_plate01_spectrum.py) (upstream `code/make_fig28.py`) |
| **Date** | 2026-12-18 |
| **Companions** | the operator audit of №2 (the odd–even selection rules), the wave device of №26 (the lemniscates), ROADMAP R9a |
| **Scope** | No DNS, no pinned-protocol input: the **geometric audit of the operator itself** |

![Plate I — the response spectrum](figures/fig-plate01-response-spectrum.png)

## 1 · The question

№2 established the two-route split: Route A (the Lilly flux, the amplitude statistics of the strain) is shielded from `B_θ` at `O(b²)`, while Route B (the Germano numerator, the signed third-order correlation) responds at `O(b)` on any field. №26 showed that the same operator is an exact phase advance on a guided wave. This study asks the question that neither answered:

> **Which invariants does `B_θ` preserve exactly, which does it merely suppress, and where does the linear response actually live?**

The answer is a response spectrum with four rows — **two exact shields, one near-shield, and one cubic channel** — plus a fixed-point no-go that qualifies the "any field" statement.

## 2 · The operator

With the local vorticity unit vector `n = ω/|ω|`, the b-correction is the pointwise Rodrigues rotation

```text
B_θ[u](x) = u_⊥ cos θ + (n × u_⊥) sin θ + u_∥
          = u + sin θ · (n × u_⊥) − (1 − cos θ) · u_⊥,
```

where `u_∥ = (u·n)n`, `u_⊥ = u − u_∥`. The rotation axis is the **local vorticity**, so the map is non-linear in `u` (the axis depends on `u`). The study applies the operator verbatim, without the Leray projection: the raw rotation is the geometric object; the projection is a separate protocol step (№2 §1.3).

The four fields are a Gaussian random-phase field, the ABC Beltrami flow, the Taylor–Green flow and a helical flow; the grid is **96³**, the angles are `{0.01, 0.02, 0.04, θ_b, 0.08}`, and `θ_b = arcsin b = 0.062422`.

## 3 · The laws (all verified)

**L0 — fixed-point no-go (exact).** If `u` is Beltrami, `u ∥ ω`, then `n × u = 0` and therefore `B_θ[u] = u` **identically for every θ**. Every statistic of a Beltrami field — energy, helicity, enstrophy, the Germano numerator — is unchanged by the correction. The coherence channel vanishes on the whole Beltrami family. Measured on the ABC flow: `max |B_θ u − u| = 2.8·10⁻¹⁵`, `max |n × u| = 4.5·10⁻¹⁴` (gate R1). This is a measure-zero but structurally clean exception to the "any field" statement: the correction needs the velocity and the vorticity to be misaligned.

**L1 — axis law (exact).** `B_θ` depends only on `n = ω/|ω|`, never on `|ω|`: under `ω → αω` (`α > 0`) at fixed `n`, the map is unchanged. Measured worst deviation over the four fields and `α ∈ {0.5, 2.0}`: **0.0** (gate R2, bitwise).

**L2 — energy shield (exact).** `|B_θ u|² = |u|²` pointwise: the rotation is an isometry of the vector at every point. Measured worst relative energy change over all fields and angles: **9.0·10⁻¹⁶** (gate R3).

**L3 — helicity shield (exact at first order).** With `H = ½∫u·ω`, the first-order coefficient is

```text
H₁ = 2 ∫ (n × u)·ω = 0
```

identically, because `(n × u)` is perpendicular to `ω`. The leading change is therefore `O(θ²)`, **even** in `θ`:

```text
H(θ) = H(0) + θ² H₂ + O(θ³),
H₂ = ½ ∫ (n × u)·curl(n × u).
```

The odd part of the helicity response starts at `O(θ³)`. Measured: `max |H₁|/H_scale = 1.28·10⁻¹⁸` (gate R4); the odd exponent is **3.00** on the Gaussian and helical fields (gate R4); the second-order law holds to **2.1·10⁻³** relative at `θ = 0.08` (gate R6). The coefficient `H₂` is field-dependent: `4.39·10⁻⁷` (Gaussian), `−56.49` (helical), `0` (Taylor–Green), `3.1·10⁻²³` (ABC).

**L4 — enstrophy near-shield.** The first-order coefficient

```text
Ω₁ = ∫ ω·curl(n × u)
```

is **not** identically zero: it is a small field-dependent pseudoscalar. Measured `|Ω₁|/Ω₀`: `2.27·10⁻⁶` (Gaussian), `7.9·10⁻¹⁷` (Taylor–Green), `3.9·10⁻²⁰` (ABC), **exactly 0** (helical). The even part dominates:

```text
Ω(θ) = Ω(0) + θ² Ω₂ + O(θ³),
Ω₂ = ½ ∫ |curl(n × u)|² + ∫ ω·curl(u₂),   u₂ = −½u_⊥.
```

The odd part has two regimes: **linear** when `Ω₁ ≠ 0` (Gaussian: exponent 1.02, odd/even at `θ_b` = **1.80·10⁻⁴**) and **cubic** when `Ω₁ = 0` (helical: exponent 3.00, odd/even at `θ_b` = **4.33·10⁻⁵**). The near-shield is a suppression by at least `10³`–`10⁴`, not an exact symmetry. Measured `max |Ω₁|/Ω₀ = 2.27·10⁻⁶` (gate R5), odd/even `≤ 1.80·10⁻⁴` (gate R5), second-order law to **3.5·10⁻³** at `θ = 0.08` (gate R7). The coefficient `Ω₂` is large and field-dependent: `0.268` (Gaussian), `5.85·10⁶` (Taylor–Green), `2.05·10⁵` (helical).

**L5 — the cubic channel.** The Germano-sector functional

```text
F[u] = ∫ u_i u_j S_ij,   S_ij = ½(∂_i u_j + ∂_j u_i),
```

is the one measured invariant with a **strong `O(θ)` response**. Its first-order coefficient is

```text
F₁ = ∫ (u1_i u_j + u_i u1_j) S_ij + ∫ u_i u_j S¹_ij,
u1 = n × u,   S¹ = sym(∇u1),
```

and `F(θ) = F(0) + θ F₁ + O(θ²)`: the response is **odd** at leading order, with a negligible even part. Measured `F₁`: `−6.10·10⁻⁶` (Gaussian), `−7.97·10⁴` (Taylor–Green), `−4.09·10⁵` (helical); the odd exponent is **1.00** (Gaussian), **0.98** (Taylor–Green), **1.00** (helical); the even/odd ratio at `θ_b` is **8.35·10⁻⁷**, **7.49·10⁻⁴** and **8.47·10⁻¹⁰** respectively (gate R8). The direct `F₁` and the odd-slope estimate agree to `4.3·10⁻³`, `2.4·10⁻²` and `6.6·10⁻⁴` relative. This is the structural reason the coherence channel is `O(b)` while the quadratic invariants are shielded: **the linear response lives in the cubic sector, not in the quadratic one.**

**L6 — universality.** L0–L3 are exact and field-independent; L4–L5 are quantitative and field-dependent. The classification — exact energy, exact first-order helicity, near-shield for enstrophy, strong cubic channel — holds on all four fields (gate R9).

## 4 · The response spectrum

| functional | leading order | parity | coefficient | measured verdict |
|---|---|---|---|---|
| energy `E` | 0 | even | exact isometry | `ΔE/E ≤ 9.0·10⁻¹⁶` |
| helicity `H` | `θ²` | even | `H₂ = ½∫(n×u)·curl(n×u)` | `H₁ = 0` (≤1.3·10⁻¹⁸); law `≤2.1·10⁻³` |
| enstrophy `Ω` | `θ²` + small odd | even + odd | `Ω₂ = ½∫|curl(n×u)|² + ∫ω·curl(u₂)` | `Ω₁/Ω₀ ≤ 2.3·10⁻⁶`; odd/even `≤1.8·10⁻⁴` |
| Germano `F` | `θ` | odd | `F₁ = ∫(u1_i u_j + u_i u1_j)S_ij + ∫u_i u_j S¹_ij` | `F₁ ≠ 0`; even/odd `≤7.5·10⁻⁴` |

The table is the study's headline: **the phase rotation is an exact energy symmetry, an exact first-order helicity symmetry, a near-shield for enstrophy, and a strong `O(θ)` injector of the cubic Germano channel.** The "only `O(θ)` channel" statement must be read with the enstrophy near-shield in mind: the enstrophy has a small odd `O(θ)` term when `Ω₁ ≠ 0`, suppressed by `10³`–`10⁴` relative to its even part; the cubic channel is the only **strong** linear response.

> 🔎 **Plate III revises the third row on real turbulence**: the near-shield turns out to be a property of sign-symmetric synthetic fields — on the real cascade the enstrophy joins the cubic channel as an `O(θ)` responder. See [Plate III](../plate-03-real-cascade/README.md).

## 5 · Gates

| gate | band | verdict |
|---|---|---|
| R1 Beltrami fixed point | `max\|B_θu−u\| ≤ 1e-12`, `max\|n×u\| ≤ 1e-12` | ✅ (2.8e-15, 4.5e-14) |
| R2 axis law | `≤ 1e-12` for `α ∈ {0.5, 2}` | ✅ (0.0) |
| R3 energy shield | `≤ 1e-13` relative | ✅ (9.0e-16) |
| R4 helicity `H₁` | `≤ 1e-12` relative | ✅ (1.3e-18) |
| R4 helicity odd order | `3 ± 0.35` | ✅ (3.00) |
| R5 enstrophy `Ω₁` | `≤ 1e-5` relative | ✅ (2.3e-6) |
| R5 enstrophy odd/even | `≤ 1e-3` at `θ_b` | ✅ (1.8e-4) |
| R5 enstrophy odd order | `1 ± 0.35` if `Ω₁ ≠ 0`, `3 ± 0.35` if `Ω₁ = 0` | ✅ (1.02, 3.00) |
| R5 enstrophy even order | `2 ± 0.35` | ✅ (2.00) |
| R6 helicity second-order law | `≤ 5e-3` relative | ✅ (≤2.1e-3) |
| R7 enstrophy second-order law | `≤ 5e-3` relative | ✅ (≤3.5e-3) |
| R8 cubic channel | `F₁ ≠ 0`, odd `1 ± 0.25`, even suppressed | ✅ (1.00, ≤7.5e-4) |
| R9 universality | every applicable sub-verdict | ✅ |
| R10 determinism | rerun bitwise | ✅ |

`all_pass = true` — **14/14**.

## 6 · What this means for the program

**The two routes are a response-spectrum statement, not just a parity statement.** Route A lives on quadratic invariants (energy, strain moments, enstrophy) and is therefore shielded at first order — exactly for energy, to `O(θ²)` for helicity and (to `10⁻⁶`) for enstrophy. Route B lives on the cubic Germano functional, which is the only measured invariant with a strong `O(θ)` response. The `O(b)` versus `O(b²)` split of №2 is the shadow of a sharper structural fact: **the linear response of `B_θ` is invisible to every quadratic invariant and lives entirely in the cubic sector.**

**The Beltrami no-go is a new selection rule.** The correction is the identity on any Beltrami field, so the coherence channel requires a misalignment between `u` and `ω`. The "any field" statement of №2 must be qualified: it holds on generic fields, not on the Beltrami family. This is a clean falsifier of naive universality and a useful control for any future DNS study: a Beltrami-like flow should show no b-shift, by construction.

**The second-order coefficients are new exact benchmarks.** `H₂` and `Ω₂` are closed-form functionals of the unrotated field; they can be used to test any future implementation of the rotation, and they give the honest size of the `O(θ²)` correction that the first-order shields hide.

**The misalignment diagnostic.** The mean misalignment `μ = mean |n × u|/|u|` is 0.00 on the ABC flow (up to the small-`|u|` noise; the direct test is `max |n × u| = 4.5·10⁻¹⁴`), 0.78 on the Gaussian field, 1.00 on Taylor–Green and 0.75 on the helical field. The cubic channel is strong on all three non-Beltrami fields; the exact coefficient `F₁` is field-dependent, as expected.

## 7 · Reproduction

```bash
# from the module that hosts this atlas (research_b_bridge/), with the
# atlas folder placed anywhere under it:
python3 phase-gyre-atlas/engines/protocolith_plate01_spectrum.py
    # → plates/plate-01-response-spectrum/protocol/response-spectrum.protocol.json
python3 phase-gyre-atlas/forges/gyreforge_plate01_spectrum.py
    # → plates/plate-01-response-spectrum/figures/fig-plate01-response-spectrum.{png,svg}
python3 engine/bb_cli.py verify        # upstream registry + gates + manifest + claims
```

The run is deterministic: a second invocation reproduces the rotated field bitwise (gate R10). The protocol records the SHA-256 of the producing script in `integrity.sha256_of_code`. The engines resolve the module's pinned sources (the №2 operator, the №4 DNS engine, the №26 device) automatically from the parent module's `code/` directory; an explicit override is `BB_BRIDGE_CODE=<path to code>`.

---

<div align="center">

**Plate I of V** — [← Atlas](../../README.md) · [Plate II — the Frenet torsion track →](../plate-02-frenet-torsion/README.md)

*Upstream provenance: B·BRIDGE study №28, protocol `p28x`, produced 2026-12-18. Nothing of the source was dropped in this edition — see the [atlas MANIFEST](../../MANIFEST.md).*

</div>
