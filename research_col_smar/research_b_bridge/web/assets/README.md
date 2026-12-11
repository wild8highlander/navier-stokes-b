# 📦 `web/assets/` — the built front-end bundle

[⬆ parent README](../README.md) · [web README →](../README.md) · [source →](../source/)

The **prebuilt** Vite + React 18 bundle the shell (`../index.html`) loads.
Content-hashed filenames — do not rename, the shell references them exactly.

| File(s) | Role |
|---|---|
| `index-*.js` | the application chunk (data-driven, EN/RU) |
| `index-*.css` | the design system |
| `react-*.js` | the React 18 vendor chunk |
| `three-*.js` | three.js — the 3D volumetric laboratory |
| `katex-*.js` + `katex-*.css` | the formula renderer |
| `dns.worker-*.js` | the DNS web worker (the in-browser solver) |
| `KaTeX_*.{woff,woff2,ttf}` | the self-hosted KaTeX fonts (~200 files, no CDN) |
| `app.js`, `charts.js`, `styles.css` | the **legacy v1 front-end** (classic scripts, `window.BBCharts`) — kept for reference, not loaded by the current shell |

Rebuild from source: `cd ../source && npm install && npm run build`
(the new content-hashed chunks replace these files).
