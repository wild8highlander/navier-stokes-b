# Application Source Root

The TypeScript / React source of B-Bridge Studio, the interactive web
laboratory of the b-bridge module (Vite + React 18 + three.js; build and run
from `web/source/` with `npm run dev`, `npm run build`, `npm run preview`,
`npm run typecheck`).

- `App.tsx` — the shell: top bar, navigation rail, the Ctrl/Cmd+K command
  palette and the router across the seven views.
- `main.tsx` — the entry point: fonts, KaTeX, the design system, mounting.
- Feature folders: `app/` (state and command palette), `charts/` (SVG
  plotting engine), `content/` (docs and theory texts), `core/` (numeric
  kernel), `data/` (study registry), `i18n/` (EN/RU dictionary),
  `protocols/` (pinned protocol JSONs), `styles/`, `three/` (3D viewer),
  `types/`, `ui/` (controls and markdown renderer), `views/` (the seven
  pages), `workers/` (the DNS solver thread).

The laboratory recomputes everything derivable in the browser and reads every
measured number from the pinned files in `protocols/`.
