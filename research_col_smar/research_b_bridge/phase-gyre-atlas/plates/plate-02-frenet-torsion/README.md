<div align="center">

# 🧵 Plate II — The 3-D Torsion Channel

### **Does the b-rotation track the Frenet frame exactly? The helix, the two 3-D lemniscates and the planar control**

**B·BRIDGE study №29 (upstream `P29`) · 7/7 gates pass · one deterministic run, bitwise reproducible**

[← Atlas README](../../README.md) · [← Plate I](../plate-01-response-spectrum/README.md) · [Next plate →](../plate-03-real-cascade/README.md) · [🇷🇺 upstream RU twin](../../../docs/P29/29_torsion_track_ru.md)

</div>

---

| | |
|---|---|
| **Pinned protocol** | [`protocol/frenet-torsion.protocol.json`](protocol/frenet-torsion.protocol.json) (upstream `p29y_torsion_track.json`) |
| **Producing engine** | [`engines/protocolith_plate02_torsion.py`](../../engines/protocolith_plate02_torsion.py) (upstream `code/29_torsion_track.py`) |
| **Figure forge** | [`forges/gyreforge_plate02_torsion.py`](../../forges/gyreforge_plate02_torsion.py) (upstream `code/make_fig29.py`) |
| **Date** | 2026-12-18 |
| **Companions** | the wave device of №26 (the pinned `code/26_lemniscate_track.py`, **reused verbatim**), ROADMAP R9a |
| **Scope** | No DNS, no pinned-protocol input: the **geometric audit of the operator itself** |

![Plate II — the 3-D torsion channel](figures/fig-plate02-frenet-torsion.png)

## 1 · The question

№26 established the wave device on eight lemniscates + a circle: the b-correction is an exact phase advance along the track, the carrier is untouched, the norm is preserved, and the only track-leaving channel is the axis tilt. Two of the №26 curves had a z-lift and therefore torsion, but the audit did not isolate the torsion channel. ROADMAP R9a asks the question directly:

> **On a 3-D curve whose osculating plane rotates — a curve with torsion — does the b-rotation track the Frenet frame exactly, or does the torsion create a new leak?**

This study answers it on a constant-torsion circular helix, the two 3-D lemniscates of №26, and a planar control.

## 2 · The device and the helix

The wave device of №26 lives on a tube of half-width `w` around a curve `γ` with Frenet frame `{T, N, B}`:

```text
u(x, τ) = g(d)·[ C cos φ·T + a(cos ψ·N + sin ψ·B) ],
φ = kℓ − ωτ,   ψ = φ + χ₀,   g(d) = exp(−d²/(2w²)).
```

The vortex axis is the track tangent `ω̂ = T`; the module's operator is the pointwise Rodrigues rotation about `T` by `θ`. The per-curve device is scaled by `s_c = L/L_ref` (a, w scale up, k scales down), so every curve carries the same dimensionless experiment.

The helix is `γ(t) = (R cos t, R sin t, h t)` with `R = 1`, `h = 0.5`, four turns, arc length `L = 28.0992`. Its curvature and torsion are constant:

```text
κ = R/(R² + h²) = 0.8,   τ = h/(R² + h²) = 0.4.
```

The helix is the cleanest 3-D test: the Frenet frame rotates about `T` at the constant torsion rate, while the wave phase advances along the track. The two 3-D lemniscates of №26 (`gerono_3d`, `bernoulli_3d`) have varying torsion; the planar Gerono lemniscate is the zero-torsion control. The reference device constants are those of №26: `C = 1`, `a = 0.3`, `k = 6`, `ω = 4`, `w = 0.12`, `χ₀ = 0.7`; `θ_b = arcsin b = 0.062422`.

## 3 · The laws (all verified)

**T1 — exact tracking (field level).** On every curve the carrier is untouched, the transverse norm is preserved, and the phase advance **relative to the Frenet frame** is exactly `θ`:

```text
B_θ[u] = C cos φ·T + a·p(φ + χ₀ + θ),   p = (cos, sin).
```

