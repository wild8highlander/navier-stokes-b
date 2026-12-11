# 🗃️ `web/data/` — the exported data bundle

[⬆ parent README](../README.md) · [web README →](../README.md) · [the exporter →](../../engine/bb_export.py)

The single data source of the web laboratory. **Never hand-typed** — rebuilt
by the exporter from the pinned protocols:

```bash
cd ../../engine && python3 bb_cli.py export
```

| File | Role |
|---|---|
| `bundle.json` | the full export: meta, constants, 18 studies with gates, 90 claims, 26 glossary terms, 32 figure paths (EN + RU) |
| `bundle.js` | the same bundle as `window.__BB_BUNDLE__ = { … }` — the `file://` fallback for browsers that block JSON `fetch()` on local files |

The application reads `bundle.js` first (works everywhere), `bundle.json`
second. Any change to `data/*.json` upstream requires a re-export, otherwise
the laboratory shows the previous state — and the Provenance view will flag
the stale SHA-256 against `../MANIFEST.sha256`.
