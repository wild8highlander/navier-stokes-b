# 33 — projection tomography, regularized null-scan & continuous gyre flow (Plate Ⅵ)

**Protocol:** `p33c_proj_lamb_delta.json` (10/10 gates evaluated: 8 PASS · 2 FILED · 0 FAIL;
self-contained forced isotropic DNS 32³, seed 424242, ν = 0.0035, dt = 0.015, 24 snapshots, Reλ ≈ 77.7).
**Date:** 2026-12-18. **Runtime:** 33.22 s.

This is the English mirror of the RU twin's study text; the pinned protocol
(`results/p33c_proj_lamb_delta.json`) is a byte-identical copy of the atlas
edition `Phases/EN/P33EN/results/proj-lamb-delta.protocol.json`.

## 1. The question

No.32 closed the probe → dynamics arc: the brake is real, odd, mirror-symmetric
and 40× above the decoherent floor. Two things stayed open. First, gate DB10
was honestly filed: the clean solenoidal twin does not reproduce No.30's
forward Germano b-shift (ratio 0.993), and the registered continuation R14d
asks: *is that shift carried by the potential (compressive) component the
Leray projection removes?* Second, the enstrophy near-shield collapse on the
real cascade (No.30, Ω₁/Ω₀ = −0.289) and the dynamical brake (No.32) leave a
geometric question: **what exactly about the ω̂ axis makes the rotation work —
and what happens at the ω = 0 nulls, where the axis is undefined?**

No.33 answers with three instruments and one long run:

1. **Projection tomography (α-interpolation):** `u_α = P B_θ[u] + α·Q B_θ[u]`,
   α ∈ {0, 0.25, 0.5, 0.75, 1.0} — monotonicity, the R14d carrier question,
   and the α = 0 anchor (DB10).
2. **Smooth norm-preserving δ-regularization of the nulls:**
   `θ_eff(x) = θ·|ω| / sqrt(|ω|² + δ²)`, δ/ω_rms ∈ {0, 10⁻⁴…1.0} — the axis is
   undefined at ω = 0; the regularization makes the operator everywhere
   defined while preserving |u(x)|² to machine precision.
3. **Control twins:** B_θ (ω̂ axis) vs `strain±` (the intermediate S_ij
   eigenvector), `rand±` (a smooth divergence-free random axis with a matched
   spectrum) and `tube±` (|ω| > 2ω_rms mask), all at the same δ = 10⁻²ω_rms —
   the b-specificity falsifier.
4. **The full θ-loop and the continuous gyre flow:** ⟨Ω⟩(θ) on the whole
   [−π, π], plus the convergence of (B_{θ_b/N})^N (N = 1, 2, 4, 8) toward
   ∂_θ u = (ω × u)/|ω|.
5. **120-step twin evolution:** `sol±` (α = 0), `mid±` (α = 0.5), `raw±`
   (α = 1.0) under a shared forcing realization.

Constants as everywhere in the atlas: `b = 1/(4π + 2√3) = 0.06238119412102824`,
`θ_b = arcsin b ≈ 3.5765°`. The first-order helicity stencil now probes at
`θ_probe = 10⁻⁵ rad` (the finite θ_b contaminated the central difference with
O(θ_b²)·H₃ ≈ 1.41·10⁻⁴; at θ_probe the residual drops to 7.722·10⁻¹²).

## 2. What is measured

**Tomography (R14d/DB10 closed).** The odd Germano shift grows strictly
linearly in α: |ΔF_odd| = α · 2.080·10⁻² (fit R² = 1.0000, PL2); the α = 0
anchor gives 3.054·10⁻⁵ ≈ 0 (PL1). The Q-share of the Germano shift is
**99.87%** on all 24 snapshots (PL3): **R14d is closed** — the shift the clean
solenoidal twin failed to reproduce in No.32 is indeed carried by the
compressive component the projection removes.

**δ-scan.** Energy is conserved pointwise at every δ (max |ΔE/E| = 2.7·10⁻¹⁶,
PL4). The enstrophy shift survives the null regularization up to
δ = 10⁻²ω_rms at **99.99%** (PL6 — the odd signature is not an artifact of the
ω = 0 nulls) and keeps 63.66% even at δ = ω_rms (PL7 filed). The H₁ shield at
the probe angle holds ≤ 7.722·10⁻¹² across the whole scan (PL5).

**Control twins.** The coherent axis beats the matched smooth random axis by
**19.456×** (PL9: |Δε_odd/ε| = 1.587·10⁻² vs 8.16·10⁻⁴ for rand± and
8.04·10⁻⁴ for strain±). Vortex-tube selectivity: inside the |ω| > 2ω_rms
volume (2.86% of the box) the response per unit volume is **1.478×** the
average (PL8 filed — real but moderate; the cascade answers outside the tubes
too).