The torsion does not leak into the field-level phase: the rotation axis is the tangent, and the Frenet frame's torsion rotation is about the same axis, so the two rotations commute. Measured worst deviations over the four curves: carrier `4.4·10⁻¹⁶`, norm `6.7·10⁻¹⁶`, phase `8.9·10⁻¹⁶` (gate T1). **Answer: YES — the b-rotation tracks the Frenet frame exactly under torsion.**

**T2 — torsion is present.** The numerical torsion integral `∫ τ dℓ` is `+11.23` on the helix, `−3.30` on `gerono_3d`, `−3.82` on `bernoulli_3d`, and `0` on the planar control. The exact tracking is therefore a non-trivial statement, not a planar artefact. The sign of the torsion depends on the orientation; the gate uses the magnitude.

**T3 — packet holonomy is bounded.** The packet drift under a constant offset follows the small-angle law `dev = H·sin(Δθ)` (H fitted at 0.05, consistency at 0.2 within 30 %). At `θ_b` the drift is `≤ 1.0` quiver and `≤ 0.5` tube half-width; the stress point `Δθ = 0.5` stays `≤ 5` quiver. Under jitter (`σ ∈ {0.02, 0.05, 0.1, 0.2}`, 12 seeds) the drift is `≤ 1.0` quiver with no secular growth (full/half `≤ 1.8`). Measured: helix `0.182` quiver / `0.112` tube, H = `2.92`, stress `1.33`, jitter `0.55`, secular `1.63`; 3-D Gerono `0.132`/`0.114`, H = `2.10`, stress `1.25`, jitter `0.20`, secular `1.12`; 3-D Bernoulli `0.111`/`0.121`, H = `1.78`, stress `0.93`, jitter `0.18`, secular `1.21`; planar `0.138`/`0.117`, H = `2.20`, stress `1.36`, jitter `0.21`, secular `1.12`.

**T4 — the tilt channel is the only leak.** The field-level transversality leak under an axis tilt `ε` is `s·a·sin(ε)` within 8 %, with exact zeros at `s = 0` and `ε = 0`; the transverse quiver radius follows the bilinear law with log-log exponents in `[0.85, 1.15]²`. Measured leak shapes: helix `0.0083`, 3-D Gerono `0.028`, 3-D Bernoulli `0.032`, planar `0.029`; exponents `(1.06, 1.00)`, `(1.05, 0.99)`, `(1.05, 0.99)`, `(1.05, 0.99)`. The zeros are exact to `≤ 3.3·10⁻¹⁶`. **The torsion does not create a new leak; the axis tilt remains the only track-leaving channel.**

**T5 — degree-2 Fourier response.** The quadratic functional is an exact degree-2 trigonometric polynomial of `θ` on every curve: worst relative deviation `2.0·10⁻¹³` (gate T5).

**T6 — universality.** The exact tracking (T1) and the tilt law (T4) hold on every curve; the packet holonomy slope `H` varies with the curve (`1.78–2.92`) while the exact tracking does not. The result is a property of the operator, not of the curve.

**T7 — determinism.** A bitwise rerun of the helix field gates, the functional gate and a one-period packet: `field` and `functional` are bitwise identical; the packet trajectory is bitwise identical.

## 4 · The response at a glance

| curve | torsion `∫τ dℓ` | field phase dev | `θ_b` drift (quiver / tube) | H | stress | jitter | secular | leak shape |
|---|---|---|---|---|---|---|---|---|
| helix R1 h0.5 | +11.23 | 8.9·10⁻¹⁶ | 0.182 / 0.112 | 2.92 | 1.33 | 0.55 | 1.63 | 0.008 |
| gerono_3d | −3.30 | 8.9·10⁻¹⁶ | 0.132 / 0.114 | 2.10 | 1.25 | 0.20 | 1.12 | 0.028 |
| bernoulli_3d | −3.82 | 8.9·10⁻¹⁶ | 0.111 / 0.121 | 1.78 | 0.93 | 0.18 | 1.21 | 0.032 |
| gerono planar | 0 | 8.9·10⁻¹⁶ | 0.138 / 0.117 | 2.20 | 1.36 | 0.21 | 1.12 | 0.029 |

