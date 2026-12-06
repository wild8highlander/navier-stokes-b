/**
 * triad_lab console -- cycle statistics: closed moments, exact range, Popoviciu.
 *
 * [U1, L21] Cycle dispersion of the turnover as a CLOSED FORM through the
 * family of integrals J_n = <(1 + ea cos phi)^(-n)>:
 *   J_0 = (1-ea^2)^(-1/2)                    (H1)
 *   J_1 = (1-ea^2)^(-3/2)                    (lemma D)
 *   J_2 = (1 + ea^2/2)(1-ea^2)^(-5/2)
 *   J_3 = (1 + 3 ea^2/2)(1-ea^2)^(-7/2)
 * with the recursion J_n = J_{n-1} + (ea/(n-1)) dJ_{n-1}/d(ea).
 * <W>  = K (the unified correction, tied to the chain);
 * <W^2> = J_3 + 2 eg cos(psi) C_1 + eg^2 [cos^2(psi) C_2 + sin^2(psi)(J_3 - C_2)],
 *   C_1 = <cos phi / D^4> = (J_2 - J_3)/ea,
 *   C_2 = <cos^2 phi / D^4> = (J_1 - 2 J_2 + J_3)/ea^2,
 *   D = 1 + ea cos phi; odd-in-sin-phi terms vanish by symmetry.
 *
 * [U2, L22] Exact range of W over the cycle: stationary points are the
 * roots of the exact condition
 *   eg sin(phi-psi)(1+ea cos phi) = 2 ea sin phi (1+eg cos(phi-psi)),
 * found by bracketing + bisection to 1e-14 rad. The eg=0 slice has the
 * closed form max/min = ((1+ea)/(1-ea))^2. For eg >= 1 the total
 * circulation changes sign: W is unbounded, the law reports ILL_POSED.
 *
 * [U9, L29] Popoviciu: sigma <= (max-min)/2 for ANY distribution;
 * verified by quadrature over the cycle; the margin is recorded.
 */

import { InadmissibleError } from "./laws.ts";

export type CycleMoments = {
  mean: number;
  meanSq: number;
  variance: number;
  std: number;
  cv2: number;
  j0: number;
  j1: number;
  j2: number;
  j3: number;
};

export type CycleQuadrature = {
  mean: number;
  meanSq: number;
  variance: number;
  std: number;
  min: number;
  max: number;
};

export type CycleRange = {
  status: "OK" | "ILL_POSED";
  min: number | null;
  max: number | null;
  nStations: number;
  ratio: number | null;
  reason: string;
};

/** The J_n family of `<(1 + ea cos phi)^(-n)>` closed forms, |ea| < 1. */
export function jFamily(ea: number): [number, number, number, number] {
  const e = ea;
  if (!(Math.abs(e) < 1)) {
    throw new InadmissibleError(`|ea|=${Math.abs(e).toPrecision(6)} >= 1: the J family is not defined`);
  }
  const s = 1 - e * e;
  return [s ** -0.5, s ** -1.5, (1 + 0.5 * e * e) * s ** -2.5, (1 + 1.5 * e * e) * s ** -3.5];
}

/** Independent quadrature of J_n = <D^-n> by the periodic trapezoid rule. */
export function jQuadrature(ea: number, n: number, nodes = 1 << 14): number {
  let sum = 0;
  for (let i = 0; i < nodes; i++) {
    const phi = (2 * Math.PI * i) / nodes;
    sum += (1 + ea * Math.cos(phi)) ** -n;
  }
  return sum / nodes;
}

/** Instantaneous turnover shape of the cycle: W(phi) = (1+eg cos(phi-psi)) / D^2. */
export function instantaneousW(phi: number, ea: number, eg: number, psi: number): number {
  return (1 + eg * Math.cos(phi - psi)) / (1 + ea * Math.cos(phi)) ** 2;
}

/**
 * Closed-form cycle moments of W (U1): mean (== K), second moment,
 * variance, std and CV^2. All closed; gate L21 compares against the
 * quadrature.
 */
export function cycleMoments(ea: number, eg: number, psi: number): CycleMoments {
  const [j0, j1, j2, j3] = jFamily(ea);
  const mean = j1 * (1 - eg * ea * Math.cos(psi));
  const c1 = Math.abs(ea) > 1e-8 ? (j2 - j3) / ea : 0;
  const c2 = Math.abs(ea) > 1e-8 ? (j1 - 2 * j2 + j3) / (ea * ea) : 0.5;
  const cp = Math.cos(psi);
  const sp = Math.sin(psi);
  const meanSq = j3 + 2 * eg * cp * c1 + eg * eg * (cp * cp * c2 + sp * sp * (j3 - c2));
  const variance = Math.max(meanSq - mean * mean, 0);
  return {
    mean,
    meanSq,
    variance,
    std: Math.sqrt(variance),
    cv2: variance / mean ** 2,
    j0,
    j1,
    j2,
    j3,
  };
}

