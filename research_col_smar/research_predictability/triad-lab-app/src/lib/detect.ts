/**
 * triad_lab console -- "snapshot -> triad".
 *
 * Input: a 2D field of relative vorticity zeta (from a reanalysis or a
 * model). A photograph of clouds without velocity fields does not
 * qualify: it yields neither vortex centers nor circulations.
 *
 * The algorithm is transparent and learning-free: Gaussian smoothing ->
 * local extrema of |zeta| -> non-maximum suppression -> the three
 * strongest -> subcell parabolic refinement -> circulation as the integral
 * of the RAW zeta over the inscribed disk of each center.
 *
 * The synthetic snapshot (Gaussian vorticity spots with integral Gamma
 * each) is the harness for the pipeline, not physics.
 */

import { TriadState, type Breathing } from "./state.ts";
import { DECLARED_SEED, makeGaussian } from "./rng.ts";

export type Snapshot = {
  zeta: Float64Array;
  rows: number;
  cols: number;
  dx: number;
  dy: number;
  levelHpa: number | null;
};

export function makeSnapshot(
  zeta: Float64Array,
  rows: number,
  cols: number,
  dx = 1,
  dy = dx,
  levelHpa: number | null = null,
): Snapshot {
  return { zeta, rows, cols, dx, dy, levelHpa };
}

/** zeta = dv/dx - du/dy on the [row, col] grid (second-order central differences). */
export function vorticityFromUV(
  u: Float64Array,
  v: Float64Array,
  rows: number,
  cols: number,
  dx: number,
  dy = dx,
): Float64Array {
  const out = new Float64Array(rows * cols);
  const at = (f: Float64Array, r: number, c: number) =>
    f[Math.min(rows - 1, Math.max(0, r)) * cols + Math.min(cols - 1, Math.max(0, c))]!;
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const dv = (at(v, r, c + 1) - at(v, r, c - 1)) / (2 * dx);
      const du = (at(u, r + 1, c) - at(u, r - 1, c)) / (2 * dy);
      out[r * cols + c] = dv - du;
    }
  }
  return out;
}

/** Synthetic field: zeta = G/(pi s^2) exp(-r^2/s^2) per vortex (integral = G). */
export function syntheticSnapshot(
  xy: Array<[number, number]>,
  gamma: number[],
  opts: { shape?: [number, number]; dx?: number; blob?: number; levelHpa?: number | null } = {},
): Snapshot {
  const [rows, cols] = opts.shape ?? [160, 160];
  const dx = opts.dx ?? 1;
  const blob = (opts.blob ?? 3) * dx;
  const zeta = new Float64Array(rows * cols);
  for (let r = 0; r < rows; r++) {
    const y = r * dx;
    for (let c = 0; c < cols; c++) {
      const x = c * dx;
      let acc = 0;
      for (let k = 0; k < xy.length; k++) {
        const d2 = (x - xy[k]![0]!) ** 2 + (y - xy[k]![1]!) ** 2;
        acc += (gamma[k]! / (Math.PI * blob * blob)) * Math.exp(-d2 / (blob * blob));
      }
      zeta[r * cols + c] = acc;
    }
  }
  return makeSnapshot(zeta, rows, cols, dx, dx, opts.levelHpa ?? null);
}

/** Declared white noise as a fraction of the peak |zeta| (the L17 harness). */
export function addPeakNoise(snap: Snapshot, frac: number, seed = DECLARED_SEED): Snapshot {
  let peak = 0;
  for (let i = 0; i < snap.zeta.length; i++) peak = Math.max(peak, Math.abs(snap.zeta[i]!));
  const gauss = makeGaussian(seed);
  const zeta = Float64Array.from(snap.zeta, (v) => v + frac * peak * gauss());
  return { ...snap, zeta };
}

/** Separable Gaussian smoothing with reflect padding at the borders. */
export function gaussianSmooth(snap: Snapshot, sigmaCells: number): Float64Array {
  if (sigmaCells <= 0) return Float64Array.from(snap.zeta);
  const { rows, cols } = snap;
  const r = Math.max(1, Math.ceil(3 * sigmaCells));
  const w: number[] = [];
  let ws = 0;
  for (let i = -r; i <= r; i++) {
    const v = Math.exp(-0.5 * (i / sigmaCells) ** 2);
    w.push(v);
    ws += v;
  }
  for (let i = 0; i < w.length; i++) w[i]! /= ws;
  const tmp = new Float64Array(rows * cols);
  const out = new Float64Array(rows * cols);
  // horizontal pass
  for (let row = 0; row < rows; row++) {
    for (let col = 0; col < cols; col++) {
      let s = 0;
      for (let k = -r; k <= r; k++) {
        const j = Math.min(cols - 1, Math.max(0, col + k));
        s += w[k + r]! * snap.zeta[row * cols + j]!;
      }
      tmp[row * cols + col] = s;
    }
  }
  // vertical pass
  for (let col = 0; col < cols; col++) {
    for (let row = 0; row < rows; row++) {
      let s = 0;
      for (let k = -r; k <= r; k++) {
        const j = Math.min(rows - 1, Math.max(0, row + k));
        s += w[k + r]! * tmp[j * cols + col]!;
      }
      out[row * cols + col] = s;
    }
  }
  return out;
}

