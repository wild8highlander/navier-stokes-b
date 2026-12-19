# 34 — the creative atlas: band-pass LES brake, Taylor–Green taming, Reλ scaling, alignment & holonomy (Plate Ⅶ)

**Protocol:** `p34d_creative_atlas.json` (five experiments A–E, one reproducible
run, 38.69 s; sandbox DNS 32³ + the 16³→48³ scaling ladder, seed 424242).
**Date:** 2026-12-18.

This is the English mirror of the RU twin's study text; the pinned protocol
(`results/p34d_creative_atlas.json`) is a byte-identical copy of the atlas
edition `Phases/EN/P34EN/results/creative-atlas-p34en.protocol.json`.

## 1. The question

Plate Ⅵ (No.33) gave the brake an exact address: the coherence between the
rotation axis and ω̂ in the solenoidal field. No.34 runs five creative
extensions, each probing the brake where nobody had reached yet: **inside a
band of high modes** (an LES regime), **at the Taylor–Green enstrophy peak**
(the direct test against the blow-up scenario and the BKM integral
I = ∫‖ω‖∞ dt), **across the Reynolds ladder**, **at the microscopic
vortex-stretching mechanism**, and **in the irreversibility of composed
rotations** (holonomy).

Constants as everywhere: `b = 1/(4π + 2√3) = 0.06238119412102824`,
`θ_b = arcsin b ≈ 3.5765°`.

## 2. The five experiments

**A. The band-pass LES brake (k > k_c only).** Can the rotation act only on
small scales? Yes: at k_c = 1.5 → 9.0 the dissipation deficit
Δε_odd/ε₀ = −1.68%, −0.36%, −0.10%, −0.02%, −0.002% — the linear response
lives in the spectrum and switches off exactly where the band ends. Chronic
mode: a +θ_b/2 kick every 5 steps at k_c = 4 for 120 steps — **energy
99.953% retained** (−0.047%), enstrophy −1.29%. A ready subgrid module: the
in-band brake leaves the large structures untouched.

**B. Taylor–Green peak taming (ν = 0.002).** The classical ‖ω‖∞ growth
scenario (the BKM counter). Control: Ω_peak = 3.0756, ‖ω‖∞^peak = 15.30. A
single +θ_b kick at t = 3: peak **3.0531**; a −θ_b kick: 3.0786 (the
mirror symmetry holds here too). The **adaptive brake** — 27 weak kicks,
only while dΩ/dt > 0 — cuts the peak to **2.9594 (−3.78%)** and the peak
vorticity to **15.05**. The first direct test where the phase-coherent kick
attacks the peak itself, not just the cascade tail.

**C. Reynolds scaling (16³ → 48³, Reλ = 25.6 → 115.8).** Ω₁/Ω₀ = −0.281,
−0.311, −0.295, −0.242 — the power law |Ω₁/Ω₀| ∝ Reλ^(−0.085): the brake
signature **does not vanish** with resolution. The Germano Q-share (R14d):
99.97%, 99.96%, 99.97%, 99.95% on every grid — the No.33 closure is
Reynolds-robust.

**D. The microscopic mechanism (Ashurst PDFs of |ω̂·ê₂|).** Why does the brake
brake? The mean |cos| between vorticity and the intermediate strain
eigenvector: control **0.5858**; **B₊θb: 0.5667** — the rotation tilts ω̂
*away* from the stretching axis (vortex stretching weakens); **B₋θb:
0.6004** — it tilts toward. The brake is geometry: the rotation changes the
ω̂–ê₂ alignment statistics, and the cascade answers.

**E. Non-Abelian holonomy B₋θ ∘ B₊θ − I.** The loop error
‖B₋θB₊θu − u‖₂/‖u‖₂ grows as **θ^1.840** (raw probe; the Leray-projected
loop errs slightly less) — direct numerical evidence that local rotations
about non-parallel ω̂ axes do not commute: the field does not unwind. The
curvature of the phase-gyre flow is measured.

## 3. The verdicts

| Exp. | Question | Measured verdict |
| :--- | :--- | :--- |
| A · band-pass LES brake | does B_θ work on k > k_c only? | Δε_odd −1.68% → −0.002% across k_c; chronic kick: energy 99.953%, enstrophy −1.29% |
| B · Taylor–Green taming | does a kick cut the enstrophy peak? | adaptive brake: Ω_peak 3.076 → 2.959 (−3.78%); ‖ω‖∞ 15.30 → 15.05 |
| C · Reynolds scaling | does the brake survive 16³ → 48³? | \|Ω₁/Ω₀\| ∝ Reλ^(−0.085); Q-share 99.95–99.97% |
| D · Ashurst alignment | what is the micro-mechanism? | \|ω̂·ê₂\|: 0.5858 → 0.5667 (B₊θb, away from stretching) / 0.6004 (B₋θb, toward) |
| E · holonomy | are compositions irreversible? | loop error ∝ θ^1.840 — non-commuting axis curvature |

## 4. What it means for the program

1. **A LES mode of the brake exists.** The band-pass version (k > k_c only)
   with 99.95% energy retention over 120 steps is a direct subgrid-module
   candidate with a predictable cost.
2. **The brake acts on the peak itself.** Taylor–Green is the canonical BKM
   counter; −3.78% on the peak via the adaptive brake is the first result in
   which the phase-coherent kick works against the blow-up scenario directly.
3. **The signature does not dissolve with Reλ** (exponent −0.085): the brake
   is not a viscous grid artifact but a property of the cascade geometry.
4. **The mechanism is resolved at the alignment-PDF level:** the rotation
   statistically tilts ω̂ away from ê₂ — the microscopic cause of the
   dissipation deficit measured blind since No.30.
5. **The holonomy θ^1.840** is the first quantitative measurement of the
   irreversibility of B_θ compositions: the "phase gyre" has a measurable
   curvature.

## 5. Honest caveats

* Experiments B and A are sandbox runs at 32³ (ν = 0.002 for Taylor–Green);
  the pinned P4 48³ trajectory was not used — transfer onto it stays the
  next step.
* Experiment C is four independent grids with their own ν; the −0.085
  exponent is a four-point fit.
* The Ashurst PDFs are averaged over the snapshot window; error bars are not
  part of the protocol (means over 24 snapshots).
* No.34 introduces no gates: the five verdicts are measured results, not
  pass/fail calls against frozen thresholds.

## 6. Reproduction

```bash
python3 code/protocolith_plate07_creative_atlas.py   # ~39 s, reproduces the protocol
python3 code/visualpack_plate07_creative_atlas.py    # the figure + the pack charts
python3 code/animator_plate07_creative_atlas.py      # 3 GIF animations + the 3-D renders
```

See `results/SHA256SUMS.txt` for the checksums.
