# Vite Public Directory

The static assets of the web app source (`web/source`) that Vite copies
verbatim into the built application (`dist/`) at build time:

- `figures/` — the figure sets served to the app: the English set plus the
  `ru/` Russian twins.
- `MANIFEST.sha256` — the pinned SHA-256 manifest of the served file tree
  (226 entries, from the repo-root `README.md` and `Makefile` down to the
  protocol JSONs and figures); the Provenance view recomputes the digests in
  the browser and checks the served files against it.

Nothing here is processed by the bundler; file names stay as-is.
