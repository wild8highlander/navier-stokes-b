# 26 — the lemniscate track audit: does the b-correction walk the lemniscates exactly?

> Protocol: `data/p26x_lemniscate_track.json`; script:
> `code/26_lemniscate_track.py`. Companion: the wave device (atlas v2,
> chains W1–W4 = derivation D12), ROADMAP R9a, monograph part VII
> (chapter 25). No DNS, no pinned-protocol input: the geometric audit of
> the operator itself. **All 14 gates pass; the protocol was produced in
> one deterministic run (bitwise reproducible).**

## 1. The question

The atlas asks the sharpest geometric question about the b-correction:
**does the rotation B_θ at the physical angle θ_b = arcsin b keep a wave
strictly on its track — on a lemniscate — under angle jitter (a fresh
noise draw at every step) and angle offset (a systematic shift)?** The
module's operator was built on turbulence statistics; this study tests it
on pure geometry: a family of eight lemniscates (Bernoulli ×3 scales, the
Gerono lemniscate, a wide Gerono, two space lemniscates with torsion, a
rotated Bernoulli) plus a circle control — nine closed tracks, the same
dimensionless wave device on each.

## 2. The wave device (the full analytical structure)

A guided wave lives on a tube of half-width w around the curve γ (arc
length ℓ, Frenet frame {T, N, B}):

    u(x, τ) = g(d)·[ C·cos φ·T + a·(cos ψ·N + sin ψ·B) ],
    φ = kℓ − ωτ (carrier phase),  ψ = φ + χ₀ (helix phase),
    g(d) = exp(−d²/2w²) (tube profile),

with the vortex axis ω̂ = T — the polarization axis IS the track. The
module's operator is applied verbatim. The device is scaled per curve by
s_c = L/L_ref (a, w scale up, k scales down), so every curve carries the
same dimensionless experiment. Reference values: C = 1, a = 0.3
(quiver radius a/ω = 0.075), k = 6, ω = 4, w = 0.12, χ₀ = 0.7; the run
covers 7 wave periods × 64 steps × 12 seeds (seed0 = 20261226), with
b = 0.062381 → θ_b = 0.062422 rad.

## 3. The four laws (all verified)

**W1 — track invariance (exact).** u_⊥ ⊥ T and w = T × u_⊥ ⊥ T, so
(B_θ[u]·T) = (u·T) **identically in θ**: the carrier — the part that
rides the track — is untouched by the correction for every angle.
Measured worst deviation over 9 curves × 4 angles × 3 times:
**3.3·10⁻¹⁶** (gates L1, L2: carrier 3.3·10⁻¹⁶, transverse norm
2.2·10⁻¹⁶). The helix phase advance is exactly θ (gate L3: 1.3·10⁻¹⁵
rad). **Answer, field level: YES — the corrected wave walks the
lemniscates exactly, under any jitter and any offset.**

