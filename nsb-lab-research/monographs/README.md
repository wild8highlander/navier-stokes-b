<!-- nsb-brand:v1 -->
<p align="center">
  <img src="../../assets/brand/header_research.svg" alt="research laboratory waveform" width="100%"/>
</p>

# 📚 `monographs/` — the b-volume research monographs (RU · EN · PDF · DOCX)

Four complete documents, **one shared verified content tree**: the full
theory of the b-charge — derivations, all twelve experiments, the
limitations-turned-into-checks chapter, the Kolmogorov bridge to real water
and the master table of numbers.

| Language | PDF | DOCX |
|---|---|---|
| 🇷🇺 **Russian** | [`Монография_Поправка_б_и_объём_вихря_RU.pdf`](RU/Монография_Поправка_б_и_объём_вихря_RU.pdf) | [`Монография_Поправка_б_и_объём_вихря_RU.docx`](RU/Монография_Поправка_б_и_объём_вихря_RU.docx) |
| 🇬🇧 **English** | [`Monograph_b_correction_and_vortex_volume_EN.pdf`](EN/Monograph_b_correction_and_vortex_volume_EN.pdf) | [`Monograph_b_correction_and_vortex_volume_EN.docx`](EN/Monograph_b_correction_and_vortex_volume_EN.docx) |

---

## What is inside (13 chapters + 2 appendices)

| § | Chapter (RU / EN) | Highlights |
|---|---|---|
| 1 | Introduction | the hypothesis → an operational theory; the headline numbers |
| 2 | Exact mathematics of the correction | Rodrigues, Leray, and the **exact flux identity** with the +sin θ_b sign |
| 3 | The b-charge | B = ∫\|n_b·ω\|dV, Q_b = θ_b·B, the monitor and its rigorous bound |
| 4 | Elementary b-volume | V₁ = 4π+2√3 ≈ 16.02 = 6.46% of the box; projected tube volume |
| 5 | The merging algebra | additivity, annihilation, the L¹/L² orientation pair, SO(3) composition |
| 6 | The numerical laboratory | pseudo-spectral RK4 + Leray + 2/3; determinism; the Julia mirror |
| 7 | The base series | experiments T–F with verdicts |
| 8 | The extended battery H/I/J/K | cross channels, convergence ladder, anchors, **Hou–Luo dynamics** |
| 9 | The monitor in the lab audit | v2.2.0 patches, self-test values, the i-factor trap |
| 10 | The bridge to real water | tea, pipe, Draupner, Katrina; three vorticity anchors |
| 11 | Limitations → checks | every limitation of v1 turned into a verification |
| 12 | Discussion | superfluid circulation-quantization analogy; four testable predictions |
| 13 | Conclusions | six numbered conclusions |
| A–B | Appendices | reproducibility commands; the master table of all numbers |

**Specs**: A4, dark scholarly cover, clickable TOC, 13 figures, 11 tables,
~30 pages (PDF); the DOCX is generated from the *same* content blocks with
Word-native heading styles (refresh the TOC field on first open), tables and
embedded figures.

## Key numbers (identical in all four files)

```text
b  = 0.06238119412102824        θ_b = 3.5765°
V₁ = 4π + 2√3 ≈ 16.02  (6.4626% of the box)
B(Taylor–Green) = 118.638640    monitor = 0.999688
exact identity regression:  R² = 1.00000000  (5 states)
2-D dynamic monitor: 1.2301157 (theory) = 1.230116 (measured, 6 digits)
Hou–Luo: dipole keeps 28.78% of B, co-rotating pair 62.96%
12/12 experiments PASS · seed 20260103 · Python + Julia
```

## Rebuild

The monographs are **pinned artifacts**; the generator script
(`generate_monograph.py` — ReportLab body + html2poster cover + python-docx,
driven by `mono_<lang>_*.py` content modules) was removed with the legacy
copies on 2026-12-07 and is preserved in the repository history (tag
`legacy-copies-2026-12-07`, commit a947d49). Restoring it **from the data**
(the `summary*.json` ledger + the constants registry) is item 13 of the
December-2026 review; until then the pinned PDF/DOCX above are the
authoritative copies. The numeric layer they quote is re-verifiable by:

```bash
python3 research/b_volume_experiment.py --lang en --outdir /tmp/out_en   # base T-F
python3 research/b_volume_extension.py  --lang en --outdir /tmp/out_ext  # H/I/J/K + S_sign
python3 research/b_volume_check.jl                                      # Julia mirror
```
