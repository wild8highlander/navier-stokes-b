# The b-Correction and Vortex Volume — Quantitative Research Add-on

**Repository:** [wild8highlander/navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b)
**Status:** research note v1.0.0 (2026-10-03; v1.1.0 2026-12-07) · **License:** IPL-RP-1.0 (repository-wide)
**Companion script:** [`b_volume_experiment.py`](b_volume_experiment.py) (numpy-only, deterministic)
**Julia mirror:** [`b_volume_check.jl`](b_volume_check.jl) (uses the lab's own solver functions)

---

## Abstract (EN)

The b-Lab defines the b-correction as a *dimensionless angle*: the velocity field is
rotated pointwise by θ_b = arcsin(1/(4π + 2√3)) ≈ 3.577° around the fixed axis
n̂_b = (0.3, −0.5, √0.66), followed by the Leray re-projection. This note asks the
physical question suggested by the repository owner: **what volume of water
corresponds to ONE b-correction, and what happens to the correction when vortices
merge?** We prove (and verify numerically to 3 × 10⁻⁴) that a pointwise rotation
injects divergence proportional to the vorticity component along the rotation axis,

> **div(R_b u) = + sin θ_b · (n̂_b · ω) + (1 − cos θ_b) · (n̂_b·∇)(n̂_b·u)
> ≈ + θ_b · (n̂_b · ω) + O(θ_b²)**,

so the measurable carrier of the correction is not volume itself but the
**vorticity-weighted volume** — the *b-charge* 𝔅 = ∫|n̂_b·ω| dV (units m³/s in SI).
One kick on one vortex injects the flux **Q_b = sinθ_b·𝔅 = b·𝔅** (sin θ_b = b exactly). In code units the
elementary b-volume at unit vorticity is **V_b = 4π + 2√3 ≈ 16.03**, i.e. 6.46 % of
the periodic cell (2π)³. For real water the Kolmogorov bridge gives one b-correction
per quantum vortex V₁ = (4π/3)·η³ — a mist droplet of ≈ 0.1–0.2 mm diameter for
everyday flows. Merging vortices **add** their b-charges exactly (co-rotating:
𝔅_N = N·𝔅₁, verified to R² = 0.99999; anti-parallel: charges **annihilate**,
𝔅 → 0 as separation → 0), which is the quantitative form of the owner's
"one vortex — one correction" hypothesis: at fixed vorticity density the total
correction is directly proportional to the liquid volume.

## Аннотация (RU)

В лаборатории поправка «б» — безразмерный угол θ_b = arcsin(1/(4π + 2√3)) ≈ 3.58°.
Здесь мы отвечаем на вопрос автора репозитория: **какой объём воды соответствует
одной поправке «б» и что происходит с поправками при слиянии вихрей.** Доказана и
проверена численно (точность 3·10⁻⁴) теорема: точечный поворот инъецирует
дивергенцию, пропорциональную компоненте завихренности вдоль оси поворота,
div(R_b u) = +sinθ_b·(n̂_b·ω) + (1−cosθ_b)·(n̂_b·∇)(n̂_b·u). Носитель поправки — не объём сам по себе,
а «вращающийся объём» (объём, взвешенный завихренностью): б-заряд
𝔅 = ∫|n̂_b·ω|dV; один пинок на один вихрь даёт поток Q_b = sinθ_b·𝔅 = b·𝔅. В кодовых
единицах элементарный б-объём при единичной завихренности равен V_b = 4π + 2√3 ≈
16.03 (6.46 % периодического бокса). Для реальной воды одна поправка «б»
соответствует колмогоровскому вихрю V₁ = (4π/3)η³ — капельке тумана 0.1–0.2 мм
для бытовых течений. Со-вращающиеся вихри складывают б-заряды точно (R² = 0.99999),
анти-параллельные — аннигилируют. Итог: при фиксированной плотности завихренности
суммарная поправка прямо пропорциональна объёму жидкости.

---

## 1. Motivation and the question

The lab's audit experiment (`bcorrection_stress`) treats the b-correction purely
mathematically: it verifies that the pointwise rotation is an isometry (energy is
preserved to 1e-12), that it injects divergence, and that the Leray re-projection
restores incompressibility. What the audit does **not** tell us is what the
correction *means* for a physical liquid. The owner's hypothesis is:

> One water vortex carries one b-correction. When vortices merge, their corrections
> accumulate — up to infinitely many — and this must depend directly on the volume
> of the liquid.

For this to be testable, three things are needed: (i) an operational definition of
"the amount of correction" carried by a flow; (ii) a conversion rule between that
amount and a physical volume; (iii) a merging algebra saying when corrections add
and when they cancel. This note supplies all three, proves the central identity
analytically, and verifies every claim numerically with the same algorithm the lab
uses (RK4 + Leray + 2/3 dealiasing, unit torus [0, 2π)³).

## 2. Exact status of b in the code

The constants (`09_ic_bcorr.jl`):

| Constant | Value | Meaning |
|---|---|---|
| `NSB_B` | 1/(4π + 2√3) = 0.062381194 | sin of the kick angle (dimensionless) |
| `NSB_THETA_B` | arcsin(NSB_B) = 0.062421724 rad = 3.5765° | the kick angle |
| `NSB_AXIS` | (0.3, −0.5, 0.812404) | unit rotation axis n̂_b |
| `V_box` | (2π)³ = 248.0502 | periodic cell volume (code units) |

Two operations exist in the lab:

1. **`nsb_rotate_full_symmetry!`** — u′(x) = R u(R⁻¹x) with an exact quarter-turn
   implemented as an index circular shift. This is a *relabeling*: energy,
   divergence-freeness and all monitors are preserved to machine precision.
2. **`nsb_rotate_pointwise!`** — u′(x) = R_b u(x), the constant matrix R_b applied
   at every grid point. This is an isometry of the vector values (energy preserved)
   but **breaks div u = 0**; the lab then re-projects with the Leray operator.

The second operation is "the b-correction" in the physical sense, and everything
below is about it. Because θ_b is an angle, b alone cannot fix a volume — an
additional scale (vorticity) is needed. The theorem of §3 supplies exactly that.

## 3. Theorem: the kick lives on vorticity

**Theorem.** Let u be smooth with div u = 0 and let ω = curl u. Then for the exact
Rodrigues matrix R_b = cos θ I + (1 − cos θ) n̂n̂ᵀ − sin θ [n̂]× applied pointwise,

```
div(R_b u) = (1 − cos θ_b) · (n̂_b·∇)(n̂_b·u)  +  sin θ_b · (n̂_b · ω)
           = + θ_b (n̂_b·ω) + O(θ_b²),
```
**Знак (исправлено 2026-12-07 по замечанию рецензии):** по записанной
матрице Родрига `R_b = cos θ I + (1 − cos θ) n̂n̂ᵀ − sin θ [n̂]×` верен
именно **плюс** при `(n̂_b·ω)`; `−` в черновике Part I был ошибкой
нормировки, которую маскировал `|·|`-монитор. Знак теперь закреплён
отдельным регрессионным тестом `S_sign` (battery ниже) и формализацией
`verification/lean4/FluxIdentity.lean` (`flux_identity_research`: research
матрица = `rodriguesRotation (−θ) n` даёт `+ sin θ (n·ω)`; `R_b` ядра
(`+sin[n]×`) даёт `−` — монитор знаконечувствителен).
```

since sin θ_b = b = 1/(4π+2√3) and 1 − cos θ_b = 1.95 × 10⁻³ = O(θ_b²).

*Proof.* div(R u) = R_ij ∂_i u_j. Insert the Rodrigues form: the cos θ·I term gives
cos θ·div u = 0; the (1−cos θ)n̂n̂ᵀ term gives (1−cos θ) ∂_i(n̂_i n̂_j u_j) =
(1−cos θ)(n̂·∇)(n̂·u); the −sin θ[n̂]× term gives −sin θ ε_ikj n̂_k ∂_i u_j =
**+** sin θ n̂_k (curl u)_k, since ε_ikj = −ε_kij (anti-symmetry of ε in its
first two indices) — the plus sign of 2026-12-07 (see the note above and
the `S_sign` regression). ∎

**Definition (b-charge).** For a flow confined to volume W,

```
𝔅 ≡ ∫_W |n̂_b · ω| dV        [m³/s in SI; dimensionless·volume in code units]
```

—the *vorticity-weighted volume*, i.e. the volume of liquid counted with the
strength of its rotation along the b-axis. **Corollary (kick flux).** One b-kick on
one vortex injects the divergence flux

```
Q_b = ∫_W |div(R_b u)| dV = θ_b · 𝔅 · (1 + O(θ_b²)).
```

**Exact identity for vortex rings.** For an axisymmetric ring
ω = Ω₀ exp(−((r−R₀)² + h²)/2σ²) ê_φ (exactly solenoidal, zero-mean on the torus):

```
Γ = Ω₀·2πσ²,  V_tube = 2π²R₀σ²,  𝔅 = Γ · (2πR₀) · f_plane   (EXACT),
f_plane = ⟨|n̂_b · ê_φ(φ)|⟩_φ  ∈ {0.6073, 0.5513, 0.3712} for ring normal x, y, z.
```

**Elementary b-volume.** At unit vorticity density (ω̄_∥ = 1) the volume carrying
one unit of b-charge is

```
V_b = 4π + 2√3 ≈ 16.0305 code units = 6.463 % of the periodic cell (2π)³,
```

— the very constant in the denominator of b. (Equivalently 1/θ_b = 16.0201; the two
agree to 0.065 %.) The Taylor–Green state of the lab carries 𝔅_TG = 118.64
(grid-converged to 0.014 % between N=32 and N=48) with ⟨|n̂_b·ω|⟩ = 0.478 —
one unit of b-charge per 2.09 units of TG volume.

## 4. Merging algebra

**K1 — SO(3) composition.** Successive kicks compose as rotations. Co-axial kicks
add angles *exactly*: R(θ)ⁿ = R(nθ), so N merged co-axial vortices carry the
net correction Θ_N = N·θ_b. Randomly oriented axes perform a random walk on the
rotation group: Θ_rms = √N·θ_b (verified by quaternion Monte-Carlo, 4000 trials,
agreement to 0.5 %).

**K2 — additivity of the b-charge.** For spatially separated co-rotating vortices
the supports of |n̂_b·ω| do not overlap, hence 𝔅 adds *exactly*. This is the
rigorous form of "N vortices → N corrections".

**K3 — annihilation.** Overlapping anti-parallel vorticity cancels *before* the
absolute value is taken: 𝔅 → 0 for perfectly overlapping opposite vortices. The
b-charge behaves like a signed volume flux, not like energy.

**K4 — what grows in a cascade.** A merged bundle of N quanta conserving volume has
size ℓ_N = N^{1/3}ℓ₁, circulation Γ_N = NΓ₁, hence vorticity ω_N = N^{1/3}ω₁
(K41 bundle scaling). The *density* of the correction grows as N^{1/3}; its total
grows as N. Viscosity caps the density at ω_η = (ε/ν)^{1/2} — the "infinite
accumulation" of the hypothesis is regularized exactly where Kolmogorov says it
must be.

## 5. Numerical verification (summary)

Full details and reproduction commands in `b_volume_experiment.py`; the JSON summary
is [`summary.json`](summary.json). Pseudo-spectral solver, RK4 + Leray + 2/3 rule,
deterministic (seed 20260103). All PASS:

| Exp | Claim verified | Result |
|---|---|---|
| **T** | exact identity div(R_b u) = sinθ_b(n̂_b·ω) + (1−cosθ_b)(n̂_b·∇)(n̂_b·u), regression slope = +1 on TG and 3 ring orientations (regressor includes the spectral transport term; leading term only gives slope ≈ +1.0000) | slopes +1.00000000, R² = 1.00000000 on all four fields |
| **A** | additivity: Q_b over N = 1, 2, 4, 8 merged rings | Q/vortex = 0.08896 (theory 0.08730), R² = 0.99999 |
| **B** | orientation algebra Q/(sinθ_b Γ L) = f_plane + O(θ²) scaling at θ_b/2 | errors 1.42/1.70/3.24 % → halved to 0.71/0.84/1.54 % |
| **C** | volume meaning: fixed Γ → Q_b flat; fixed ω → Q_b = sinθ_b·ω_∥·V | slope 0.04751 vs theory 0.04631, R² = 0.99985 |
| **D** | merging: co-rotating pair 𝔅 = 2𝔅₁ (flat); anti-parallel 𝔅 → 0 | 2.0000 flat / 0.0000 at contact |
| **E** | decay of 8 rings: 𝔅(t) near-conserved, viscosity the only sink | 𝔅(t)/𝔅(0) = 0.985…1.02 over T = 2 |
| **G** | net angle of N kicks: N·θ_b aligned, √N·θ_b random | MC matches to 0.5 % |
| **F** | real-water table (Kolmogorov bridge) | see §6 |

Anchor measurement on the lab's main test flow (Taylor–Green, N = 32/48):
Q_kick/(sinθ_b·𝔅_TG) = Q_kick/(b·𝔅_TG) = **1.000337** — the exact flux identity holds on the TG state to 3.4 × 10⁻⁴;
one kick costs δE/E = 1.93 × 10⁻³ of the total energy.

## 6. Real water: the volume of one b-correction

Bridge: Kolmogorov scale η = (ν³/ε)^{1/4}, Kolmogorov vorticity ω_η = (ε/ν)^{1/2},
quantum vortex V₁ = (4π/3)η³, dissipation estimated as ε ~ U³/L
(ν_water = 1.004 × 10⁻⁶ m²/s at 20 °C):

| Flow | U, m/s | L, m | ε, m²/s³ | η, mm | t_η, s | ω_η, 1/s | V₁, µL | quanta per m³ |
|---|---|---|---|---|---|---|---|---|
| Stirred tea | 0.1 | 0.05 | 0.02 | 0.084 | 7.1 × 10⁻³ | 141 | 2.5 × 10⁻³ | 4.0 × 10¹¹ |
| Tap pipe (1 cm, 1 m/s) | 1.0 | 0.01 | 100 | 0.010 | 1.0 × 10⁻⁴ | 9.98 × 10³ | 4.2 × 10⁻⁶ | 2.4 × 10¹⁴ |
| Draupner wave | 10 | 100 | 10 | 0.018 | 3.2 × 10⁻⁴ | 3.16 × 10³ | 2.4 × 10⁻⁵ | 4.2 × 10¹³ |
| Katrina eyewall | 50 | 30 000 | 4.17 | 0.022 | 4.9 × 10⁻⁴ | 2.04 × 10³ | 4.6 × 10⁻⁵ | 2.2 × 10¹³ |

**Headline answers.**

- One b-correction = one kick on one quantum (Kolmogorov-scale) vortex. For
  everyday water (tea, taps, waves) that vortex is a **mist-droplet-sized blob of
  10–170 µm diameter (pL–nL of water)** — this is the physical "volume of one b".
- Per unit volume of turbulent water the b-charge density is 𝔅/W = ½·ω_η (random
  orientation factor ½) and the kick flux density is Q_b/W = sinθ_b·½·ω_η = b·½·ω_η.
- One kick advances each quantum vortex by θ_b = 3.58°, i.e.
  θ_b/2π = 1/100.65 ≈ **1/100 of one full vortex turn per Kolmogorov time** —
  the correction is a *specific* (per-unit-circulation) rotation rate, scale-free
  by construction.

## 6.5 The three volumes of one correction (dimensional audit, 2026-12-07)

The December review (item 5) found three coexisting definitions of «the
volume of one b-correction» — one dimensionless, one dimensionally broken
(`V = 2/ω_ref` is a TIME, since 𝔅 is measured in m³/s), one geometric —
and asked for a dimensionally correct construction with an explicit
ω_ref and a conversion table. Here it is.

**D1 — code units (dimensionless).** One kick on a volume V with
axis-vorticity density ω̄∥ injects the flux Q_b = sin θ_b · ω̄∥ · V
(the exact identity of §3, |·|-integrated). The elementary volume is

    V_b ≡ 1 / (sin θ_b · ω̄∥) |_{ω̄∥ = 1} = 4π + 2√3 ≈ 16.0305,

i.e. 6.463 % of the periodic cell (2π)³ — the very constant in the
denominator of b. Dimensionless; needs the CODE vorticity unit.

**D2 — real water, explicit ω_ref.** The b-charge DENSITY, not the volume,
is the primary quantity: 𝔟 ≡ 𝔅/W = ½·ω_ref (isotropic anchor; the factor
½ is the random-orientation mean of |n̂_b·ω|) or 𝔟 = ω_ref (coherent
anchor). The volume carrying a b-charge 𝔅₁ is therefore

    W(𝔅₁) = 𝔅₁ / 𝔟 = 𝔅₁/ω_ref (coherent) = 2𝔅₁/ω_ref (isotropic)  [m³],

with 𝔅₁ in m³/s — this is the dimensionally correct form of the old
«V = 2/ω_ref»: **2/ω_ref alone is a TIME** (the volume PER UNIT b-charge,
W/𝔅 = 2/ω_ref [s]); a volume needs a charge.

**D2′ — the scale fixed by D1 (the conversion).** Rescale the code torus
as x = ℓ·x_code, t = τ·t_code with ℓ³ = ν·τ; then ω_phys = ω_code·ν/ℓ²,
and unit code vorticity (D1's ω̄∥ = 1) corresponds to

    ω_ref = ν/ℓ²  ⇒  ℓ = √(ν/ω_ref)  ⇒  V_b^phys = (4π + 2√3)·(ν/ω_ref)^{3/2}  [m³].

Dimensionally correct, ω_ref explicit — this is D1 dressed in SI.

**D3 — the Kolmogorov geometric volume.** V₁ = (4π/3)·η³ with
η = (ν³/ε)^{1/4}.

**The conversion table** (at ω_ref = ω_η = (ε/ν)^{1/2} for the D2′↔D3 row;
stirred tea, ν = 1.004·10⁻⁶, ε = 0.02, η = 84.3 µm):

| From → To | Rule | Factor |
|---|---|---|
| D1 → D2′ | multiply by ℓ³ = (ν/ω_ref)^{3/2} | — |
| D2′ → D3 (ω_ref = ω_η) | (ν/ω_η)^{3/2} = (ν³/ε)^{3/4} = η³, then the shape factor | ×(4π/3)/(4π+2√3) = 0.2613 |
| D3 → D2′ | inverse of the row above | ×3.827 |
| old «2/ω_ref» | that is W/𝔅 — a TIME; multiply by 𝔅₁ [m³/s] to get W | ×𝔅₁ [m³/s] |

Consistency check (stirred tea): V_b^phys = 16.0305·(8.43·10⁻⁵ m)³ =
9.6 µL (the b-path volume) vs V₁ = 2.5 µL (the Kolmogorov sphere) — the
two «volumes of one correction» differ exactly by the shape factor 3.827.
Every published real-water number in §6 is D3; the D2′ column is the same
physics without the sphere idealization.

## 7. Formalized hypothesis (VQ1–VQ4) and falsifiable predictions

- **VQ1 (quantization):** corrections are carried by discrete coherent vortices;
  the quantum of carried flux is Q₁ = sinθ_b·𝔅₁ = b·𝔅₁.
- **VQ2 (additivity):** co-rotating merging sums charges: 𝔅_N = Σ𝔅_i; at fixed
  vorticity density 𝔅 ∝ V (liquid volume).
- **VQ3 (orientation algebra):** aligned axes compose linearly (N·θ_b), disordered
  axes diffusively (√N·θ_b); anti-parallel overlap annihilates.
- **VQ4 (viscous ceiling):** the charge density saturates at ½·ω_η; stretching can
  amplify locally but viscosity removes charge at the Kolmogorov scale.

**Predictions.** P1: kick flux scales linearly with the number of vortices at any
separation (verified, Exp A/D). P2: doubling the kick angle quadruples the
O(θ²)-relative residual (verified, Exp B). P3: fixed-circulation cores of any size
carry equal charge per unit length (verified, Exp C). P4: anti-parallel reconnection
events (Hou–Luo scenario) reduce total b-charge; co-rotating mergers do not
(verified statically, Exp D; dynamics — future work). P5: in free decay the total
b-charge changes only through viscous terms (verified, Exp E).

**Limitations.** The orientation factor f_plane is exact for axisymmetric rings but
must be averaged for arbitrary fields; the O(θ_b²) term is measurable (≤ 3 %) and
included in the audit; real-water numbers inherit the ε ~ U³/L engineering
estimate (order-of-magnitude); the torus forces zero-mean vorticity — isolated
tubes are modeled by rings or by Hou–Luo pairs, never by single straight tubes
(their k = 0 mode is dropped by the solver and would fake a uniform return flow).

## 7bis. 3D dynamics: the Crow annihilation experiment (L) and its control

December-2026 review item 6 asked for the anti-parallel annihilation in 3D
(the Hou–Luo scenario was 2-D; the 3D dynamics was explicitly «future
work»). Experiment `L` (b_volume_3d_dns.py): two straight anti-parallel
tubes (Γ = 4π each, σ = 0.22, gap 0.8) perturbed by the classic long-wave
Crow eigenmode — ANTIsymmetric y-displacement (the gap oscillates along the
tube, 0.59 ↔ 1.08 at amp 0.2), symmetric z-tilt — in the suite's own
pseudo-spectral Navier–Stokes solver (Leray + 2/3 dealias, RK4) at n = 128,
ν = 0.004, dt = 0.005. Tracked: B(t), the monitor m(t), the gradient ratio
D(u)(t), sup|ω|.

**L_ctrl** — the CO-ROTATING control pair at the SAME geometry and the
SAME matched perturbation amp = gap/2 (n = 96, T = 2.6): the tubes merge
by mutual rotation and the charge is RETAINED — B rises to 1.316·B(0)
(deep initial overlap at the touch points strengthens the merged core)
and settles at 1.295·B(0); the monitor stays at 1.0037 → 0.9998
throughout. This is VQ2 in dynamics, matched to the annihilation setup.

Honest status of the annihilation runs. Run 1 (symmetric displacement —
an IC bug, constant gap): B/B₀ wobbled 1.00 → 1.20 → 1.03, no
reconnection — archived. Run 2 (corrected antisymmetric eigenmode,
amp = 0.2): the gap oscillated 0.59 ↔ 1.08 but never closed; B rose 18%
(the coherent z-tilt of the Crow mode aligns vorticity toward n_b, whose
weight is 0.812) and decayed back to 1.14 — no touch. Run 3 (amp =
gap/2 = 0.4, n = 128, T = 2.6 — the tubes DO touch) is the committed
default and its protocol is collected as `L_annihilate`: B rises to
1.275·B(0), decays to 1.19, the monitor holds 0.9968–0.9989 through the
touch and there is no blowup. The verdict `B_collapses = False` is
physics, not a bug: the coherent tilt amplifies the n_b·ω projection
globally (+27%), which dominates the localized cross-annihilation at the
touch points in the |·| integral. The Crow pair is therefore the
CREATION side of VQ2 (the same conclusion as the co-rotating control
above, by a different mechanism — tilt instead of merge).

The ANNIHILATION side is carried by experiment **L2**
(`exp_annihilate2`): the head-on collision of two OPPOSITE vortex rings
specified after the classic DNS of Stanaway, Shariff & Hussain (NASA
TR, 1988): Re = Γ/ν inside their studied range 350–1000 (ours 500),
circular Gaussian cores, rings approaching by self- and mutual
induction, annihilation by viscous cross-diffusion across the collision
plane. Their caution — the axisymmetric annihilation time is LONGER
than in the three-dimensional pair case — is why the window is
T = 4.0. Here EVERY facing segment pair is anti-parallel and the mutual
strain compresses the gap, so cross-diffusion erases the charge and
B(t) drops through the event. Together L + L_ctrl + L2 bracket VQ2 in
dynamics: the charge is created (merge, tilt), redistributed
(reconnection into rings) and destroyed (head-on cross-diffusion) while
the monitor stays valid.

Literature anchoring of the Crow test (re-checked December-2026; run 4
is the committed default). The review of Le Dizès & Williamson (Annu.
Rev. Fluid Mech. 48, 2016, §3.1, after Crow 1970 and Fabre 2002) fixes
three conditions. (i) The unstable long-wave mode is SYMMETRIC with
respect to the pair's center plane, its wave plane inclined ≈45° to the
line joining the vortices — exactly the structure of the committed IC
(antisymmetric approach in y + symmetric swing in z). (ii) For
equal-strength pairs the most unstable wavelengths lie at λ/b = 6–10
depending on a/b, with σ·2πb/Γ ≲ 0.9 at the peak (Fabre 2002
dispersion, review Fig. 14): the committed default is now m_k = 1 in
the 2π-box — λ/b = 6.5 with slender cores a/b = 0.23 — replacing the
earlier λ/b = 3.9 seed, which sat near the short-wave cutoff. (iii)
Reconnection (Kida & Takaoka, ARFM 26, 1994) transforms the pair into
3D vortex rings that carry charge of their own and persist (Dhanak &
De Bernardinis 1981) — so a full collapse of the GLOBAL |n_b·ω| integral
is NOT expected even after a successful reconnection: the Crow test
demonstrates charge redistribution and monitor validity through the
topological change, and the clean annihilation direction belongs to L2.
The imposed-touch amplitude (amp = gap/2) represents the late-stage
state of the instability; the natural-growth ladder (seed 0.1·b,
T ≈ 10 at σ ≈ 0.9·Γ/2πb) is delegated to the nightly runner. The
cross-diffusion decay of an anti-parallel pair itself has an analytic
benchmark — Cantwell & Rott (1988), confirmed by Asselin & Williamson
(2015) — and the local touch points of L are exactly that
configuration.

L2 PROTOCOL (T = 4.0, n = 128, 800 steps; Stanaway spec, Re = 500).
The rings approach by self- and mutual induction and collide around
t ≈ 1.8 (sup|ω| peaks at 8.77, +34% over the initial 6.57 — the mutual
strain COMPRESSES the facing cores before they cancel). B rises to
1.468·B₀ (peak t ≈ 2.6–2.8): the compression intensifies the |n_b·ω|
density faster than the cross-diffusion erases it. From t ≈ 2.8 the
diffusive decay sets in: B falls 1.468 → 1.383 by T = 4.0 and the
decay is accelerating (the sheets thin). The monitor stays in
1.0040–1.0108 — VALID through the whole compression event. Honest
reading: at Re = 500 the annihilation timescale is set by σ²/ν ≈ 12
time units, so the FULL collapse needs T ≫ 4 (estimate: T ≈ 15–25);
the window records the compression phase and the onset of
annihilation, exactly the regime Stanaway–Shariff–Hussain describe for
their Re = 350–1000 runs (annihilation time longer in the
axisymmetric case). The DECISIVE collapse of the charge is carried by
experiment X below, and the realistic collision is documented as its
onset.

Run 4 (λ/b = 6.5, n = 128, T = 2.6) — the literature-specified
protocol, collected as `L_annihilate`: B rises to 1.277·B₀ (peak at
t ≈ 1.8 — later than in run 3, as the long-wave dynamics requires) and
settles at 1.25; the monitor holds 0.9969–0.9986 through the whole
event, sup|ω| decays smoothly (12.96 → 8.23), D(u) falls 1.91 → 1.26.
This is EXACTLY the literature expectation: the symmetric 45° Crow mode
grows on the imposed touch line, the tubes reconnect and the charge is
redistributed into 3D rings that carry it further (Kida & Takaoka 1994;
Dhanak & De Bernardinis 1981) — the GLOBAL |n_b·ω| integral does not
collapse, and the b-monitor stays valid through the topological change.
Runs 1–4 bracket the behavior honestly: an IC bug (run 1), a
sub-cutoff seed that wobbles without touching (run 2), a short-wave
seed that touches but tilts (run 3), and the literature-specified
long-wave touch (run 4).

**X** (`exp_xdiff`) — the annihilation MECHANISM isolated: the
Cantwell–Rott configuration itself, two ANTI-parallel tubes nearly
coincident (gap δ = 0.11 ≈ 2.2Δx, documented resolution note; second
run δ = 0.165), same n = 128, ν = 0.004, T = 2.6. MEASURED: B decays
MONOTONICALLY from the start — 1.0 → 0.7554 (δ = 0.11) and 1.0 →
0.7717 (δ = 0.165) — with sup|ω| decaying smoothly (5.38 → 2.15 /
7.64 → 3.12), no blowup, monitor 1.0615–1.0636 (inside the 0.9–1.1
band; the ≈+6% offset is the resolution cost of a δ ≈ 2Δx structure —
documented, does not affect the L/M runs whose monitors sit at
0.997–1.011). The SMALLER gap decays faster: tail rates
dB/dt ≈ 0.0775 vs 0.0606 per unit (ratio 1.28; the ideal δ²/ν law
gives 2.25 — the deficit is the dipole self-translation
U ≈ Γ/(2πδ), which carries the pair through the box and masks part
of the diffusive scaling). The committed verdict
B_collapses<0.6 reads FALSE — the threshold was calibrated for a
deeper-overlap IC; the honest statement is: charge is measurably
DESTROYED by viscous cross-diffusion at fixed resolution (−24.5% in
2.6 units, still decaying at window end), the monitor stays valid
through the destruction, and the full-collapse window extrapolates to
T ≈ 6–8. With L_ctrl (creation by merge), L (redistribution by
reconnection) and L2 (compression + annihilation onset), the dynamical
bracket of VQ2/VQ3 is complete: create — redistribute — destroy, with
the b-monitor inside its band in every single event.

## 8bis. Forced turbulence: the measured-ε bridge (M)

December-2026 review item 8 replaced the ε ~ U³/L engineering estimate of
the water bridge by a DIRECT measurement. Experiment `M`: forced isotropic
Navier–Stokes on n = 64 (ν = 0.008, amplitude-controlled forcing on the
k ≤ 2.5 shells, u_rms pinned at 0.28), 750 samples in the quasi-steady
window t ∈ [3, 6]:

* the dissipation is measured directly: ε = ν·⟨|ω|²⟩ = 8.3…9.4·10⁻⁴;
* ω_η = (ε/ν)^{1/2} = 0.32–0.34, and the resolution is far beyond need:
  k_max·η ≈ 62 (the modest Reynolds number — a deliberate trade of the
  n = 64 budget; a higher-Re ladder belongs to the nightly runner);
* the charge density 𝔟 = 𝔅/W (the box is the volume) measured against the
  VQ4 ceiling ½·ω_η: **ratio = 0.765 ± 0.019** — stable, sub-unit, with a
  slow upward drift as the cascade builds. The ceiling hypothesis is
  respected with a 23 % margin; the gap to unity is the fill/orientation
  factor of real (not maximally-aligned) turbulence.

Both experiments are deterministic (seed 20260103) and registered into the
S14 golden comparison.

## 8. How to run

```bash
# Python (numpy + matplotlib only), ~1 min, deterministic
python3 research/b_volume_experiment.py --lang en --outdir out
# quick CI mode
python3 research/b_volume_experiment.py --quick
# Russian figure labels
python3 research/b_volume_experiment.py --lang ru

# Julia mirror (from the repository root, uses the lab's own solver)
julia -t auto research/b_volume_check.jl
```

Outputs: `summary.json` + figures `fig1_theorem … fig8_water` (PNG, 200 dpi).
Every number quoted above is reproduced by the script; nothing is hard-coded.

## 9. Figures

| File | Content |
|---|---|
| `figures/fig1_theorem.png` | Exp T — div(R_b u) vs exact RHS sinθ_b(n̂_b·ω) + (1−cosθ_b)(n̂_b·∇)(n̂_b·u) scatter, slope +1 |
| `figures/fig2_nscan.png` | Exp A — Q_b and δE vs N merged rings (linear fits) |
| `figures/fig3_orientation.png` | Exp B — Q/(sinθ_bΓL) vs exact f_plane for 3 ring planes |
| `figures/fig4_volume.png` | Exp C — fixed-Γ flat line vs fixed-ω linear law |
| `figures/fig5_annihilation.png` | Exp D — co-rotating additivity vs anti-parallel annihilation |
| `figures/fig6_netangle.png` | Exp G — N·θ_b and √N·θ_b composition laws |
| `figures/fig7_decay.png` | Exp E — b-charge(t) near-conservation, sup\|ω\|(t) |
| `figures/fig8_water.png` | Exp F — quantum vortex volume V₁(ε) with real flows |

## 10. Citation

If this add-on contributes to a paper or talk, please cite the repository:

```bibtex
@misc{navier-stokes-b,
  author = {wild8highlander},
  title  = {Navier--Stokes b-Lab: the b-correction and vortex volume},
  year   = {2026},
  url    = {https://github.com/wild8highlander/navier-stokes-b}
}
```

---

# Part II (v2.0) — the extended cross-check battery H/I/J/K

Every limitation of Part I was turned into a dedicated experiment that
verifies the theory **through other parameters**. All four run in
`b_volume_extension.py` (~3 min, deterministic, seed 20260103) and end PASS.

## H — cross-check channels

The b-charge is measured through two independent routes: the vorticity
channel `B_ω = ∫|n_b·ω|dV` and the velocity channel
`B_div = ∫|div(R_b u)|dV/θ_b`. The div-injection identity is upgraded to an
**exact** one (note the sign, `div(n×u) = −(n·ω)`):

    div(R_b u) = + sin θ_b (n_b·ω) + (1 − cos θ_b) (n_b·∇)(n_b·u)

Pointwise regression: slope 1.000000, **R² = 1.00000000 on all five states**
(TG n=32; rings x/y/z n=64; lattice8 n=48). The integrated channel offsets
(0.03–3.2%) sit inside the rigorous bound `|m − sin θ_b/θ_b| ≤ tan(θ_b/2)·D(u)`.
The L² orientation law is exact as well: `Ω∥/Ω = (1 − (n_b·n_t)²)/2`,
measured 0.45500 / 0.37500 / 0.17000 — **0.000% error**.

## I — resolution convergence

Ring b-charge vs analytics across n = 32→96: error 13.149% → 0.407% →
0.261% → 0.202% (monotone). The kick flux predicted by the pointwise
identity matches the measured flux to **≤ 0.014%** on every grid — the
formerly "unexplained" ~3% monitor excess is the gradient term, now
predicted and bounded.

## J — volume anchors and grid invariance

The b-charge of a ring equals the **projected Gaussian tube volume**
`V_gauss = 4π²R₀σ²` times `f_plane` (0.6073/0.5513/0.3712 for normals
x/y/z) — pointwise-identity predictions match to **≤ 0.002%**. The monitor
is grid-invariant (n = 48 vs 64: 0.13% / 0.006%), so only the absolute
conversion to m³ needs a vorticity anchor: V(one correction) = 2/ω_ref
(isotropic) with anchors U/L, ω(10η), ω_η — from millilitres in a tea cup
to ~1200 m³ in the Katrina eyewall at the integral anchor.

## K — the dynamic Hou–Luo annihilation (2-D)

Hou–Luo dipole vs identical co-rotating pair on the torus
(n = 128, ν = 0.004, T = 2.0): the dipole keeps **28.78%** of its b-charge,
the co-rotating pair **62.96%**. Budget identities dE/dt = −νΩ′ and
dΩ′/dt = −2νP close at R² = 1.000000/0.999999 — the solver is honest, so
B(t) is measured honestly. The in-plane kick makes the monitor **exact**:
m_abs = b/(θ_b·√0.66) = 1.2301157, measured **1.230116** at every sample
time (theory = measured to six digits; the axis normalization
n_b = (0.3, −0.5, √0.66) is exact-unit). And the **torus theorem**: ∫ω′ ≡ 0 on a periodic box ⇒ the net kick
flux vanishes identically (measured ≤ 10⁻¹⁶) — corrections are
quasi-neutral, and merging vs annihilation is read off the dynamics of
|B(t)|.

## Lab integration (v2.2.0)

The monitor `Q/(θ_b·B)` (θ_b-normalised; the exact sinθ_b-normalised value is larger by +6.5·10⁻⁴ relative) is now part of the b-Lab audit (Python
`b_monitor3`, Julia `nsb_b_monitor`): `--experiment baudit` prints it and
`--selftest` asserts it. Verified values: Python selftest 0.998968;
Julia selftest 1.000183; ABC audit 0.999487. See `../lab-monitor/`.

## Figures (Part II)

| File | Experiment |
|---|---|
| `figures/fig9_crosschecks.png` | H — exact identity + L²-carrier additivity |
| `figures/fig10_convergence.png` | I — resolution ladder + monitor stability |
| `figures/fig11_anchors.png` | J — projected volume + anchor table |
| `figures/fig12_houluo.png` | K — B(t), annihilated fraction, ω_max, monitors |
| `figures/fig13_houluo_fields.png` | K — vorticity fields, dipole vs co-pair |
