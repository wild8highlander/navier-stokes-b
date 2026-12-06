/**
 * The palette resolver: one bridge between design/tokens.json and whatever
 * draws. The CSS layer gets the tokens at build time; canvas layers (the
 * tower, the hero scene, the field, the exports) resolve them here so a
 * palette edit never has to be repeated in drawing code.
 */

import tokens from "@/../design/tokens.json";

export type ThemeName = "slate" | "paper";

type PaletteSet = {
  bg: string;
  surface: string;
  surface2: string;
  raised: string;
  fg: string;
  muted: string;
  subtle: string;
  line: string;
  lineStrong: string;
  accent: string;
  accentInk: string;
  amber: string;
  amberInk: string;
  raw: string;
  pass: string;
  fail: string;
  info: string;
  glowAmber: string;
  glowSlate: string;
};

export const DESIGN_TOKENS = tokens as unknown as DesignTokens;

export type DesignTokens = {
  palette: { dark: PaletteSet; paper: PaletteSet };
  colorblind: { raw: string; b: string; pass: string; fail: string; dashRaw: string; dashB: string };
  plot: { minFontSize: number; tickFontSize: number; labelFontSize: number; strokeFloor: number; gridOpacity: number };
  field: { stops: string[]; domain: [number, number] };
  stack: { levels: number; glassAlpha: number; edgeAlpha: number; traceAlpha: number; bloomStrength: number; kTintLow: string; kTintHigh: string };
  motion: { curveMorphMs: number; towerRpm: number; heroDriftMs: number };
};

const DARK: PaletteSet = tokens.palette.dark;
const PAPER: PaletteSet = tokens.palette.paper;

/** The active palette: paper tokens when the paper theme is set. */
export function paletteOf(theme: ThemeName): PaletteSet {
  return theme === "paper" ? PAPER : DARK;
}

/** The two voices of the theory (advisor: slate = raw, amber = b-protocol). */
export function chainVoices(opts: { theme: ThemeName; colorblind: boolean }): { raw: string; b: string; dashRaw: string; dashB: string } {
  if (opts.colorblind) {
    return {
      raw: tokens.colorblind.raw,
      b: tokens.colorblind.b,
      dashRaw: tokens.colorblind.dashRaw,
      dashB: tokens.colorblind.dashB,
    };
  }
  const p = paletteOf(opts.theme);
  return { raw: p.raw, b: p.amber, dashRaw: "", dashB: "" };
}

/**
 * The diverging vorticity ramp of tokens.field.stops, interpolated in OKLab
 * so lightness moves monotonically (cmocean-balance spirit, advisor point 9).
 */
export function fieldRamp(steps = 256): Uint8ClampedArray {
  const stops = tokens.field.stops.map(hexToRgb);
  const out = new Uint8ClampedArray(steps * 3);
  const okStops = stops.map(rgbToOkLab);
  for (let i = 0; i < steps; i++) {
    const t = (i / (steps - 1)) * (okStops.length - 1);
    const k = Math.min(okStops.length - 2, Math.floor(t));
    const f = t - k;
    const lab: [number, number, number] = [
      okStops[k]![0]! + (okStops[k + 1]![0]! - okStops[k]![0]!) * f,
      okStops[k]![1]! + (okStops[k + 1]![1]! - okStops[k]![1]!) * f,
      okStops[k]![2]! + (okStops[k + 1]![2]! - okStops[k]![2]!) * f,
    ];
    const [r, g, b] = okLabToRgb(lab);
    out[i * 3] = r;
    out[i * 3 + 1] = g;
    out[i * 3 + 2] = b;
  }
  return out;
}

/** Sample the ramp at t in [0, 1] (t = 0.5 is the zero of vorticity). */
export function sampleRamp(ramp: Uint8ClampedArray, t: number): [number, number, number] {
  const n = ramp.length / 3;
  const i = Math.min(n - 1, Math.max(0, Math.round(t * (n - 1))));
  return [ramp[i * 3]!, ramp[i * 3 + 1]!, ramp[i * 3 + 2]!];
}

/* --- color math (compact, dependency-free) ------------------------- */

export function hexToRgb(hex: string): [number, number, number] {
  const h = hex.replace("#", "");
  return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
}

function srgbToLinear(c: number): number {
  return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
}
function linearToSrgb(c: number): number {
  return c <= 0.0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - 0.055;
}

function rgbToOkLab([r, g, b]: [number, number, number]): [number, number, number] {
  const R = srgbToLinear(r / 255);
  const G = srgbToLinear(g / 255);
  const B = srgbToLinear(b / 255);
  const l = Math.cbrt(0.4122214708 * R + 0.5363325363 * G + 0.0514459929 * B);
  const m = Math.cbrt(0.2119034982 * R + 0.6806995451 * G + 0.1073969566 * B);
  const s = Math.cbrt(0.0883024619 * R + 0.2817188376 * G + 0.6299787005 * B);
  return [
    0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s,
    1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s,
    0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s,
  ];
}

function okLabToRgb([L, a, b2]: [number, number, number]): [number, number, number] {
  const l = (L + 0.3963377774 * a + 0.2158037573 * b2) ** 3;
  const m = (L - 0.1055613458 * a - 0.0638541728 * b2) ** 3;
  const s = (L - 0.0894841775 * a - 1.291485548 * b2) ** 3;
  const R = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s;
  const G = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s;
  const B = -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s;
  return [
    Math.round(255 * Math.min(1, Math.max(0, linearToSrgb(R)))),
    Math.round(255 * Math.min(1, Math.max(0, linearToSrgb(G)))),
    Math.round(255 * Math.min(1, Math.max(0, linearToSrgb(B)))),
  ];
}

/** Mix two token colors in sRGB by f (0..1) — used for the K-tint of the tower. */
export function mixHex(a: string, b: string, f: number): string {
  const [r1, g1, b1] = hexToRgb(a);
  const [r2, g2, b2] = hexToRgb(b);
  const r = Math.round(r1 + (r2 - r1) * f);
  const g = Math.round(g1 + (g2 - g1) * f);
  const bl = Math.round(b1 + (b2 - b1) * f);
  return `#${[r, g, bl].map((v) => v.toString(16).padStart(2, "0")).join("")}`;
}