**The full loop.** ⟨Ω⟩(θ)/⟨Ω⟩₀ is a smooth even function, ×8.45 at ±π, with a
minimum near θ ≈ 0.6 rad and a loop star at θ* = −78.75°. The gyre-flow
compositions converge: 5.51·10⁻³ → 2.46·10⁻³ → 8.30·10⁻⁴ (N = 1 → 2 → 4,
relative to N = 8) with an energy drift ≤ 2.3·10⁻¹⁶.

**Evolution (120 steps).** Under the shared forcing `sol±` keeps the
dissipation deficit (−1.30% → −0.52% at t = 120), while `mid±` crosses into
plenty (+3.83%) and `raw±` runs to +8.23% (PL10): the clean solenoidal
projection preserves the brake signature; any admixture of the potential
channel flips it.

## 3. Gates (10/10 evaluated: 8 PASS · 2 FILED · 0 FAIL)

| Gate | What it checks | Measured | Status |
| :--- | :--- | :--- | :--- |
| `PL1` | Anchor sol±: \|F₀\| ~ 0 (parity-symmetric forcing bound) | `3.054e-05` | PASS |
| `PL2` | Monotonicity of \|ΔF_odd\| vs α (R²) | `1.0` | PASS |
| `PL3` | **R14d closure:** Q-share of the Germano shift | `0.9987` (24/24) | PASS |
| `PL4` | Exact pointwise energy conservation across all δ | `2.7e-16` | PASS |
| `PL5` | First-order helicity shield H₁ (θ_probe = 10⁻⁵) | `7.722e-12` | PASS |
| `PL6` | Vortex-null robustness at δ = 10⁻²ω_rms | `0.9999` | PASS |
| `PL7` | Retention at strong smoothing δ = 1.0·ω_rms | `0.6366` | 🗂 FILED |
| `PL8` | Vortex-tube selectivity (\|ω\| > 2ω_rms, per unit volume) | `1.478×` (2.86% vol.) | 🗂 FILED |
| `PL9` | Coherence advantage B_θ vs smooth random axis | `19.456×` | PASS |
| `PL10` | 120-step twin drift (sol± / mid± / raw±) | `sol −1.30% → −0.52% · mid +3.83% · raw +8.23%` | PASS |

## 4. What it means for the program

1. **R14d is closed — the DB10 → R14d chain is complete.** The Germano shift
   lost by the Leray projection in No.32 is found: 99.87% of it rides the
   potential component. No.31's compressive channel is not a side product —
   it is the carrier of the cubic sector's linear response.
2. **The brake gets an exact address.** Linearity in α, survival at
   δ = 10⁻²ω_rms and the 19.456× decoherent ratio together say: the brake
   signature is a property of the coherence between the rotation axis and ω̂
   in the solenoidal field — not of the perturbation size, not of an axis
   singularity.
3. **The operator is now everywhere defined.** The δ-regularization preserves
   the norm to 2.7·10⁻¹⁶ and keeps 99.99% of the signature in the working
   range — the rotation can be switched on in flows with vorticity nulls
   (Taylor–Green included) without touching the operator.
4. **The continuous gyre flow is a correct limit.** Small-rotation
   compositions converge to ∂_θ with machine-zero energy drift: the "phase
   gyre" is a genuine continuous flow, not a discretization artifact.

## 5. Honest caveats

* PL7 is filed: at δ = ω_rms only 63.66% of the shift survives — aggressive
  smoothing degrades the operator predictably, and the "working δ" threshold
  stays with the user.
* PL8 is filed: tube selectivity of 1.478× per unit volume is moderate — the
  off-tube cascade responds too; "only inside the tubes" is not claimable.
* The run is the self-contained sandbox DNS at 32³ (not the pinned 48³
  snapshots); the engine accepts `--snapshots .npz/.npy/folder` and `--forcing`
  for transfer onto the pinned P4 trajectory.

## 6. Reproduction

```bash
# standalone sandbox benchmark (32³), bitwise-reproduces the protocol
python3 code/protocolith_plate06_proj_delta.py --out-dir .

# on the pinned 48³ DNS snapshots from navier-stokes-b
python3 code/protocolith_plate06_proj_delta.py \
  --snapshots /path/to/p4_48cubed_snapshots.npz \
  --nu 0.0035 --seed 424242 --h1-probe 1e-5 --evolve-steps 120 --out-dir .
```

The visual suite of this folder regenerates from `code/make_fig33.py`
(the figure + the pack charts) and `code/animator_plate06_proj_delta.py`
(3 GIF animations + the 3-D renders); every number is read from the pinned
protocol only.

## 7. Checksums

See `results/SHA256SUMS.txt`.
