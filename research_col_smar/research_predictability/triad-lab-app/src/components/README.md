# React components

The UI layer of the console.

- `lab-app.tsx` — the shell: hero, chain tape, accessible tabs, command palette, URL state
- `console.ts`, `ui-context.tsx` — the shared console state; theme/colorblind/poster/focus context
- `hero-scene.tsx`, `triad-tower.tsx` — the quiet WebGL hero and the 3D tower of glass triads (SVG fallback)
- `formula.tsx` — the master law as interactive MathML
- `plot2.tsx`, `fieldhd.tsx`, `charts.tsx` — the plot panel (crosshair, log-axis toggle), the HD vorticity field, and the thin re-export shim
- `lab-slider.tsx`, `state-chip.tsx`, `gate-mosaic.tsx`, `chain-tape.tsx`, `command-palette.tsx` — sliders with forbidden zones, honest states as glyphs, the 41-cell gate mosaic, the live chain tape

The nine panels: `chain-panel.tsx`, `cycle-panel.tsx`, `b-panel.tsx`,
`spectrum-panel.tsx`, `dynamics-panel.tsx`, `detector-panel.tsx`,
`stack-panel.tsx`, `gates-panel.tsx`, `docs-panel.tsx`.
