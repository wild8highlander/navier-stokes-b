/**
 * triad_lab console -- the state object: a triad of point vortices (+ breathing).
 *
 * Units are arbitrary but consistent (in TRX-13: length a, circulation G1).
 * A single snapshot never contains ea, eg, psi: those are properties of the
 * cycle, not of the instant. The honest statuses of the chain follow from
 * this restriction.
 */

import { gaugeAmplitude, lagrangeOmega, solve3 } from "./laws.ts";

/** Where the breathing declaration comes from. */
export type BreathSource = "declared" | "gauge" | "measured" | "none";

/** One point vortex: position (x, y) and circulation. */
export type Vortex = { x: number; y: number; gamma: number };

/**
 * The triad state: three point vortices, optionally a pressure level if
 * the triad is a member of a vertical stack.
 */
export class TriadState {
  readonly xy: [[number, number], [number, number], [number, number]];
  readonly gamma: [number, number, number];
  readonly levelHpa: number | null;

  constructor(
    xy: Array<[number, number]>,
    gamma: number[],
    levelHpa: number | null = null,
  ) {
    if (xy.length !== 3 || gamma.length !== 3) {
      throw new Error("a triad is exactly three vortices");
    }
    this.xy = [xy[0]!, xy[1]!, xy[2]!];
    this.gamma = [gamma[0]!, gamma[1]!, gamma[2]!];
    this.levelHpa = levelHpa;
  }

  static equilateral(a: number, gammas: [number, number, number], phase = 0): TriadState {
    const R = a / Math.sqrt(3);
    const xy = [0, 1, 2].map((k) => {
      const ang = phase + (k * 2 * Math.PI) / 3;
      return [R * Math.cos(ang), R * Math.sin(ang)] as [number, number];
    });
    return new TriadState(xy, gammas);
  }

  /** The three side lengths [d23, d30, d01]. */
  get sides(): [number, number, number] {
    const p = this.xy;
    const d = (u: [number, number], v: [number, number]) => Math.hypot(u[0] - v[0], u[1] - v[1]);
    return [d(p[1]!, p[2]!), d(p[2]!, p[0]!), d(p[0]!, p[1]!)];
  }

  /** Mean side -- the `a` of the Lagrange law. */
  get a(): number {
    const s = this.sides;
    return (s[0]! + s[1]! + s[2]!) / 3;
  }

  /** Departure from equilaterality: (max-min)/mean of the sides. */
  get deficit(): number {
    const s = this.sides;
    return (Math.max(...s) - Math.min(...s)) / this.a;
  }

  /** Total circulation. */
  get gammaTot(): number {
    return this.gamma[0]! + this.gamma[1]! + this.gamma[2]!;
  }

  /** Centroid of the three centers. */
  get centroid(): [number, number] {
    return [
      (this.xy[0]![0]! + this.xy[1]![0]! + this.xy[2]![0]!) / 3,
      (this.xy[0]![1]! + this.xy[1]![1]! + this.xy[2]![1]!) / 3,
    ];
  }

  /** Triangle area (shoelace). */
  get area(): number {
    const p = this.xy;
    return (
      0.5 *
      Math.abs(
        (p[1]![0]! - p[0]![0]!) * (p[2]![1]! - p[0]![1]!) -
          (p[2]![0]! - p[0]![0]!) * (p[1]![1]! - p[0]![1]!),
      )
    );
  }

  /** Nearly collinear or collapsed: area << a^2. The chain refuses those. */
  get isDegenerate(): boolean {
    return this.a <= 0 || this.area < 0.05 * this.a ** 2;
  }

  /** Sign pattern of the circulations: "+++", "++-", "+--", "---". */
  get signPattern(): string {
    const npos = this.gamma.filter((g) => g > 0).length;
    return { 3: "+++", 2: "++-", 1: "+--", 0: "---" }[npos as 0 | 1 | 2 | 3]!;
  }

