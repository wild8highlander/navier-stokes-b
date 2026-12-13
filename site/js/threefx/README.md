# `site/js/threefx/` — the rendering layer

| File | Content |
|---|---|
| `stage.js` | a reusable stage: renderer, camera, orbit controls, a three-point studio rig, a procedurally generated environment map, soft shadows, the auto-framing helper and the scientific palettes |
| `postfx.js` | the post-processing chain: a bright pass with a soft knee, a separable Gaussian blur at two levels and a composite that applies the bloom, the ACES tone map, the vignette, the film grain and the linear-to-sRGB conversion |

The composer is written from scratch: the repository vendors only
`three.module.js` and `OrbitControls.js`, so no addon of the Three.js
distribution is used.

The scene is rendered into a linear HDR target with multisampling; the
tone mapping and the colour conversion happen once, in the composite
shader.

---

Navigation: [site root](../../README.md) · [JavaScript](../README.md) · [physics](../physics/README.md)
