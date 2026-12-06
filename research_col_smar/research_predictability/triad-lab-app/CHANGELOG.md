# Changelog — triad-lab-app

## 3.0.0 — the generation-3 face (the fifteen points of the design review)

The full list of the review points and their implementation lives in
[README.md](README.md#the-fifteen-points-of-the-design-review-and-where-they-live).
Everything below is display-layer work: the physics core (`src/lib/*.ts`), the
77 node:test checks and the 41 declared bands are untouched and still green.

### One visual language
- NEW `design/tokens.json`: the single source of colors, fonts, radii, shadows,
  durations and the type scale for the console AND the Python figures.
- NEW `tools/gen-css-tokens.mjs` (tokens.json → CSS, `npm run tokens`),
  `tools/check-contrast.mjs` (WCAG AA guard), `tools/tokens_to_mpl.py` +
  `tools/MAKE_FIGURES_INTEGRATION.md` (the matplotlib side).
- The favicon and the banner (`public/logo.svg`) re-drawn in the token palette.

### Depth, typography, motion
- Three elevation levels (well / card / card-raised) with 1px inset strokes, a
  subtle surface gradient and soft amber/slate glows.
- `--color-subtle` fixed: 3.54:1 → 5.83:1 on the dark background (and 5.07:1 on
  paper); every text pair now passes WCAG AA, checked in CI by the guard script.
- Fraunces (with the optical-size axis), Source Sans 3 and IBM Plex Mono are
  self-hosted in `public/fonts/` — the Google Fonts dependency is gone.
- `tabular-nums` on every number, a fluid clamp() type scale, 4K/ultrawide root
  steps, motion tokens + View Transitions + spring slider thumbs, all collapsing
  under `prefers-reduced-motion`.

### The interface
- The first screen: a quiet WebGL hero (glass triads, slow drift) + the hero
  digit `b = 0.0623811941…`.
- The chain tape pinned above the panels: snapshot → w₀ → K → w → b → ε → k* →
  Π → t_h with live values, statuses and navigation.
- The master law as interactive MathML (no external KaTeX): term hover links to
  the sliders and explains the contribution.
- The 3D tower: perspective glass layers on the ln p axis tinted by K, vortex
  traces, soft bloom; SVG fallback for reduced motion.
- Plots of the second generation: container-sized, captions ≥ 12 px,
  non-scaling strokes, crosshair with values, 180 ms curve morphing, log-axis
  toggle, export to SVG / PNG ×4 / PDF (fonts embedded, in-house PDF writer).
- The difference lens: the residual panel `Π_b/Π_raw − 1` on Spectrum, the
  honest angle ×N zoom on the rotation diagram, the `b/raw − 1` column in the
  propagation table.
- The HD vorticity field: devicePixelRatio canvases, the OKLab diverging ramp
  from tokens, a colorbar, streamlines of the analytic harness velocity; the
  dynamics panel draws vortex trails and radii ∝ |Γ|.
- Theory-aware sliders: hatched forbidden zones, special-value marks, numeric
  input, value bubble, double-click reset.
- Honest states: status glyphs (shape + color), ghost overlays with the frozen
  boundary curve and the reason of the refusal.
- The gate battery as a 41-cell mosaic (L/B/E groups), lit cell by cell, stamped
  PASS 30 · FAIL 0 · SKIP 8 · INFO 2, each cell expands into value + band.
- Speed: the battery runs in a Web Worker (chunked main-thread fallback).
- Paper theme, print CSS (tabs as article pages), URL state (params, tab,
  theme, toggles), poster mode, the ⌘K command palette, `role="tablist"` tabs
  with arrow keys and hash routing.

### Fixed
- The detector panel's center/circulation error pairing (the nearest-center
  permutation now compares against the right truth index).
- The old Plot's fixed 560×260 viewBox that shrank 9 px captions to 5.8 px on
  phones; the FieldCanvas blur on Retina.

## 2.0.0
- The full rewrite of the core: every law of the Python program has an exact
  TypeScript counterpart, every closed form is recomputed from its own symbols,
  the 41-gate battery runs live in the browser.

## 1.1.0
- The first de-anonymized build with the b-correction integrated.
