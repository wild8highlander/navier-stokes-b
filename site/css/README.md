# `site/css/` — the design system

Five hand-written stylesheets, no framework and no build step.

| File | Purpose |
|---|---|
| `tokens.css` | the single source of truth: colour, type, space, radii, motion, layout — dark and light themes |
| `base.css` | reset, typography, accessibility, scrollbars, reduced-motion support |
| `components.css` | the UI kit: topbar, tabs, cards, tiles, badges, tables, panels, sliders, switches, code blocks, lightbox, search dialog |
| `layout.css` | page shells and section composition: hero, program cards, lab cards, the 3D laboratory stage, gallery, tree explorer, footer |
| `extensions.css` | the components of the second wave: the mega menu, the laboratory console, the proof figures, the flows atlas, the code atlas, the repository index, the glossary, the derivation and the presentation deck |

The colour system is driven entirely by CSS custom properties, so the
dark/light switch is a single attribute on `<html>` and every canvas chart
reads its palette back from the same variables.

---

Navigation: [site root](../README.md) · [JavaScript](../js/README.md)