The table is the study's headline: **the field-level tracking is exact and independent of torsion; the packet holonomy is an O(1) geometric effect that varies with the curve; the only leak is the axis tilt.**

## 5 · Gates

| gate | band | verdict |
|---|---|---|
| T1 exact tracking | carrier `≤1e-12`, norm `≤1e-12`, phase `≤1e-10` | ✅ (4.4e-16, 6.7e-16, 8.9e-16) |
| T2 torsion present | `\|∫τ\| > 1e-3` helix/3-D, `<1e-6` planar | ✅ (11.23, 3.30, 3.82, 0) |
| T3 packet bounded | `θ_b` `≤1.0` quiver / `≤0.5` tube; stress `≤5`; jitter `≤1.0`; secular `≤1.8` | ✅ (0.55 max jitter, 1.63 max secular) |
| T4 tilt only leak | shape `≤0.08`; zeros `≤1e-10`; α,β ∈ [0.85,1.15] | ✅ (0.032 max shape, exponents 1.05/0.99) |
| T5 Fourier degree 2 | `≤1e-10` | ✅ (2.0e-13) |
| T6 universality | every applicable sub-verdict | ✅ |
| T7 determinism | bitwise rerun | ✅ |

`all_pass = true` — **7/7**.

**Honest calibration note.** The packet bounds are loose by design: the packet holonomy is a diagnostic, not the headline. The strict gates are the field-level tracking (T1), the torsion presence (T2) and the tilt law (T4). The loose packet band is `≤1.0` quiver at `θ_b`, `≤5` at the stress point, `≤1.0` jitter and `≤1.8` secular; the measured worst values are recorded in the protocol and stay inside those bands on all four curves. No threshold was moved after seeing the result.

## 6 · What this means for the program

**The 3-D torsion channel is not a new leak.** The b-rotation tracks the Frenet frame exactly because the rotation axis is the tangent and the Frenet frame's torsion rotation is about the same axis: the two rotations commute. The field-level phase advance relative to the Frenet frame is exactly `θ` on the helix (constant torsion), on the 3-D lemniscates (varying torsion) and on the planar control. The only track-leaving channel remains the axis tilt, with the same bilinear law and the same exact zeros.

**The packet holonomy is a separate O(1) effect.** The drift under a constant offset follows `H·sin(Δθ)`, with `H = 1.78–2.92` across the four curves; it is bounded at `θ_b` and under jitter, with no secular walk-off. The holonomy slope varies with the curve (torsion-sensitive), while the field-level tracking does not. This is the correct separation: the **coherence channel is exact; the packet holonomy is geometry.**

**The registered continuations.** R9a(b) — the even-channel functional sweep at 2b/3b on the wave field — and R9a(c) — the wave-device image in the module's own functionals — remain open. The 3-D torsion channel (a) is now executed; the exact tracking result gives the right invariant language for the continuations: measure the phase relative to the Frenet frame and the packet holonomy separately.

## 7 · Reproduction

```bash
python3 phase-gyre-atlas/engines/protocolith_plate02_torsion.py
    # → plates/plate-02-frenet-torsion/protocol/frenet-torsion.protocol.json   (~77 s)
python3 phase-gyre-atlas/forges/gyreforge_plate02_torsion.py
    # → plates/plate-02-frenet-torsion/figures/fig-plate02-frenet-torsion.{png,svg}
python3 engine/bb_cli.py verify        # upstream registry + gates + manifest + claims
```

The run is deterministic: a second invocation reproduces the helix field gates, the functional gate and a one-period packet bitwise (gate T7). The protocol records the SHA-256 of the producing script and of the reused №26 device in `integrity`. The №26 device (`26_lemniscate_track.py`) is resolved from the parent module's `code/` directory (override: `BB_BRIDGE_CODE=<path to code>`).

---

<div align="center">

**Plate II of V** — [← Atlas](../../README.md) · [← Plate I](../plate-01-response-spectrum/README.md) · [Plate III — the real cascade →](../plate-03-real-cascade/README.md)

*Upstream provenance: B·BRIDGE study №29, protocol `p29y`, produced 2026-12-18. Nothing of the source was dropped in this edition — see the [atlas MANIFEST](../../MANIFEST.md).*

</div>
