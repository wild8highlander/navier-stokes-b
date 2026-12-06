/**
 * triad_lab console -- the ensemble layer: value (U6), calibration (U7),
 * period recovery (U8).
 *
 * [U6, L26] The value axis V*(alpha) (Murphy 1977 / Richardson 2000), the
 * declared MERA construction: n_cases cases with climate mu ~ U[0;3] and
 * scale sigma ~ U[0.2;0.8]; truth y = mu + sigma eta; members
 * x_ij = mu + alpha sigma xi_ij (at alpha = 1 the ensemble IS calibrated:
 * member spread = truth spread). Event: y >= q, q = 70th percentile of y
 * (declared); forecast p_j = share of members >= q; fire threshold p0 is
 * scanned. Relative value at the declared cost/loss ratio r = C/L = 0.025:
 *   E_sys/L   = r*(VP + FP) + (1 - VP)   over the event/non-event split,
 *   E_clim/L  = min(r, s_bar),  s_bar = P(y >= q)
 *   E_perf/L  = r * s_bar
 *   V(p0)     = (E_clim - E_sys)/(E_clim - E_perf),  V* = max_{p0} V(p0).
 * CRPS uses the closed absorption form on the members. The law: V* has a
 * strict maximum at alpha = 1; CRPS has a strict minimum at alpha = 1.
 * The unaccounted cycle phase (CV^2 from U1) maps to
 * alpha_need = sqrt(1 + CV^2) and loses value: V*(alpha_need) < V*(1).
 *
 * [U7, L27] The phase ensemble: truth drawn from the cycle
 * w_i = w0 W(phi_i), phi_i ~ U[0,2pi); the ensemble members are phases of
 * the SAME cycle -- the cycle is the ensemble, so the Talagrand rank is
 * uniform by construction (checked against the exact discrete-uniform
 * expectation, no binning). Negative control: the phase-blind
 * deterministic forecast w0*<W> is biased (share of truth above it
 * deviates from 0.5 -- right tail).
 *
 * [U8, L28] Period recovery: R^2 scan over a DECLARED grid of periods;
 * the best period by the mean R^2 of the two series (a and Gamma_tot).
 * The negative control is pure noise: R^2 stays at the noise level.
 */

import { DECLARED_SEED, makeGaussian, makeRng } from "./rng.ts";
import { cycleMoments, cycleMomentsQuadrature, instantaneousW } from "./cycle.ts";
import { solve3 } from "./laws.ts";

/* ------------------------------------------------------------------ */
/* U8: harmonic R^2 and the period scan                                */
/* ------------------------------------------------------------------ */

/** R^2 of the harmonic fit y ~ m + b cos(wt) + c sin(wt). */
export function harmonicR2(t: number[], y: number[], period: number): number {
  const om = (2 * Math.PI) / period;
  const design = t.map((ti) => [1, Math.cos(om * ti), Math.sin(om * ti)]);
  const [m, b, c] = solve3(design, y);
  let ssRes = 0;
  let ssTot = 0;
  const mean = y.reduce((s, v) => s + v, 0) / y.length;
  for (let i = 0; i < y.length; i++) {
    const pred = m + b * Math.cos(om * t[i]!) + c * Math.sin(om * t[i]!);
    ssRes += (y[i]! - pred) ** 2;
    ssTot += (y[i]! - mean) ** 2;
  }
  return ssTot > 0 ? 1 - ssRes / ssTot : 0;
}

export type PeriodScan = { P: number; r2: number };

/** R^2 scan over the DECLARED grid; best period by the mean R^2 of two series. */
export function periodScan(
  t: number[],
  a: number[],
  gammaTot: number[],
  grid: number[],
): PeriodScan {
  let best: PeriodScan | null = null;
  for (const P of grid) {
    const r2 = 0.5 * harmonicR2(t, a, P) + 0.5 * harmonicR2(t, gammaTot, P);
    if (best === null || r2 > best.r2) best = { P, r2 };
  }
  return best!;
}

