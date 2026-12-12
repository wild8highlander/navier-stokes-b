# Build and audit tools

- `gen-css-tokens.mjs` — compiles `design/tokens.json` into `src/css-tokens.generated.css` (`npm run tokens`)
- `check-contrast.mjs` — the WCAG AA guard: keeps every text pair >= 4.5:1 (`npm run check:contrast`)
- `tokens_to_mpl.py` — bridges `design/tokens.json` into matplotlib for the Python figure pipeline
- `MAKE_FIGURES_INTEGRATION.md` — the three-line patch that wires the external `make_figures.py` to these tokens
