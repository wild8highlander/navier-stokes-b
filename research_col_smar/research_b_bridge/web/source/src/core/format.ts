/**
 * format.ts - number formatting shared by the whole laboratory.
 * Every measured value in the interface is rendered through these helpers so
 * that magnitudes, uncertainties and gate verdicts look the same everywhere.
 */

export function fmtNum(v: number, digits = 4): string {
  if (!Number.isFinite(v)) return "\u2014";
  if (v === 0) return "0";
  const abs = Math.abs(v);
  if (abs >= 1e5 || abs < 1e-3) return v.toExponential(2);
  if (abs >= 100) return v.toFixed(Math.min(digits, 2));
  if (abs >= 10) return v.toFixed(Math.min(digits, 3));
  return v.toFixed(digits);
}

export function fmtSci(v: number, digits = 3): string {
  if (!Number.isFinite(v)) return "\u2014";
  return v.toExponential(digits);
}

export function fmtInt(v: number): string {
  if (!Number.isFinite(v)) return "\u2014";
  return Math.round(v).toLocaleString("en-US");
}

export function fmtPct(v: number, digits = 1): string {
  if (!Number.isFinite(v)) return "\u2014";
  return (v * 100).toFixed(digits) + "%";
}

export function fmtSigned(v: number, digits = 3): string {
  if (!Number.isFinite(v)) return "\u2014";
  const s = fmtNum(v, digits);
  return v > 0 ? "+" + s : s;
}

export function fmtTime(seconds: number): string {
  if (!Number.isFinite(seconds) || seconds < 0) return "\u2014";
  if (seconds < 60) return seconds.toFixed(seconds < 10 ? 1 : 0) + " s";
  const m = Math.floor(seconds / 60);
  const s = Math.round(seconds - m * 60);
  return m + " min " + String(s).padStart(2, "0") + " s";
}

export function fmtBytes(v: number): string {
  if (v < 1024) return v + " B";
  if (v < 1024 * 1024) return (v / 1024).toFixed(1) + " KB";
  return (v / 1024 / 1024).toFixed(2) + " MB";
}
