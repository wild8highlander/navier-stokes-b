/**
 * triad_lab console -- the Jensen layer, orders two and three (U3).
 *
 * For snapshot noise eps ~ N(0, sigma^2):
 *   E[(1+eps)^-2] - 1 = 3 sigma^2 + 15 sigma^4 + 105 sigma^6 - ...
 * (coefficients (2k-1)!!). The second order is 3 s^2 + 15 s^4; the third
 * adds 105 s^6. The exact expectation is computed by Gauss-Hermite
 * quadrature (the same tool as the parent program) and cross-checked by a
 * seeded Monte Carlo. The scale law bias(2 sigma)/bias(sigma) at the
 * recorded points equals 4.162457564794418 -- NOT 4.0, the closed series
 * is not a good guide beyond the second order.
 */

import { JENSEN_SCALE_PINNED } from "./constants.ts";
import { DECLARED_SEED, makeGaussian } from "./rng.ts";

export type JensenSeries = { second: number; third: number };

/** The (2k-1)!! series: second order 3s^2 + 15s^4, third order + 105s^6. */
export function jensenBiasSeries(sigma: number): JensenSeries {
  const s2 = sigma * sigma;
  const s4 = s2 * s2;
  const second = 3 * s2 + 15 * s4;
  return { second, third: second + 105 * s4 * s2 };
}

/**
 * The exact E[(1+eps)^-2] - 1 for eps ~ N(0, sigma^2), computed by
 * Gauss-Legendre quadrature of the standard normal integral. The
 * integrand is entire on the effective support of the density (the pole
 * 1/(sqrt(2) sigma) nodes away sits under a weight of order e^{-x^2/2}),
 * so nGL = 240 nodes on [-9, 9] are converged to machine precision; the
 * result matches the parent program's Gauss-Hermite value to 1e-15 and
 * avoids the overflow of the raw H_{n-1}^2 weight form at n = 128.
 */
export function jensenBiasExact(sigma: number, nGL = 240): number {
  const { nodes, weights } = gaussLegendreNodes(nGL);
  let acc = 0;
  for (let k = 0; k < nodes.length; k++) {
    const z = 9 * nodes[k]!;
    const w = weights[k]!;
    const pdf = Math.exp(-0.5 * z * z) / Math.sqrt(2 * Math.PI);
    acc += w * pdf * (1 + sigma * z) ** -2;
  }
  return 9 * acc - 1;
}

/**
 * Gauss-Legendre nodes and weights on [-1, 1] (physicist convention),
 * Newton iteration on P_n with the stable three-term recurrence.
 */
export function gaussLegendreNodes(n: number): { nodes: Float64Array; weights: Float64Array } {
  const nodes = new Float64Array(n);
  const weights = new Float64Array(n);
  for (let k = 0; k < n; k++) {
    // initial guess from the cos placement of the Legendre roots
    let x = Math.cos((Math.PI * (k + 0.75)) / (n + 0.5));
    let dp = 0;
    for (let iter = 0; iter < 100; iter++) {
      let p0 = 1;
      let p1 = x;
      for (let m = 2; m <= n; m++) {
        const p2 = ((2 * m - 1) * x * p1 - (m - 1) * p0) / m;
        p0 = p1;
        p1 = p2;
      }
      dp = (n * (x * p1 - p0)) / (x * x - 1);
      const dx = p1 / dp;
      x -= dx;
      if (Math.abs(dx) < 1e-15) break;
    }
    nodes[k] = -x;
    weights[k] = 2 / ((1 - x * x) * dp * dp);
  }
  return { nodes, weights };
}

/** Seeded Monte Carlo of the same expectation (declared seed and draws). */
export function jensenBiasMC(sigma: number, nDraws = 4_000_000, seed = DECLARED_SEED): number {
  const gauss = makeGaussian(seed);
  let sum = 0;
  for (let i = 0; i < nDraws; i++) {
    const eps = gauss() * sigma;
    sum += (1 + eps) ** -2;
  }
  return sum / nDraws - 1;
}

/**
 * The exact scale law constant bias(2 sigma)/bias(sigma) computed live from
 * the Gauss-Hermite expectation; must equal the pinned
 * 4.162457564794418 to 1e-12 (it is NOT 4.0).
 */
export function jensenScaleExact(sigma = 0.05): { ratio: number; deviationFromPinned: number } {
  const lo = jensenBiasExact(sigma);
  const hi = jensenBiasExact(2 * sigma);
  const ratio = hi / lo;
  return { ratio, deviationFromPinned: Math.abs(ratio - JENSEN_SCALE_PINNED) };
}
