#!/usr/bin/env node
/**
 * Verify the WCAG AA (>= 4.5:1) contrast claims of design/tokens.json
 * (advisor point 2). Exits 1 on any failing text pair, so a palette edit
 * that drops below AA cannot slip into a build.
 */
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const t = JSON.parse(readFileSync(path.join(here, "../design/tokens.json"), "utf8"));

function lum(hex) {
  const h = hex.replace("#", "");
  const [r, g, b] = [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  const f = (c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
  return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
}
function ratio(a, b) {
  const l1 = lum(a);
  const l2 = lum(b);
  const [hi, lo] = l1 > l2 ? [l1, l2] : [l2, l1];
  return (hi + 0.05) / (lo + 0.05);
}

const PAIRS = [
  // [foreground, background(s), label]
  ["fg", ["bg", "surface", "surface2", "raised"], "body text"],
  ["muted", ["bg", "surface", "surface2"], "muted text"],
  ["subtle", ["bg", "surface", "surface2"], "subtle text (was 3.54:1, advisor fix)"],
  ["accentInk", ["accent"], "button text on accent"],
  ["amberInk", ["amber"], "button text on amber"],
  ["amber", ["bg", "surface"], "amber voice on backgrounds"],
  ["raw", ["bg", "surface"], "raw voice on backgrounds"],
  ["pass", ["bg", "surface"], "PASS text"],
  ["fail", ["bg", "surface"], "FAIL text"],
];

let bad = 0;
for (const theme of ["dark", "paper"]) {
  const p = t.palette[theme];
  console.log(`\n[${theme}]`);
  for (const [fgName, bgs, label] of PAIRS) {
    const fg = p[fgName];
    const rs = bgs.map((b) => ratio(fg, p[b]));
    const ok = rs.every((r) => r >= 4.5);
    if (!ok) bad++;
    console.log(
      `  ${ok ? "ok " : "LOW"} ${fgName} on ${bgs.join("/")} -> ${rs.map((r) => r.toFixed(2)).join(" / ")}  (${label})`,
    );
  }
}
console.log(bad === 0 ? "\ncontrast: all pairs >= 4.5:1" : `\ncontrast: ${bad} pair(s) below 4.5:1`);
process.exit(bad === 0 ? 0 : 1);