**W2 — pure-phase action (exact).** For the locked helix the operator is
an exact phase advance: B_θ[u] = C cos φ·T + a·p(φ + θ). A second-order
functional responds as an exact trigonometric polynomial of degree 2 —
even part cos 2θ (the compression channel), odd part sin 2θ — validated
at **2.0·10⁻¹³** relative (gate L8). On the canonical curve: even/odd at
θ_b = −23.1 (the device's own mirror of the atlas chain A1).

**W4 — curvature holonomy of the packet (measured).** A tracer advected
by the wave (7 wave periods × 64 steps, integer-period envelope window)
picks up a guiding-center drift under a constant offset that follows the
small-angle law dev = H·sin(Δθ), H = 1.0–2.6 quiver radii
(shape-dependent), holding to 0.2 rad within 16 % on the worst curve
(gate L4). At the **physical angle θ_b the drift is ≤ 0.16 quiver ≤
0.13 tube half-widths** — the center stays glued to the track axis. The
stress point Δθ = 0.5 rad (8×θ_b) stays at ≤ 2.35 quiver (recorded; the
trig law does not blow up). Under **jitter** (σ ∈ {0.02…0.2} rad × 12
seeds) the drift is bounded by **0.24 quiver** with no secular growth
(the full-run envelope stays ≤ 1.44× the first-half envelope, gate L5) —
the helix phase random-walks (⟨Δχ²⟩ ∝ σ² by construction) while the
track does not move. **Answer, packet level: YES at the physical angle —
the drift is a small-angle holonomy effect, bounded, never a walk-off.**

**W3 — the tilt channel (the only way off the track).** Tilting the axis
by ε off the tangent leaks the correction INTO the carrier: the
T-component picks up exactly s·a·sin(ψ)·sin(ε) (max over the track =
s·a·sin ε; measured shape within 2.3–5.2 % across the nine curves, gate
L6a; exact zeros at s = 0 and ε = 0, worst 3.3·10⁻¹⁶). Because the
operator preserves the norm, the transverse quiver radius SHRINKS
bilinearly: dev = −(C/2a)·sin(χ₀+θ)·sin(θ)·sin(ε) — measured log-log
exponents α = 1.04–1.05 and β = 0.98–0.99 on every curve (gate L6b).
The tilt channel is bilinear: **it vanishes at s = 0 AND at ε = 0** —
angle noise alone can never move the wave off its lemniscate; only
displacing the axis can.

## 4. Universality

Every law above holds on all nine tracks — the verdicts are
curve-independent within the registered bands (gate L7); the holonomy
slope H varies with the curve's shape (1.0–2.6 quiver radii) while every
measured bound stays inside its band. The circle control behaves exactly
like the lemniscates: **the result is a property of the operator, not of
the curve.**

## 5. Gates

| gate | band | verdict |
|---|---|---|
| L1 carrier invariance (field) | ≤ 1e-12 abs | ✅ (3.3e-16) |
| L2 transverse norm invariance | ≤ 1e-12 abs | ✅ (2.2e-16) |
| L3 phase advance = θ | ≤ 1e-10 rad | ✅ (1.3e-15) |
| L4 small-angle holonomy law | ≤ 30 % at 0.2 | ✅ (≤ 16 %) |
| L4 θ_b drift bounded | ≤ 0.20 tube half-widths | ✅ (0.16 quiver / 0.13 tube) |
| L4 stress point bounded | ≤ 3 quiver | ✅ (≤ 2.35) |
| L5 jitter bounded | ≤ 0.30 quiver | ✅ (≤ 0.24) |
| L5 no secular growth | ≤ 1.5× | ✅ (≤ 1.44) |
| L6a tilt leak = s·a·sin ε | ≤ 8 % shape | ✅ (≤ 5.2 %) |
| L6a zeros (s = 0, ε = 0) | ≤ 1e-10 | ✅ |
| L6b bilinear radius law | α, β ∈ [0.85, 1.15] | ✅ (1.05, 0.99) |
| L7 universality | registered bands on every curve | ✅ |
| L8 degree-2 Fourier response | ≤ 1e-10 | ✅ (2.0e-13) |
| L9 determinism | rerun bitwise | ✅ |

`all_pass = true` — 14/14.

**Honest calibration note.** The displacement metric and the trig form of
the holonomy law were calibrated on pilot runs BEFORE the executed run
(non-integer envelope window artifact removed, the law re-registered from
H·sin(Δθ) small-angle form); the executed protocol records this
calibration. Nothing was tuned to pass: the device parameters, seeds and
bands were fixed before the final run and reproduce bitwise.

## 6. What this means for the program

The wave device realizes the atlas structure in pure geometry: the odd
channel is the helix phase (Route B), the even channel is the compression
(Route A, the shield), and the b-correction is exactly a phase advance
along the track — invisible to transport statistics, measurable by any
sign-sensitive third-order functional, and immune to angle jitter and
offset in the only sense that matters: **the wave stays on its
lemniscate.** The registered continuations are ROADMAP R9a: the 3-D
torsion audit of the tilt channel, the 2b/3b linearity falsifier on the
wave field, and the wave-device image in the module's own functionals.
