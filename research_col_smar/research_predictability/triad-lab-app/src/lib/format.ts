/**
 * triad_lab console -- the display-layer number formats.
 *
 * The console shows numbers, not decoration: fixed precision in the
 * comfortable range, exponential at the extremes, and a full-precision
 * form (17 significant digits) when a value is compared against pinned
 * digits.
 */

export function fmt(n: number | null | undefined, digits = 4): string {
  if (n === null || n === undefined || !Number.isFinite(n)) return "—";
  const abs = Math.abs(n);
  if (abs !== 0 && (abs < 1e-3 || abs >= 1e3)) return n.toExponential(2);
  return n.toPrecision(digits);
}

export function fmtSci(n: number | null | undefined, digits = 2): string {
  if (n === null || n === undefined || !Number.isFinite(n)) return "—";
  return n.toExponential(digits);
}

export function fmtPct(n: number | null | undefined, digits = 2): string {
  if (n === null || n === undefined || !Number.isFinite(n)) return "—";
  return `${(n * 100).toFixed(digits)}%`;
}

export function fmtFull(n: number | null | undefined): string {
  if (n === null || n === undefined || !Number.isFinite(n)) return "—";
  return n.toPrecision(17);
}
