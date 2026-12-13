# `site/assets/` — the published media

A **copy** of the repository-level `assets/` folder, and it is a copy on
purpose: GitHub Pages publishes the `site/` folder alone, so a figure
referenced from `assets/` in the repository root would never load on the
website. Everything the site shows is therefore served from here.

| Folder | Content | Source |
|---|---|---|
| `figures/` | the eleven academic figures at 300 dpi | [`assets/figures/`](../assets/figures/README.md) |
| `charts/` | the publication-grade charts | [`assets/charts/`](../assets/charts/README.md) |
| `animations/` | the eight physics GIFs, rendered by the repository's own solvers | [`assets/animations/`](../assets/animations/README.md) |
| `brand/` | the SVG brand marks and the animated headers | [`assets/brand/`](../assets/brand/README.md) |
| `social-preview.png` | the Open Graph preview image | [`assets/social-preview.png`](../assets/README.md) |

The copies are byte-identical to their sources; when the figures change,
copy them over again and re-pin the manifest with `make manifest`.

---

Navigation: [site root](../README.md) · [repository assets](../assets/README.md)
