#!/usr/bin/env node
/**
 * Generate src/css-tokens.generated.css from design/tokens.json.
 *
 * design/tokens.json is the single visual source of truth (advisor point 1).
 * This script compiles it into the @theme block the console consumes, so the
 * app and tools/tokens_to_mpl.py (matplotlib) draw with one face.
 *
 * Usage: node tools/gen-css-tokens.mjs [--check]
 *   --check  exit 1 if the generated file is stale (CI-style drift guard).
 */
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.join(here, "..");
const tokens = JSON.parse(readFileSync(path.join(root, "design/tokens.json"), "utf8"));
const outPath = path.join(root, "src/css-tokens.generated.css");

const dark = tokens.palette.dark;
const paper = tokens.palette.paper;

const clamp = (s) => `clamp(${s.min}, ${s.preferred}, ${s.max})`;

let css = `/* GENERATED from design/tokens.json by tools/gen-css-tokens.mjs -- do not edit by hand.
   Run \`npm run tokens\` after editing the tokens; tools/check-tokens.mjs fails on drift. */
@theme {
  /* dark palette (default) */
  --color-bg: ${dark.bg};
  --color-surface: ${dark.surface};
  --color-surface-2: ${dark.surface2};
  --color-raised: ${dark.raised};
  --color-fg: ${dark.fg};
  --color-muted: ${dark.muted};
  --color-subtle: ${dark.subtle};
  --color-line: ${dark.line};
  --color-line-strong: ${dark.lineStrong};
  --color-accent: ${dark.accent};
  --color-accent-ink: ${dark.accentInk};
  --color-amber: ${dark.amber};
  --color-amber-ink: ${dark.amberInk};
  --color-raw: ${dark.raw};
  --color-pass: ${dark.pass};
  --color-fail: ${dark.fail};
  --color-info: ${dark.info};

  /* paper palette (consumed through [data-theme="paper"] overrides in styles.css) */
  --paper-bg: ${paper.bg};
  --paper-surface: ${paper.surface};
  --paper-surface-2: ${paper.surface2};
  --paper-raised: ${paper.raised};
  --paper-fg: ${paper.fg};
  --paper-muted: ${paper.muted};
  --paper-subtle: ${paper.subtle};
  --paper-line: ${paper.line};
  --paper-line-strong: ${paper.lineStrong};
  --paper-accent: ${paper.accent};
  --paper-accent-ink: ${paper.accentInk};
  --paper-amber: ${paper.amber};
  --paper-amber-ink: ${paper.amberInk};
  --paper-raw: ${paper.raw};
  --paper-pass: ${paper.pass};
  --paper-fail: ${paper.fail};
  --paper-info: ${paper.info};
  --paper-e1: ${tokens.elevation.paperE1};
  --paper-e2: ${tokens.elevation.paperE2};
  --paper-glow-amber: ${tokens.glow.activeAmber};
  --paper-glow-slate: ${tokens.glow.activeSlate};
  --paper-grad-a: ${paper.gradientSurfaceA};
  --paper-grad-b: ${paper.gradientSurfaceB};

  /* shared semantics */
  --color-raw: ${dark.raw};
  --color-protocol: ${dark.amber};
  --colorblind-raw: ${tokens.colorblind.raw};
  --colorblind-b: ${tokens.colorblind.b};
  --colorblind-pass: ${tokens.colorblind.pass};
  --colorblind-fail: ${tokens.colorblind.fail};

  /* fonts */
  --font-display: "${tokens.fonts.display.family}", ${tokens.fonts.display.fallback};
  --font-sans: "${tokens.fonts.sans.family}", ${tokens.fonts.sans.fallback};
  --font-mono: "${tokens.fonts.mono.family}", ${tokens.fonts.mono.fallback};

  /* radius */
  --radius-sm: ${tokens.radius.sm};
  --radius-md: ${tokens.radius.md};
  --radius-lg: ${tokens.radius.lg};
  --radius-xl: ${tokens.radius.xl};

  /* shadows (dark-theme defaults; paper swaps them in styles.css) */
  --shadow-e1: ${tokens.elevation.e1};
  --shadow-e2: ${tokens.elevation.e2};
  --glow-amber: ${tokens.glow.activeAmber};
  --glow-slate: ${tokens.glow.activeSlate};

  /* fluid type scale */
  --text-xs: ${clamp(tokens.typeScale.xs)};
  --text-sm: ${clamp(tokens.typeScale.sm)};
  --text-base: ${clamp(tokens.typeScale.base)};
  --text-lg: ${clamp(tokens.typeScale.lg)};
  --text-xl: ${clamp(tokens.typeScale.xl)};
  --text-2xl: ${clamp(tokens.typeScale["2xl"])};
  --text-3xl: ${clamp(tokens.typeScale["3xl"])};
  --text-hero: ${clamp(tokens.typeScale.hero)};
  --text-hero-digit: ${clamp(tokens.typeScale.heroDigit)};
}

:root {
  /* motion tokens */
  --dur-fast: ${tokens.motion.durationFast};
  --dur-med: ${tokens.motion.durationMed};
  --dur-slow: ${tokens.motion.durationSlow};
  --ease-out-soft: ${tokens.motion.easeOut};
  --ease-inout: ${tokens.motion.easeInOut};
  --ease-spring: ${tokens.motion.easeSpring};

  /* plot discipline */
  --plot-tick-size: ${tokens.plot.tickFontSize}px;
  --plot-label-size: ${tokens.plot.labelFontSize}px;
  --plot-stroke-floor: ${tokens.plot.strokeFloor};
  --plot-grid-opacity: ${tokens.plot.gridOpacity};

  /* stack visuals */
  --stack-k-low: ${tokens.stack.kTintLow};
  --stack-k-high: ${tokens.stack.kTintHigh};

  /* the subtle surface gradient (advisor point 2: depth instead of flatness) */
  --grad-surface-a: ${dark.gradientSurfaceA};
  --grad-surface-b: ${dark.gradientSurfaceB};
}
`;

if (process.argv.includes("--check")) {
  const existing = readFileSync(outPath, "utf8");
  if (existing !== css) {
    console.error("css-tokens.generated.css is stale; run `npm run tokens`.");
    process.exit(1);
  }
  console.log("tokens: generated CSS is up to date.");
} else {
  writeFileSync(outPath, css);
  console.log(`tokens: wrote ${path.relative(root, outPath)} (${css.length} bytes)`);
}
