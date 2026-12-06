/**
 * triad_lab console -- the vertical stack of triads over pressure levels.
 *
 * ASSUMPTION (provisional, not the author's claim): "triangles rising
 * upward" are triads on several pressure levels. Parameters between
 * levels interpolate linearly in ln p. The vertical coupling is ONLY what
 * the chain itself yields:
 *   * twist   tau = d w_eff / d ln p -- the difference of the rotation
 *     rates of neighbouring levels (the column slope grows at this rate);
 *   * tilt    the centroid offset between neighbouring levels.
 *
 * The "smoothness" of the profile is operationalized by the
 * resolution-invariant slope kappa = max |d ln K / d ln p| (L19):
 * max |Delta ln K| mechanically decreases as the grid densifies and
 * cannot distinguish a smooth profile from a ramp, the slope can.
 */

import { evaluate, type ChainResult } from "./chain.ts";
import { InadmissibleError } from "./laws.ts";
import { TriadState, type Breathing } from "./state.ts";

export type StackLevel = {
  state: TriadState;
  breathing: Breathing;
};

export type StackRow = {
  fromHpa: number;
  toHpa: number;
  /** tau = d w_eff / d ln p between the levels; null when either refuses. */
  twistDwDlnP: number | null;
  tiltX: number;
  tiltY: number;
  tiltLen: number;
};

function permutations3(): number[][] {
  return [
    [0, 1, 2],
    [0, 2, 1],
    [1, 0, 2],
    [1, 2, 0],
    [2, 0, 1],
    [2, 1, 0],
  ];
}

/** Re-index the vortices of `st` under `ref`: minimal displacement with matching signs. */
function matchTo(ref: TriadState, st: TriadState): TriadState {
  let best: number[] | null = null;
  let bestCost = Infinity;
  for (const perm of permutations3()) {
    let signsOk = true;
    for (let i = 0; i < 3; i++) {
      if (Math.sign(st.gamma[perm[i]!]!) !== Math.sign(ref.gamma[i]!)) {
        signsOk = false;
        break;
      }
    }
    if (!signsOk) continue;
    let cost = 0;
    for (let i = 0; i < 3; i++) {
      cost += (st.xy[perm[i]!]![0]! - ref.xy[i]![0]!) ** 2 + (st.xy[perm[i]!]![1]! - ref.xy[i]![1]!) ** 2;
    }
    if (cost < bestCost) {
      bestCost = cost;
      best = perm;
    }
  }
  if (best === null) {
    throw new Error("cannot match vortices between levels: circulation signs differ");
  }
  return new TriadState(
    best.map((k) => st.xy[k]!) as Array<[number, number]>,
    best.map((k) => st.gamma[k]!),
    st.levelHpa,
  );
}

export class VerticalStack {
  readonly levels: StackLevel[];
  readonly p: number[];
  readonly lnp: number[];

  constructor(levels: StackLevel[]) {
    if (levels.length < 2) throw new Error("a stack requires >= 2 levels");
    const sorted = [...levels].sort((a, b) => {
      const pa = a.state.levelHpa ?? NaN;
      const pb = b.state.levelHpa ?? NaN;
      return pb - pa; // bottom (high p) -> top (low p)
    });
    const ref = sorted[0]!.state;
    this.levels = [sorted[0]!, ...sorted.slice(1).map((l) => ({ state: matchTo(ref, l.state), breathing: l.breathing }))];
    this.p = this.levels.map((l) => l.state.levelHpa!);
    this.lnp = this.p.map((p) => Math.log(p));
  }

  /** Interpolated level at p (linear in ln p over xy, gamma, breathing). */
  at(pHpa: number): StackLevel {
    const x = Math.log(pHpa);
    const order = this.lnp.map((v, i) => [v, i] as const).sort((a, b) => a[0] - b[0]);
    const xs = order.map(([v]) => v);
    const lerp = (values: number[]): number => {
      const ys = order.map(([, i]) => values[i]!);
      if (x <= xs[0]!) return ys[0]!;
      if (x >= xs[xs.length - 1]!) return ys[ys.length - 1]!;
      for (let i = 0; i < xs.length - 1; i++) {
        if (x >= xs[i]! && x <= xs[i + 1]!) {
          const f = (x - xs[i]!) / (xs[i + 1]! - xs[i]!);
          return ys[i]! + f * (ys[i + 1]! - ys[i]!);
        }
      }
      return ys[0]!;
    };
    const xy = [0, 1, 2].map(
      (k) =>
        [
          lerp(this.levels.map((l) => l.state.xy[k]![0]!)),
          lerp(this.levels.map((l) => l.state.xy[k]![1]!)),
        ] as [number, number],
    );
    const gamma = [0, 1, 2].map((k) => lerp(this.levels.map((l) => l.state.gamma[k]!)));
    const ea = lerp(this.levels.map((l) => l.breathing.ea));
    const eg = lerp(this.levels.map((l) => l.breathing.eg));
    const psi = lerp(this.levels.map((l) => l.breathing.psi));
    const sources = new Set(this.levels.map((l) => l.breathing.source));
    const source = sources.size === 1 ? this.levels[0]!.breathing.source : "declared";
    return { state: new TriadState(xy, gamma, pHpa), breathing: { ea, eg, psi, source } };
  }

