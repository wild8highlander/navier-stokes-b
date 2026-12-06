/**
 * triad_lab console -- the snapshot -> rotation chain.
 *
 *   w0     = Gamma_tot / (2 pi a^2)                    [TRX-13, E3]
 *   K      = (1-ea^2)^(-3/2) (1 - eg ea cos psi)       [lemma D + Gamma breathing]
 *   J      = 3 (sigma_a/a)^2                           [P7 M7, 2nd order]
 *   w_eff  = w0 * K * (1 + J)
 *   w_b    = w_eff * cos(theta_b)                      [the universal b-protocol]
 *
 * Two assumptions that must never be hidden:
 *  (1) the snapshot contains a(t_snapshot) while the law speaks about a0
 *      (the cycle mean). If the cycle phase is unknown the honest answer is
 *      the INTERVAL omegaEffRange, not a number;
 *  (2) ea, eg, psi cannot be extracted from a single frame: they are
 *      properties of the cycle, and the chain refuses to invent them.
 *
 * The b-protocol brakes every downstream RATE by cos(theta_b); the raw
 * (unbraked) chain is always computed alongside so the price of the
 * protocol is visible, not asserted.
 */

import { COS_THETA_B } from "./constants.ts";
import { InadmissibleError, kUnified, omegaJensenRel } from "./laws.ts";
import { breathingIsValid, type Breathing, type BreathSource } from "./state.ts";

export type ChainStatus = "OK" | "INADMISSIBLE" | "NO_BREATHING";

export type ChainResult = {
  status: ChainStatus;
  /** Lagrange turnover of the snapshot triad. */
  omega0: number;
  /** Unified breathing correction; null when the chain does not close. */
  K: number | null;
  /** Relative Jensen bias of the snapshot noise. */
  J: number;
  /** Cycle-mean turnover w0*K*(1+J); null when refused. */
  omegaEff: number | null;
  /** Turnover under the b-protocol: omegaEff * cos(theta_b); null when refused. */
  omegaB: number | null;
  /** Rule-based regime label of the state (sign pattern / shape / admissibility). */
  regime: string;
  reason: string;
  source: BreathSource;
};

/**
 * The chain itself. It refuses to close in two honest cases: no breathing
 * declared (a single frame cannot contain ea and eg), and inadmissible
 * breathing whose radius passes through zero (|ea| >= 1).
 */
export function evaluate(
  gammaTot: number,
  a: number,
  br: Breathing,
  sigmaARel: number,
  options: { stateSignPattern?: string; stateDeficit?: number; stateDegenerate?: boolean } = {},
): ChainResult {
  const omega0 = gammaTot / (2 * Math.PI * a * a);
  const J = omegaJensenRel(sigmaARel);
  const regime =
    options.stateSignPattern && options.stateDeficit !== undefined
      ? `${options.stateSignPattern}/${
          options.stateDegenerate ? "degenerate" : options.stateDeficit <= 0.15 ? "equilateral" : "deformed"
        }/${admissibilityTag(br)}`
      : `?/?/${admissibilityTag(br)}`;
  if (br.source === "none") {
    return {
      status: "NO_BREATHING",
      omega0,
      K: null,
      J,
      omegaEff: null,
      omegaB: null,
      regime,
      reason:
        "Breathing is not declared. A single frame carries no ea and eg: a series, a gauge hypothesis or a declaration is required.",
      source: br.source,
    };
  }
  if (!breathingIsValid(br)) {
    return {
      status: "INADMISSIBLE",
      omega0,
      K: null,
      J,
      omegaEff: null,
      omegaB: null,
      regime,
      reason: `|ea|=${Math.abs(br.ea).toPrecision(4)} >= 1: the radius passes through zero, the correction is not defined.`,
      source: br.source,
    };
  }
  const K = kUnified(br.ea, br.eg, br.psi);
  const omegaEff = omega0 * K * (1 + J);
  return {
    status: "OK",
    omega0,
    K,
    J,
    omegaEff,
    omegaB: omegaEff * COS_THETA_B,
    regime,
    reason: "",
    source: br.source,
  };
}

/** The admissibility part of the regime label: what the breathing source allows. */
function admissibilityTag(br: Breathing): string {
  return br.source === "none" ? "breathing-unknown" : breathingIsValid(br) ? "pulsation-admissible" : "pulsation-inadmissible";
}

export type OmegaRange = {
  min: number;
  max: number;
  /** True when the denominator 1+eg cos(phi-psi) approaches zero: the snapshot could land on Gamma_tot ~ 0. */
  illConditioned: boolean;
};

/**
 * The honest interval of w_eff over the cycle when the snapshot phase is
 * UNKNOWN. With a_s = a0(1+ea cos phi) and G_s = G0(1+eg cos(phi-psi)):
 * `w_eff(phi) = G_s (1+ea cos phi)^2 / (2 pi a_s^2 (1+eg cos(phi-psi))) * K`.
 * illConditioned is set when the denominator comes within `guard` of zero
 * (for eg >= 1 the snapshot could land on Gamma_tot ~ 0).
 */
export function omegaEffRange(
  gammaTot: number,
  a: number,
  br: Breathing,
  nPhase = 3600,
  guard = 0.05,
): OmegaRange {
  if (!breathingIsValid(br)) {
    throw new InadmissibleError("ea is outside the admissible domain");
  }
  const K = kUnified(br.ea, br.eg, br.psi);
  let min = Infinity;
  let max = -Infinity;
  let ill = false;
  for (let i = 0; i < nPhase; i++) {
    const phi = (2 * Math.PI * i) / nPhase;
    const den = 1 + br.eg * Math.cos(phi - br.psi);
    if (Math.abs(den) < guard) {
      ill = true;
      continue;
    }
    const w =
      (gammaTot * (1 + br.ea * Math.cos(phi)) ** 2) / (2 * Math.PI * a * a * den) * K;
    if (w < min) min = w;
    if (w > max) max = w;
  }
  return { min, max, illConditioned: ill };
}
