# 🖼️ `web/figures/` — the figures served to the laboratory

[⬆ parent README](../README.md) · [web README →](../README.md) · [module assets →](../../assets/)

The 20 study figures (PNG + SVG, English labels) that the web laboratory's
Gallery view serves. They are **copies** of the module set in
[`../../assets/`](../../assets/) — regenerated together by the figure layer
(`bb export` / `make figures`); edit nothing here by hand.

| What | Count | Origin |
|---|---|---|
| fig1–fig20 (PNG + SVG) | 40 files | `assets/fig*.png/svg` (EN set) |
| regeneration | — | `python3 code/make_figures.py` (pure function of `data/*.json`) |

The Russian-labelled twins live in [`../../assets/ru/`](../../assets/ru/) and
are served by the lab when the RU language is active.
