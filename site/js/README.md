# `site/js/` — the application

A dependency-free ES-module application. No framework, no bundler, no
network requests: the site runs from a static file server or straight from
the file system.

| File | Purpose |
|---|---|
| `main.js` | the shell: hash router, navigation, theme, language, search index, scroll progress |
| `i18n.js` | the EN/RU dictionary and the language switcher |
| `util.js` | DOM builders, number formatting, clipboard, toast |
| `ui.js` | shared components: tiles, tables, accordions, panels, sliders, figures, lightbox |
| `charts.js` | the canvas chart engine: line, area, bar, stacked bar, log axes, HiDPI, theme-aware |
| `console.js` | the global laboratory console: the parameters shared by every interactive section, stored in the browser |
| `megamenu.js` | the grouped navigation panel: every section of the programme with a one-line description |
| `data/` | the content modules (see below) |
| `sections/` | one module per route (see below) |
| `physics/` | the mathematics that runs in the browser: the FFT, the spectral solvers, the proof figures, the dimensionless analysis (see below) |
| `threefx/` | the rendering layer: the reusable stage and the post-processing chain (see below) |

## Routes

`#/overview` · `#/constant` · `#/derivation` · `#/programs` · `#/labs` ·
`#/verification` · `#/bkm` · `#/spectrum` · `#/lab3d` · `#/shapes` ·
`#/flows` · `#/atlas` · `#/live` · `#/figures` · `#/architecture` ·
`#/manifest` · `#/papers` · `#/reproduce` · `#/timeline` · `#/glossary` ·
`#/slides` · `#/license`

Shortcuts: `Ctrl`/`⌘`+`K` opens the search, `M` the mega menu, `C` the
laboratory console, `P` the presentation mode.

Each section module exports `render(container)` and may return a cleanup
function; the router calls it before the next route is mounted, so the 3D
laboratory releases its renderer and its animation frame correctly.

---

Navigation: [site root](../README.md) · [CSS](../css/README.md) · [data](./data/README.md) · [sections](./sections/README.md) · [physics](./physics/README.md) · [threefx](./threefx/README.md)