  /** The Lagrange turnover of this state. */
  get omegaLagrange(): number {
    return lagrangeOmega(this.gammaTot, this.a);
  }

  /** Flat copy of the vortices for the display layer. */
  get vortices(): Vortex[] {
    return [0, 1, 2].map((k) => ({
      x: this.xy[k]![0]!,
      y: this.xy[k]![1]!,
      gamma: this.gamma[k]!,
    }));
  }
}

/**
 * Breathing (pulsation) parameters over a cycle:
 *   ea  -- amplitude of the size breathing a(t) = a0 (1 + ea cos phi)
 *   eg  -- amplitude of the total-circulation breathing
 *   psi -- phase shift of the circulation relative to the size
 * A single snapshot provides neither ea nor eg.
 */
export type Breathing = {
  ea: number;
  eg: number;
  psi: number;
  source: BreathSource;
};

export const NO_BREATHING: Breathing = { ea: 0, eg: 0, psi: 0, source: "none" };

/** Recorded presets of the program, each with its provenance note. */
export const PRESETS = [
  { id: "lemma", name: "Lemma D", ea: 0.37, eg: 0, psi: 0, note: "size breathing only" },
  { id: "u1", name: "Cycle U1", ea: 0.37, eg: 0.52, psi: 0.8, note: "closed cycle moments" },
  { id: "e03", name: "E03 rocking", ea: 0.155, eg: 0.418, psi: 2.04, note: "measured reanalysis series" },
  { id: "trx", name: "TRX-13", ea: 0.2, eg: 1.044, psi: 0.4, note: "circulation changes sign" },
] as const;

/** Admissible breathing: the radius never passes through zero. */
export function breathingIsValid(br: Breathing): boolean {
  return Math.abs(br.ea) < 1;
}

/**
 * Hypothesis G: ea = eps(C), C = (R/ell)^2, where ell is a DECLARED unit of
 * length of the calibration law. Not checked against observations; the
 * chain marks the source "gauge" and the admissibility gate still applies.
 */
export function breathingFromGauge(
  bigR: number,
  ell: number,
  eg = 0,
  psi = 0,
): Breathing {
  const c = (bigR / ell) ** 2;
  return { ea: gaugeAmplitude(c), eg, psi, source: "gauge" };
}

/**
 * "measured": breathing from a series of snapshots (>= 4 points per cycle,
 * period known). Least squares on [1, cos, sin]; psi = theta_g - theta_a.
 */
export function fitBreathing(
  times: number[],
  sides: number[],
  gammaTots: number[],
  period: number,
): Breathing {
  const om = (2 * Math.PI) / period;
  const design = times.map((t) => [1, Math.cos(om * t), Math.sin(om * t)]);
  const ampPhase = (y: number[]) => {
    const [m, c, s] = solve3(design, y);
    return { mid: m, amp: Math.hypot(c, s) / m, phase: Math.atan2(s, c) };
  };
  const side = ampPhase(sides);
  const gam = ampPhase(gammaTots);
  let psi = gam.phase - side.phase;
  psi = ((psi + Math.PI) % (2 * Math.PI)) - Math.PI;
  return { ea: side.amp, eg: gam.amp, psi, source: "measured" };
}

/**
 * Rule, not learning: the regime label serves as the feature scaffold and
 * the baseline for any ML slot. Format:
 * `<sign-pattern>/<shape>/<admissibility>` where shape is equilateral or
 * deformed at the deficit tolerance, and admissibility reports whether a
 * breathing was declared and whether it passes the gate.
 */
export function regimeLabel(state: TriadState, br: Breathing, deficitTol = 0.15): string {
  if (state.isDegenerate) return "degenerate";
  const shape = state.deficit <= deficitTol ? "equilateral" : "deformed";
  const adm =
    br.source === "none"
      ? "breathing-unknown"
      : breathingIsValid(br)
        ? "pulsation-admissible"
        : "pulsation-inadmissible";
  return `${state.signPattern}/${shape}/${adm}`;
}