/* ------------------------------------------------------------------ */
/* U6: the value axis V*(alpha)                                        */
/* ------------------------------------------------------------------ */

export type ValueCurve = {
  alpha: number[];
  vStar: number[];
  crps: number[];
  q: number;
  sBar: number;
};

export function valueCurve(
  alphaGrid: number[],
  opts: { nCases?: number; nMembers?: number; seed?: number; costLossRatio?: number } = {},
): ValueCurve {
  const nCases = opts.nCases ?? 400;
  const nMembers = opts.nMembers ?? 32;
  const seed = opts.seed ?? DECLARED_SEED;
  const r = opts.costLossRatio ?? 0.025;
  const rng = makeRng(seed);
  const gauss = makeGaussian(seed ^ 0x9e3779b9);
  const mu = Array.from({ length: nCases }, () => 3 * rng());
  const sg = Array.from({ length: nCases }, () => 0.2 + 0.6 * rng());
  const y = mu.map((m, i) => m + sg[i]! * gauss());
  const sorted = [...y].sort((p, q) => p - q);
  const q70 = sorted[Math.floor(0.7 * (nCases - 1))]!;
  const sBar = y.filter((v) => v >= q70).length / nCases;
  const p0Grid = Array.from({ length: 400 }, (_, i) => 0.005 + (i * (0.95 - 0.005)) / 399);
  const vStar: number[] = [];
  const crps: number[] = [];
  for (const al of alphaGrid) {
    const x = y.map((_, i) =>
      Array.from({ length: nMembers }, () => mu[i]! + al * sg[i]! * gauss()),
    );
    const prob = x.map((members) => members.filter((v) => v >= q70).length / nMembers);
    let vBest = -Infinity;
    for (const p0 of p0Grid) {
      let vpHit = 0;
      let fpHit = 0;
      let nEvent = 0;
      let nNon = 0;
      for (let i = 0; i < nCases; i++) {
        const fire = prob[i]! >= p0;
        if (y[i]! >= q70) {
          nEvent++;
          if (fire) vpHit++;
        } else {
          nNon++;
          if (fire) fpHit++;
        }
      }
      const vp = vpHit / Math.max(nEvent, 1);
      const fp = fpHit / Math.max(nNon, 1);
      const eSys = sBar * (r * vp + (1 - vp)) + (1 - sBar) * r * fp;
      const eClim = Math.min(r, sBar);
      const ePerf = r * sBar;
      const v = (eClim - eSys) / (eClim - ePerf);
      if (v > vBest) vBest = v;
    }
    vStar.push(vBest);
    // CRPS: closed absorption form on the members against the truth
    let acc = 0;
    for (let i = 0; i < nCases; i++) {
      const members = x[i]!;
      let t1 = 0;
      for (const v of members) t1 += Math.abs(v - y[i]!);
      t1 /= nMembers;
      let t2 = 0;
      for (let p = 0; p < nMembers; p++) {
        for (let s = 0; s < nMembers; s++) t2 += Math.abs(members[p]! - members[s]!);
      }
      t2 /= 2 * nMembers * nMembers;
      acc += t1 - t2;
    }
    crps.push(acc / nCases);
  }
  return { alpha: [...alphaGrid], vStar, crps, q: q70, sBar };
}

/** The coupling of the unaccounted phase to the value axis: alpha_need = sqrt(1 + CV^2). */
export function alphaNeedFromCv2(cv2: number): number {
  return Math.sqrt(1 + cv2);
}

/* ------------------------------------------------------------------ */
/* U7: the phase ensemble and the Talagrand ranks                      */
/* ------------------------------------------------------------------ */

export type PhaseEnsemble = {
  /** Mean rank of the truth among the members (each in [0, 1]). */
  ranks: Float64Array;
  /** chi2 per degree of freedom against the exact discrete-uniform expectation. */
  chi2PerK: number;
  /** Observed counts per integer rank. */
  obs: number[];
  /** Share of truth above the phase-blind deterministic forecast w0*<W>. */
  detAbove: number;
  /** The deterministic forecast itself. */
  detForecast: number;
};

