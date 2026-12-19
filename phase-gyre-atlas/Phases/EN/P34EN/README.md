# Plate VII · Creative Atlas: Band-Pass LES, Taylor–Green Taming, `Reλ` Scaling, Alignment & Holonomy (`P34EN`)

**Module:** `B·BRIDGE` · **Atlas Target:** `Phases/EN/P34EN/`  
**RU twin:** [`Phases/RU/P34/README_ru.md`](../../RU/P34/README_ru.md)  
**Protocol:** `results/creative-atlas-p34en.protocol.json` · **Runtime:** `38.69 s`

## Five Creative Extensions

| Exp. | Question | Key Quantitative Finding |
| :--- | :--- | :--- |
| **A. Band-Pass LES Brake** | Can $B_\theta$ act purely on high-$k$ modes ($k > k_c$)? | `k_c = 1.5→9.0` yields $\Delta_{\mathrm{odd}}\varepsilon/\varepsilon_0$: `-1.68%, -0.36%, -0.10%, -0.02%, -0.002%`. Chronic kick (`k_c=4`, every 5 steps, `+\theta_b/2`, 120 steps): **Energy `99.953%` retained (`-0.047%`)**, **Enstrophy `-1.29%`**. |
| **B. Taylor–Green Taming** | Can a phase-only kick tame peak vortex stretching ($\nu=0.002$)? | Peak $\Omega$: control **`3.076`**, single `+\theta_b` kick at `t=3`: **`3.053`**, `-\theta_b`: **`3.079`**, **adaptive brake (27 kicks while $d\Omega/dt>0$): `2.959` (`-3.78%`)**, $\|\omega\|_\infty$: **`15.30 → 15.05`**. |
| **C. Reynolds Scaling** | Does the brake survive from `16³` to `48³`? | `Reλ = 25.6 → 115.8`: `Ω₁/Ω₀ = -0.281, -0.311, -0.295, -0.242` (**$\alpha = -0.085$**). Germano $\mathbb{Q}$-share: **`99.97%, 99.96%, 99.97%, 99.95%`**. |
| **D. Ashurst Alignment PDF** | What is the *microscopic* mechanism of the odd brake? | Mean $|\hat{\omega}\cdot\hat{e}_2|$ (intermediate $S_{ij}$ eigenvector): control **`0.5858`**, **$B_{+\theta_b}$: `0.5667`** (tilts away from stretching), **$B_{-\theta_b}$: `0.6004`** (tilts toward stretching). |
| **E. Non-Abelian Holonomy** | How irreversible is $B_{-\theta}\circ B_{+\theta}$? | Loop error $\|B_{-\theta}B_{+\theta}u - u\|_2 / \|u\|_2 \propto \theta^{1.840}$ (signature of non-commuting local axis curvature). |

## Reproduction

```bash
python3 code/protocolith_plate07_creative_atlas.py      # the protocol (~39 s)
python3 code/visualpack_plate07_creative_atlas.py       # the figure + the pack charts (EN)
python3 code/animator_plate07_creative_atlas.py         # 3 GIF animations + the 3-D renders
```

## The visual suite (all drawn from the pinned protocol only)

![the adaptive brake taming the Taylor–Green peak](graphics/animations/adaptive-brake.gif)

*27 weak kicks, fired only while dΩ/dt > 0: the peak enstrophy 3.076 → 2.959 (−3.78%).*

| artifact | what it shows |
|---|---|
| `animations/bandpass-les_en.gif` | the band k > k_c sweeping the spectrum; the chronic 120-step ledger building |
| `animations/tg-taming_en.gif` | the four Taylor–Green arms growing, the kick markers at t = 3 |
| `animations/holonomy-rescaling_en.gif` | θ^1.840 and Reλ^(−0.085) building in log–log |
| `renders/render-tg-taming.png` | the four TG arms in 3-D with their measured peaks |
| `renders/render-alignment-triad.png` | the ê₁ê₂ê₃ triad with the mean \|cos(ω̂, êᵢ)\| of the three arms |
| `pack-creative-atlas_enA.png` | the plate at a glance (A · B · C · E) |
| `pack-creative-atlas_enB.png` | the five-experiment ledger |

The RU twin lives at [`Phases/RU/P34/`](../../RU/P34/README_ru.md): the same
pinned protocol byte-identical (`p34d_creative_atlas.json`), the full RU
study text (`34_creative_atlas_ru.md`), the RU-labelled figure/packs/animations,
and the formatted DOCX/PDF.

## SHA-256 Checksums
- `results/creative-atlas-p34en.protocol.json` — `b5a36ef36cacae23612cbbcfb113fd1bf63f613bf3c5ed4955ffc422cfeb1837`
- `graphics/plate07_creative_atlas_summary.png` — `198a8bb2d5d8b5202ebd82e40dd2be8803eeccafe67611084790c97b42296d77`
- `graphics/plate07_creative_atlas_summary.svg` — `2fa9001d818bb48f81b0fcb65ef0f5117298d34d970cb142eb3820cc600e128c`
