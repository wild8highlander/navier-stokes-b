# `src/figures/` — Generated Figures of the Full Paper

> **Navigation:** [`src`](../README.md) › **`figures`**

The 19 illustrative figures referenced by [`main/main.tex`](../main/main.tex)
(and its byte-identical twin `main_v2.tex`). They are generated, not scanned:
every plotted number comes from the canonical constant chain
(`b = 1/(4π+2√3)`, `θ_b = arcsin b`, `γ_step = −ln cos θ_b ≈ 1.9495e−3`
per cycle, the recalibrated Selberg closure `Z_full/Z_leading ≈ 1.3516`).

## Regenerate

```bash
cd src/figures && python3 make_figures.py   # writes the 19 PNGs in place
```

The historical numerical results (133.15 / 24.25 / 38.05 / 89.60) are kept
with their configuration label (`N = 24`, under-resolved) exactly as the
text states them.

---

Navigation: [repository root](../../../README.md) · [src](../README.md) · [papers/correction-b](../../papers/correction-b/README.md)
