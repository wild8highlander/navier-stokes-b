# Design tokens

`tokens.json` is the single visual source of truth of the triad-lab project:
colors, fonts, radii, shadows, durations and the type scale.

Everything that draws resolves from it:

- the console, via `tools/gen-css-tokens.mjs` (which compiles
  `src/css-tokens.generated.css`) and `src/lib/palette.ts` (canvas layers)
- the Python figure pipeline, via `tools/tokens_to_mpl.py`

Edit this file, then run `npm run tokens` to regenerate the CSS; the
generated file must never be edited by hand.
