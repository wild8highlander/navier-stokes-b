# `site/vendor/` — vendored dependencies

The site loads no third-party code from a CDN: everything it needs is served
from the repository itself, so the page works offline and behind a firewall.

| File | Version | Licence |
|---|---|---|
| `three.module.js` | three.js r169 | MIT |
| `OrbitControls.js` | three.js r169 examples | MIT |

Both files are unmodified upstream builds. The bare specifier `three` is
resolved by the import map declared in `index.html`.

---

Navigation: [site root](../README.md) · [JavaScript](../js/README.md)
