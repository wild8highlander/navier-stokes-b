# Application source

- `main.tsx` — SPA bootstrap
- `styles.css` — the lab theme: depth, type scale, motion, themes, print
- `css-tokens.generated.css` — generated from `design/tokens.json` (do not edit by hand)
- `lib/` — the dependency-free core: physics laws, chain, statistics, gates
- `components/` — the React shell, the shared primitives and the nine panels
- `workers/` — Web Workers (the gate battery off the main thread)

After editing `design/tokens.json`, regenerate the CSS with `npm run tokens`.