  /** A fine grid of n interpolated levels from the bottom up. */
  fine(n = 64): StackLevel[] {
    const lo = Math.min(...this.lnp);
    const hi = Math.max(...this.lnp);
    const out: StackLevel[] = [];
    for (let i = 0; i < n; i++) {
      const x = hi + (i * (lo - hi)) / (n - 1);
      out.push(this.at(Math.exp(x)));
    }
    return out;
  }

  /** The chain on every recorded level. */
  chain(sigmaARel = 0): ChainResult[] {
    return this.levels.map((l) =>
      evaluate(l.state.gammaTot, l.state.a, l.breathing, sigmaARel, {
        stateSignPattern: l.state.signPattern,
        stateDeficit: l.state.deficit,
        stateDegenerate: l.state.isDegenerate,
      }),
    );
  }

  /** Twist and tilt between the recorded neighbouring levels. */
  twistAndTilt(sigmaARel = 0): StackRow[] {
    const rows: StackRow[] = [];
    const res = this.chain(sigmaARel);
    for (let i = 0; i < this.levels.length - 1; i++) {
      const a = this.levels[i]!;
      const b = this.levels[i + 1]!;
      const ra = res[i]!;
      const rb = res[i + 1]!;
      const dln = this.lnp[i + 1]! - this.lnp[i]!; // < 0 going up
      const tau =
        ra.omegaEff !== null && rb.omegaEff !== null ? (rb.omegaEff - ra.omegaEff) / dln : null;
      const cx = b.state.centroid[0]! - a.state.centroid[0]!;
      const cy = b.state.centroid[1]! - a.state.centroid[1]!;
      rows.push({
        fromHpa: this.p[i]!,
        toHpa: this.p[i + 1]!,
        twistDwDlnP: tau,
        tiltX: cx,
        tiltY: cy,
        tiltLen: Math.hypot(cx, cy),
      });
    }
    return rows;
  }

  /** max |Delta ln K| and max |Delta ln w_eff| on a fine grid (L10). */
  smoothness(n = 64): { ok: boolean; maxDlnK?: number; maxDlnW?: number; reason?: string } {
    const lv = this.fine(n);
    const lnK: number[] = [];
    const lnW: number[] = [];
    for (const l of lv) {
      const r = evaluate(l.state.gammaTot, l.state.a, l.breathing, 0);
      if (r.status !== "OK" || r.K === null || r.omegaEff === null) {
        return { ok: false, reason: `${r.status} at p=${l.state.levelHpa?.toFixed(0)} hPa` };
      }
      lnK.push(Math.log(r.K));
      lnW.push(Math.log(Math.abs(r.omegaEff)));
    }
    let maxDlnK = 0;
    let maxDlnW = 0;
    for (let i = 0; i < lnK.length - 1; i++) {
      maxDlnK = Math.max(maxDlnK, Math.abs(lnK[i + 1]! - lnK[i]!));
      maxDlnW = Math.max(maxDlnW, Math.abs(lnW[i + 1]! - lnW[i]!));
    }
    return { ok: true, maxDlnK, maxDlnW };
  }

  /**
   * kappa = max |d ln K / d ln p| on n interpolated levels (L19): the
   * resolution-invariant smoothness metric. Requires admissibility at all
   * levels.
   */
  kSlopeMax(n = 128): number {
    const lv = this.fine(n);
    const lnK: number[] = [];
    const lnp: number[] = [];
    for (const l of lv) {
      const r = evaluate(l.state.gammaTot, l.state.a, l.breathing, 0);
      if (r.status !== "OK" || r.K === null || r.K <= 0) {
        throw new InadmissibleError(
          `K is not defined at p=${l.state.levelHpa?.toFixed(0)} hPa (${r.status})`,
        );
      }
      lnK.push(Math.log(r.K));
      lnp.push(Math.log(l.state.levelHpa!));
    }
    let max = 0;
    for (let i = 0; i < lnK.length - 1; i++) {
      max = Math.max(max, Math.abs(lnK[i + 1]! - lnK[i]!) / Math.abs(lnp[i + 1]! - lnp[i]!));
    }
    return max;
  }
}

/** The L10/L19 demo stack: 850/500/250 hPa with declared breathing per level. */
export function demoStack(eaTop = 0.4, jump = false): VerticalStack {
  const tri = (a: number, tilt: [number, number]) => {
    const h = (a * Math.sqrt(3)) / 2;
    return [
      [-a / 2 + tilt[0], 0 + tilt[1]] as [number, number],
      [a / 2 + tilt[0], 0 + tilt[1]] as [number, number],
      [0 + tilt[0], h + tilt[1]] as [number, number],
    ];
  };
  const spec: Array<{
    p: number;
    a: number;
    tilt: [number, number];
    gs: [number, number, number];
    ea: number;
    eg: number;
  }> = [
    { p: 850, a: 1.0, tilt: [0, 0], gs: [1, 1, -0.6], ea: 0.3, eg: 0.2 },
    { p: 500, a: 1.15, tilt: [0.15, 0.1], gs: [1.1, 1.1, -0.7], ea: jump ? 0.9 : 0.35, eg: 0.3 },
    { p: 250, a: 1.3, tilt: [0.35, 0.25], gs: [1.2, 1.2, -0.8], ea: eaTop, eg: 0.4 },
  ];
  const withLevels = spec.map((s) => ({
    state: new TriadState(tri(s.a, s.tilt), [...s.gs], s.p),
    breathing: { ea: s.ea, eg: s.eg, psi: 0.3, source: "declared" as const },
  }));
  return new VerticalStack(withLevels);
}