/**
 * The cycle IS the ensemble: truth and members are phases of the same
 * W(phi). The rank histogram must be uniform; the deterministic
 * phase-blind forecast is the negative control.
 */
export function phaseEnsembleTalagrand(
  ea: number,
  eg: number,
  psi: number,
  w0 = 1,
  opts: { nCases?: number; nMembers?: number; seed?: number } = {},
): PhaseEnsemble {
  const nCases = opts.nCases ?? 2000;
  const nMembers = opts.nMembers ?? 32;
  const seed = opts.seed ?? DECLARED_SEED;
  const rng = makeRng(seed);
  const ranks = new Float64Array(nCases);
  const kInt = new Int32Array(nCases);
  for (let i = 0; i < nCases; i++) {
    const phiT = 2 * Math.PI * rng();
    const wT = w0 * instantaneousW(phiT, ea, eg, psi);
    let below = 0;
    for (let m = 0; m < nMembers; m++) {
      const phiM = 2 * Math.PI * rng();
      if (w0 * instantaneousW(phiM, ea, eg, psi) < wT) below++;
    }
    ranks[i] = below / nMembers;
    kInt[i] = below;
  }
  const obs = new Array<number>(nMembers + 1).fill(0);
  for (let i = 0; i < nCases; i++) obs[kInt[i]!]++;
  const exp = nCases / (nMembers + 1);
  let chi2 = 0;
  for (let k = 0; k <= nMembers; k++) chi2 += (obs[k]! - exp) ** 2 / exp;
  chi2 /= nMembers; // k = M degrees of freedom
  const meanW = w0 * cycleMoments(ea, eg, psi).mean;
  let above = 0;
  for (let i = 0; i < nCases; i++) {
    const phiT = 2 * Math.PI * rng();
    if (w0 * instantaneousW(phiT, ea, eg, psi) > meanW) above++;
  }
  return {
    ranks,
    chi2PerK: chi2,
    obs,
    detAbove: above / nCases,
    detForecast: meanW,
  };
}

/* ------------------------------------------------------------------ */
/* The U6 coupling: unaccounted phase -> value loss                    */
/* ------------------------------------------------------------------ */

export type PhaseValueCoupling = {
  cv2: number;
  alphaNeed: number;
  vNeed: number;
  vAt1: number;
  valueLoss: number;
};

/**
 * The chain "breathing -> dispersion -> value": the unaccounted phase of
 * the cycle (ea, eg, psi) behaves as an ensemble at alpha_need =
 * sqrt(1 + CV^2); the value V*(alpha_need) interpolated on the declared
 * axis is strictly below V*(1) -- the value lost by ignoring the phase.
 */
export function phaseValueCoupling(
  ea: number,
  eg: number,
  psi: number,
  alphaGrid: number[],
  seed?: number,
): PhaseValueCoupling {
  const cv2 = cycleMoments(ea, eg, psi).cv2;
  const aNeed = alphaNeedFromCv2(cv2);
  const vc = valueCurve(alphaGrid, { seed });
  const at = (x: number) => vc.vStar[vc.alpha.indexOf(x)]!;
  const lo = Math.max(...alphaGrid.filter((x) => x <= aNeed));
  const hi = Math.min(...alphaGrid.filter((x) => x >= aNeed));
  const vNeed =
    at(lo) + ((at(hi) - at(lo)) * (aNeed - lo)) / (hi - lo);
  const v1 = at(1);
  return { cv2, alphaNeed: aNeed, vNeed, vAt1: v1, valueLoss: 1 - vNeed / v1 };
}

/** The quadrature min/max of W for the Popoviciu-style honesty notes. */
export function cycleSpreadQuadrature(ea: number, eg: number, psi: number, n = 1 << 14) {
  return cycleMomentsQuadrature(ea, eg, psi, n);
}
