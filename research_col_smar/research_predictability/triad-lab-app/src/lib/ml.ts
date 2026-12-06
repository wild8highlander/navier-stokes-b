/**
 * triad_lab console -- the ML slot. Physics is the baseline; ML learns
 * only the RESIDUAL.
 *
 * Honesty rules (in the spirit of the parent registry):
 *  * every dataset carries provenance ("synthetic" | "real"); metrics on
 *    synthetic data are marked SYNTHETIC -- a wiring check, not a skill;
 *  * the residual model is a closed-form ridge regression on standardized
 *    features with an intercept (ResidualRidge);
 *  * gate L11 injects a KNOWN linear residual and demands the model
 *    returns it: RMSE drop >= 90% on the holdout. Skill is NOT claimed.
 */

import { evaluate } from "./chain.ts";
import { solveLinearSystem } from "./laws.ts";
import { type Breathing, type TriadState } from "./state.ts";

export const FEATURE_NAMES = [
  "ln_a",
  "gamma_tot",
  "deficit",
  "ea",
  "eg",
  "cos_psi",
  "sin_psi",
  "ln_K",
  "ln_abs_omega_eff",
  "valid",
] as const;

/** Feature scaffold of the chain for one state. */
export function features(state: TriadState, br: Breathing, sigmaARel = 0): number[] {
  const r = evaluate(state.gammaTot, state.a, br, sigmaARel);
  const ok = r.status === "OK";
  return [
    Math.log(state.a),
    state.gammaTot,
    state.deficit,
    br.ea,
    br.eg,
    Math.cos(br.psi),
    Math.sin(br.psi),
    ok && r.K !== null ? Math.log(r.K) : 0,
    ok && r.omegaEff !== null ? Math.log(Math.abs(r.omegaEff)) : 0,
    ok ? 1 : 0,
  ];
}

export type Dataset = {
  X: number[][];
  yTrue: number[];
  yPhys: number[];
  provenance: "synthetic" | "real";
};

export function datasetTag(ds: Dataset): string {
  return ds.provenance === "synthetic" ? "SYNTHETIC (wiring check, not skill)" : "real";
}

/** Baseline: the triad rotation angle over the horizon = w_eff * horizon. */
export function physicsRotation(
  state: TriadState,
  br: Breathing,
  horizon: number,
  sigmaARel = 0,
): number | null {
  const r = evaluate(state.gammaTot, state.a, br, sigmaARel);
  return r.omegaEff === null ? null : r.omegaEff * horizon;
}

/** Ridge regression of the residual y_true - y_phys on standardized X + intercept. */
export class ResidualRidge {
  private alpha: number;
  private mu: number[] = [];
  private sd: number[] = [];
  private w: number[] = [];

  constructor(alpha = 1e-6) {
    this.alpha = alpha;
  }

  fit(ds: Dataset): this {
    const n = ds.X.length;
    const p = ds.X[0]!.length;
    this.mu = new Array<number>(p).fill(0);
    this.sd = new Array<number>(p).fill(0);
    for (let j = 0; j < p; j++) {
      let s = 0;
      for (let i = 0; i < n; i++) s += ds.X[i]![j]!;
      this.mu[j] = s / n;
      let v = 0;
      for (let i = 0; i < n; i++) v += (ds.X[i]![j]! - this.mu[j]!) ** 2;
      this.sd[j] = Math.sqrt(v / n) || 1;
    }
    const m = p + 1;
    const A: number[][] = Array.from({ length: m }, () => new Array<number>(m).fill(0));
    const b = new Array<number>(m).fill(0);
    for (let i = 0; i < n; i++) {
      const z = [...ds.X[i]!.map((v, j) => (v - this.mu[j]!) / this.sd[j]!), 1];
      const res = ds.yTrue[i]! - ds.yPhys[i]!;
      for (let a = 0; a < m; a++) {
        b[a]! += z[a]! * res;
        for (let c = 0; c < m; c++) A[a]![c]! += z[a]! * z[c]!;
      }
    }
    for (let j = 0; j < m; j++) A[j]![j]! += this.alpha;
    this.w = solveLinearSystem(A, b);
    return this;
  }

  predict(X: number[][], yPhys: number[]): number[] {
    return X.map((row, i) => {
      const z = [...row.map((v, j) => (v - this.mu[j]!) / this.sd[j]!), 1];
      let acc = yPhys[i]!;
      for (let j = 0; j < z.length; j++) acc += z[j]! * this.w[j]!;
      return acc;
    });
  }
}

export function rmse(a: number[], b: number[]): number {
  let s = 0;
  for (let i = 0; i < a.length; i++) s += (a[i]! - b[i]!) ** 2;
  return Math.sqrt(s / a.length);
}
