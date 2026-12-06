/**
 * triad_lab console -- the triad -> barrier bridge (U4) and the horizon (U5).
 *
 * [U4, L24] Identifying the triad rotation with the K41 turnover at the
 * triad scale k_a = 2 pi / a gives
 *   eps  = w_eff^3 / (C_K^(3/2) k_a^2)          (the cascade injection)
 *   k*   = (sqrt(C_K) eps^(1/3) / nu_eff)^(3/4)  (the viscous barrier)
 *        = w_eff^(3/4) nu_eff^(-3/4) k_a^(-1/2)  (closed form; C_K DROPS OUT)
 * The Kolmogorov-constant cancellation is exact: the barrier recovered from
 * the triad does not depend on C_K. nu_eff is a DECLARED unit (a hypothesis,
 * like ell in the gauge law); the algebra of the bridge is exact, the
 * physical identification is provisional.
 *
 * [U5, L25] The chain closes into the horizon:
 *   gamma(k) = sqrt(C_K) eps^(1/3) k^(2/3)          (the K41 eddy turnover)
 *   Pi(k)    = t_h(k) gamma(k) = 3 k^(2/3)(k*^(1/3) - k^(1/3))
 *   t_h(k0)  = int_{k0}^{k*} dk / gamma(k)
 *            = (3/sqrt(C_K)) eps^(-1/3) (k*^(1/3) - k0^(1/3))   (P6 2.4)
 * The numeric integral (2.3) is the independent check of the closed form.
 */

import { C_K, COS_THETA_B } from "./constants.ts";

export type Barrier = {
  /** Triad scale k_a = 2 pi / a. */
  kA: number;
  /** Cascade injection eps. */
  eps: number;
  /** Viscous barrier, closed form (C_K cancelled). */
  kstar: number;
  /** Viscous barrier, direct form (sqrt(C_K) eps^(1/3) / nu)^(3/4). */
  kstarDirect: number;
};

/** The U4 bridge from a turnover to the viscous barrier. */
export function triadToBarrier(wEff: number, a: number, nuEff: number, cK = C_K): Barrier {
  if (!(wEff > 0 && a > 0 && nuEff > 0)) {
    throw new Error("w_eff, a and nu must be positive");
  }
  const kA = (2 * Math.PI) / a;
  const eps = wEff ** 3 / (cK ** 1.5 * kA * kA);
  const kstar = wEff ** 0.75 * nuEff ** -0.75 * kA ** -0.5;
  const kstarDirect = (Math.sqrt(cK) * eps ** (1 / 3) / nuEff) ** 0.75;
  return { kA, eps, kstar, kstarDirect };
}

/**
 * The same bridge carried through the b-protocol: evaluated at the
 * b-corrected turnover w_b = w * cos(theta_b). Consequently
 * eps_b = eps cos^3(theta_b) and k*_b = k* cos^(3/4)(theta_b), and the
 * Kolmogorov-constant cancellation survives: k*_b still equals its direct
 * form to machine zero.
 */
export function triadToBarrierB(wEff: number, a: number, nuEff: number, cK = C_K): Barrier {
  return triadToBarrier(wEff * COS_THETA_B, a, nuEff, cK);
}

export type HorizonChain = {
  k: Float64Array;
  gamma: Float64Array;
  pi: Float64Array;
  tH: Float64Array;
};

/**
 * The U5 chain Pi(k) -> t_h(k) on its own grid of scales. t_h uses the
 * closed form P6 (2.4); gamma and Pi are the K41 pair. Beyond the barrier
 * both are cut to zero.
 */
export function piHorizonChain(k: number[], kstar: number, eps: number, cK = C_K): HorizonChain {
  const n = k.length;
  const gamma = new Float64Array(n);
  const pi = new Float64Array(n);
  const tH = new Float64Array(n);
  const pref = (3 / Math.sqrt(cK)) * eps ** (-1 / 3);
  for (let i = 0; i < n; i++) {
    const ki = k[i]!;
    gamma[i] = Math.sqrt(cK) * eps ** (1 / 3) * ki ** (2 / 3);
    pi[i] = 3 * ki ** (2 / 3) * (kstar ** (1 / 3) - ki ** (1 / 3));
    tH[i] = ki <= kstar ? pref * (kstar ** (1 / 3) - ki ** (1 / 3)) : 0;
  }
  return { k: Float64Array.from(k), gamma, pi, tH };
}

/** Peak of the Pi spectrum: at k = (8/27) k* the height is (4/9) k*. */
export function piPeak(kstar: number): { k: number; pi: number } {
  const k = (8 / 27) * kstar;
  return { k, pi: (4 / 9) * kstar };
}

/** Leith-Kraichnan horizon in the closed form (2.4); zero at or beyond k*. */
export function horizon(k0: number, kstar: number, eps: number, cK = C_K): number {
  if (k0 >= kstar || eps <= 0) return 0;
  return (3 / Math.sqrt(cK)) * eps ** (-1 / 3) * (kstar ** (1 / 3) - k0 ** (1 / 3));
}

/**
 * The numeric integral (2.3): t_h = int_{k0}^{k*} dk / gamma(k), the
 * trapezoid on n nodes. Independent check of the closed form (band 1e-6).
 */
export function horizonNumeric(k0: number, kstar: number, eps: number, cK = C_K, n = 8000): number {
  const gammaAt = (k: number) => Math.sqrt(cK) * eps ** (1 / 3) * k ** (2 / 3);
  const h = (kstar - k0) / n;
  let acc = 0.5 * (1 / gammaAt(k0) + 1 / gammaAt(kstar));
  for (let i = 1; i < n; i++) {
    acc += 1 / gammaAt(k0 + i * h);
  }
  return acc * h;
}

/**
 * The horizon under the b-protocol: recomputed at (eps_b, k*_b), NOT
 * rescaled by a single factor -- t_h(k0) mixes both quantities, and
 * honesty means recomputation, not a shortcut.
 */
export function horizonB(k0: number, kstar: number, eps: number, cK = C_K): number {
  return horizon(k0, kstar * COS_THETA_B ** 0.75, eps * COS_THETA_B ** 3, cK);
}