/** Independent check of U1: phase quadrature of the moments. */
export function cycleMomentsQuadrature(
  ea: number,
  eg: number,
  psi: number,
  n = 1 << 16,
): CycleQuadrature {
  let mean = 0;
  let meanSq = 0;
  let min = Infinity;
  let max = -Infinity;
  for (let i = 0; i < n; i++) {
    const phi = (2 * Math.PI * i) / n;
    const w = instantaneousW(phi, ea, eg, psi);
    mean += w;
    meanSq += w * w;
    if (w < min) min = w;
    if (w > max) max = w;
  }
  mean /= n;
  meanSq /= n;
  const variance = Math.max(meanSq - mean * mean, 0);
  return { mean, meanSq, variance, std: Math.sqrt(variance), min, max };
}

/** The stationarity condition of W: eg sin(phi-psi) D - 2 ea sin(phi) (1+eg cos(phi-psi)). */
function stationValue(phi: number, ea: number, eg: number, psi: number): number {
  return (
    eg * Math.sin(phi - psi) * (1 + ea * Math.cos(phi)) -
    2 * ea * Math.sin(phi) * (1 + eg * Math.cos(phi - psi))
  );
}

/**
 * Exact range of W over one cycle (U2): W is evaluated at the stationary
 * points only -- the exact condition is solved by bisection on a scanning
 * grid (the grid carries the bracketing, never the value). eg >= 1 is the
 * negative case: Gamma_tot(t) changes sign, W is unbounded.
 */
export function cycleRange(ea: number, eg: number, psi: number, nScan = 4096): CycleRange {
  if (!(Math.abs(ea) < 1)) {
    return { status: "ILL_POSED", min: null, max: null, nStations: 0, ratio: null, reason: "ea is outside the admissible domain" };
  }
  if (eg >= 1) {
    return {
      status: "ILL_POSED",
      min: null,
      max: null,
      nStations: 0,
      ratio: null,
      reason: `eg=${eg.toFixed(3)} >= 1: the total circulation changes sign, the turnover over a cycle is unbounded`,
    };
  }
  const roots: number[] = [];
  let prevPhi = 0;
  let fPrev = stationValue(0, ea, eg, psi);
  for (let i = 1; i <= nScan; i++) {
    const phi = (2 * Math.PI * i) / nScan;
    const f = stationValue(phi, ea, eg, psi);
    if (fPrev === 0) roots.push(prevPhi);
    else if (fPrev * f < 0) {
      let lo = prevPhi;
      let hi = phi;
      let flo = fPrev;
      for (let k = 0; k < 60; k++) {
        const mid = 0.5 * (lo + hi);
        const fm = stationValue(mid, ea, eg, psi);
        if (fm === 0) {
          lo = hi = mid;
          break;
        }
        if (flo * fm < 0) {
          hi = mid;
        } else {
          lo = mid;
          flo = fm;
        }
      }
      roots.push(0.5 * (lo + hi));
    }
    prevPhi = phi;
    fPrev = f;
  }
  if (roots.length === 0) {
    return { status: "ILL_POSED", min: null, max: null, nStations: 0, ratio: null, reason: "no stationary points found" };
  }
  const values = roots.map((r) => instantaneousW(r, ea, eg, psi));
  const min = Math.min(...values);
  const max = Math.max(...values);
  // W is periodic: the stationary points are complete, the period ends need no check
  return {
    status: "OK",
    min,
    max,
    nStations: roots.length,
    ratio: min > 0 ? max / min : Infinity,
    reason: "",
  };
}

export type Popoviciu = {
  /** Worst violation of sigma <= (max-min)/2 over the scanned grid (must be 0). */
  worst: number;
  /** Minimal margin (max-min)/(2 sigma); the theorem keeps it >= 1. */
  marginMin: number;
  points: number;
};

/**
 * Popoviciu on the cycle (U9): sigma <= (max-min)/2 for any distribution;
 * checked by quadrature over a declared grid of (ea, eg, psi).
 */
export function popoviciuCheck(): Popoviciu {
  let worst = 0;
  let marginMin = Infinity;
  let points = 0;
  for (let iea = 0; iea < 10; iea++) {
    const ea = 0.05 + (iea * (0.9 - 0.05)) / 9;
    for (const eg of [0, 0.3, 0.7]) {
      for (const psi of [0, 1, 2.5]) {
        const q = cycleMomentsQuadrature(ea, eg, psi);
        const half = (q.max - q.min) / 2;
        worst = Math.max(worst, Math.max(0, q.std - half));
        marginMin = Math.min(marginMin, half / Math.max(q.std, 1e-12));
        points++;
      }
    }
  }
  return { worst, marginMin, points };
}