function localMaximaMask(mag: Float64Array, rows: number, cols: number): boolean[] {
  const mask = new Array<boolean>(rows * cols).fill(false);
  for (let r = 1; r < rows - 1; r++) {
    for (let c = 1; c < cols - 1; c++) {
      const v = mag[r * cols + c]!;
      let isMax = true;
      for (let dr = -1; dr <= 1 && isMax; dr++) {
        for (let dc = -1; dc <= 1; dc++) {
          if (!dr && !dc) continue;
          if (mag[(r + dr) * cols + (c + dc)]! > v) {
            isMax = false;
            break;
          }
        }
      }
      mask[r * cols + c] = isMax;
    }
  }
  return mask;
}

/** Parabolic subcell refinement: half-cell max on each axis, clipped. */
function subcell(f: Float64Array, rows: number, cols: number, r: number, c: number): [number, number] {
  const par = (fm: number, f0: number, fp: number) => {
    const d = fm - 2 * f0 + fp;
    if (d === 0) return 0;
    return Math.max(-0.5, Math.min(0.5, 0.5 * (fm - fp) / d));
  };
  const oy =
    r > 0 && r < rows - 1
      ? par(f[(r - 1) * cols + c]!, f[r * cols + c]!, f[(r + 1) * cols + c]!)
      : 0;
  const ox =
    c > 0 && c < cols - 1
      ? par(f[r * cols + c - 1]!, f[r * cols + c]!, f[r * cols + c + 1]!)
      : 0;
  return [r + oy, c + ox];
}

export type DetectionResult = {
  ok: boolean;
  state: TriadState | null;
  reason: string;
  nCandidates: number;
  /** Positions of the accepted centers in data units (x, y). */
  centers: Array<[number, number]> | null;
  /** Integration radius used for the circulations. */
  rInt: number | null;
};

export type DetectOptions = {
  sigmaCells?: number;
  relThresh?: number;
  minSepCells?: number;
  rIntFrac?: number;
};

/**
 * The detector: three strongest extrema of the smoothed |zeta|, subcell
 * refinement, circulation from the raw field over the inscribed disk.
 */
export function detectTriad(snap: Snapshot, opts: DetectOptions = {}): DetectionResult {
  const sigmaCells = opts.sigmaCells ?? 2;
  const relThresh = opts.relThresh ?? 0.2;
  const minSepCells = opts.minSepCells ?? 6;
  const rIntFrac = opts.rIntFrac ?? 0.45;
  const { rows, cols, dx, dy } = snap;
  const smoothed = gaussianSmooth(snap, sigmaCells);
  const mag = new Float64Array(rows * cols);
  let peak = 0;
  for (let i = 0; i < mag.length; i++) {
    mag[i] = Math.abs(smoothed[i]!);
    if (mag[i]! > peak) peak = mag[i]!;
  }
  if (!(peak > 0)) {
    return { ok: false, state: null, reason: "zero field", nCandidates: 0, centers: null, rInt: null };
  }
  const mask = localMaximaMask(mag, rows, cols);
  const cand: Array<{ r: number; c: number; v: number }> = [];
  for (let r = 1; r < rows - 1; r++) {
    for (let c = 1; c < cols - 1; c++) {
      if (mask[r * cols + c] && mag[r * cols + c]! >= relThresh * peak) {
        cand.push({ r, c, v: mag[r * cols + c]! });
      }
    }
  }
  cand.sort((p, q) => q.v - p.v);
  const keep: typeof cand = [];
  for (const p of cand) {
    if (keep.every((k) => Math.hypot(p.r - k.r, p.c - k.c) >= minSepCells)) keep.push(p);
  }
  const nCandidates = keep.length;
  if (keep.length < 3) {
    return {
      ok: false,
      state: null,
      reason: `found ${keep.length} extrema, need 3`,
      nCandidates,
      centers: null,
      rInt: null,
    };
  }
  const top = keep.slice(0, 3);
  const cells = top.map((p) => subcell(mag, rows, cols, p.r, p.c));
  const xy = cells.map(([r, c]) => [c * dx, r * dy] as [number, number]);
  let sep = Infinity;
  for (let i = 0; i < 3; i++) {
    for (let j = i + 1; j < 3; j++) {
      sep = Math.min(sep, Math.hypot(xy[i]![0]! - xy[j]![0]!, xy[i]![1]! - xy[j]![1]!));
    }
  }
  const rInt = rIntFrac * sep;
  const gam = xy.map(([x, y]) => {
    let sum = 0;
    for (let r = 0; r < rows; r++) {
      const yy = r * dy;
      for (let c = 0; c < cols; c++) {
        const xx = c * dx;
        if ((xx - x) ** 2 + (yy - y) ** 2 <= rInt * rInt) sum += snap.zeta[r * cols + c]!;
      }
    }
    return sum * dx * dy;
  });
  const state = new TriadState(xy, gam, snap.levelHpa);
  if (state.isDegenerate) {
    return {
      ok: false,
      state,
      reason: "degenerate (nearly collinear) triad",
      nCandidates,
      centers: xy,
      rInt,
    };
  }
  return { ok: true, state, reason: "", nCandidates, centers: xy, rInt };
}

/**
 * Convenience used by the console panels: run the detector on the synthetic
 * field of the DECLARED triad and return the full diagnostics.
 */
export function detectFromDeclared(
  xy: Array<[number, number]>,
  gamma: number[],
  noiseFrac = 0,
  seed = DECLARED_SEED,
): { snap: Snapshot; result: DetectionResult } {
  const snap = syntheticSnapshot(xy, gamma);
  const noisy = noiseFrac > 0 ? addPeakNoise(snap, noiseFrac, seed) : snap;
  return { snap, result: detectTriad(noisy) };
}

/** Breathing cannot be extracted from a single frame: the honest source marker. */
export function breathingFromSnapshot(): Breathing {
  return { ea: 0, eg: 0, psi: 0, source: "none" };
}
