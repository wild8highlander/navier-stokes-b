/**
 * skCore.ts - a faithful TypeScript port of the research core.
 *
 * Source of truth:
 *   research_col_smar/research_b_bridge/code/sk_core.py
 *   research_col_smar/research_b_bridge/code/sk_core_kappa.py
 *   research_col_smar/research_b_bridge/code/01_audit_kappa.py
 *
 * The port keeps the conventions of the program exactly:
 *   * kinetic energy spectrum E(k) = C_K eps^(2/3) k^(-5/3),
 *   * eta = (nu^3/eps)^(1/4),
 *   * |Sbar| = sqrt(2 Sbar_ij Sbar_ij),
 *   * eps_sgs = (C_s Delta)^2 <|Sbar|^3>,
 *   * sharp cutoff k_c = pi/Delta.
 */

import { GAMMA_23 } from "./constants";

/**
 * The Gamma function (Lanczos approximation, g = 7, n = 9).
 * TypeScript's standard library does not ship Math.gamma, but the master
 * relation needs Gamma(2/3) and Gamma(5/2) - the exact benchmarks of the
 * program - so the function is provided here.
 */
const LANCZOS = [
  0.99999999999980993, 676.5203681218851, -1259.1392167224028,
  771.32342877765313, -176.61502916214059, 12.507343278686905,
  -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7,
];

export function gammaFn(z: number): number {
  if (z < 0.5) {
    return Math.PI / (Math.sin(Math.PI * z) * gammaFn(1 - z));
  }
  const zz = z - 1;
  let x = LANCZOS[0];
  for (let i = 1; i < LANCZOS.length; i++) {
    x += LANCZOS[i] / (zz + i);
  }
  const t = zz + 7.5;
  return Math.sqrt(2 * Math.PI) * Math.pow(t, zz + 0.5) * Math.exp(-t) * x;
}


/**
 * The Smagorinsky constant implied by the K41 spectrum for a given filter.
 * sharp:   C_s = 1 / (pi (3 C_K/2)^(3/4))
 * gaussian: C_s = (C_K Gamma(2/3) 12^(2/3))^(-3/4)
 * box:     C_s = val^(-3/4) with val = 2 C_K int chi^(1/3) sinc^2(chi/2) dchi
 */
export function lillyCs(ck: number, filterType: "sharp" | "gaussian" | "box" = "sharp"): number {
  if (filterType === "sharp") {
    return 1 / (Math.PI * (1.5 * ck) ** 0.75);
  }
  if (filterType === "gaussian") {
    return (ck * GAMMA_23 * 12 ** (2 / 3)) ** -0.75;
  }
  if (filterType === "box") {
    return boxStrainIntegral(ck) ** -0.75;
  }
  throw new Error(`unknown filter type: ${filterType}`);
}

/**
 * <|Sbar|^2> Delta^(4/3) eps^(-2/3) for the top-hat filter.
 * Same quadrature as sk_core._strain_integral_box (chi up to 200).
 */
export function boxStrainIntegral(ck: number, n = 200000): number {
  let sum = 0;
  const dchi = 200 / (n - 1);
  for (let i = 0; i < n; i++) {
    const chi = 1e-9 + i * dchi;
    const sinc = Math.sin(chi / 2) / (chi / 2);
    sum += chi ** (1 / 3) * sinc * sinc * dchi;
  }
  return 2 * ck * sum;
}

/**
 * The corrected master relation (the hub of the program):
 *   C_s = 1 / (pi (3 C_K/2)^(3/4) sqrt(kappa_S)).
 * kappa_S enters as 1/sqrt(kappa_S) for every filter family because the
 * second-moment integral is filter dependent while the third-moment
 * replacement is not.
 */
export function masterCs(
  ck: number,
  kappaS = 1,
  filterType: "sharp" | "gaussian" | "box" = "sharp",
): number {
  return lillyCs(ck, filterType) / Math.sqrt(kappaS);
}

/** Route A estimate of C_s^2 used by the unified functional (study No.4). */
export function routeACs2(ck: number, kappa: number): number {
  return 1 / (Math.PI ** 2 * (3 * ck / 2) ** 1.5 * kappa);
}

/** Heisenberg closure: C_K implied by the transfer constant alpha. */
export function ckFromAlpha(alpha: number): number {
  return (8 / (9 * alpha)) ** (2 / 3);
}

/** Inverse Heisenberg calibration. */
export function alphaFromCk(ck: number): number {
  return 8 / (9 * ck ** 1.5);
}

/**
 * Closed-form Heisenberg spectrum
 *   E(k) = (alpha^2/4) eps^(1/4) nu^(5/4) chi^-7 [1 + (3 alpha^2/8) chi^-4]^(-4/3).
 */
export function heisenbergSpectrum(
  k: number, eps: number, nu: number, alpha: number,
): number {
  const eta = (nu ** 3 / eps) ** 0.25;
  const chi = k * eta;
  if (chi <= 0) return 0;
  const core = chi ** -7;
  const bracket = 1 + 0.375 * alpha ** 2 * chi ** -4;
  return (alpha ** 2 / 4) * eps ** 0.25 * nu ** 1.25 * core * bracket ** (-4 / 3);
}

/** Pao-type exponent with exact dissipation normalisation. */
export function paoBeta(ck: number): number {
  return (ck * GAMMA_23) ** 1.5;
}

/** Pao-type spectrum with exact dissipation normalisation. */
export function paoSpectrum(k: number, eps: number, nu: number, ck: number): number {
  const eta = (nu ** 3 / eps) ** 0.25;
  const chi = k * eta;
  const power = k > 0 ? k ** (-5 / 3) : 0;
  return ck * eps ** (2 / 3) * power * Math.exp(-paoBeta(ck) * chi ** 2);
}

/** K41 spectrum in the inertial range (no dissipation tail). */
export function k41Spectrum(k: number, eps: number, ck: number): number {
  return k > 0 ? ck * eps ** (2 / 3) * k ** (-5 / 3) : 0;
}

export interface KolmogorovFit {
  ck: number;
  slopeFree: number;
  rms: number;
  band: [number, number];
}

/**
 * Fit E(k) = C_K eps^(2/3) k^(-5/3) on [k_lo, k_hi].
 * The slope is forced to -5/3 for C_K; the free slope is reported separately.
 */
export function fitKolmogorovConstant(
  k: ArrayLike<number>,
  energy: ArrayLike<number>,
  kLo: number,
  kHi: number,
  eps?: number,
): KolmogorovFit {
  const scale = eps === undefined ? 1 : eps ** (2 / 3);
  const xs: number[] = [];
  const ys: number[] = [];
  for (let i = 0; i < k.length; i++) {
    const ki = k[i];
    const ei = energy[i];
    if (ki >= kLo && ki <= kHi && ei > 0) {
      xs.push(Math.log(ki));
      ys.push(Math.log(ei / scale));
    }
  }
  if (xs.length < 4) {
    return { ck: NaN, slopeFree: NaN, rms: NaN, band: [kLo, kHi] };
  }
  const n = xs.length;
  const mx = xs.reduce((a, b) => a + b, 0) / n;
  const my = ys.reduce((a, b) => a + b, 0) / n;
  let sxy = 0;
  let sxx = 0;
  for (let i = 0; i < n; i++) {
    sxy += (xs[i] - mx) * (ys[i] - my);
    sxx += (xs[i] - mx) ** 2;
  }
  const slopeFree = sxx > 0 ? sxy / sxx : NaN;
  let acc = 0;
  for (let i = 0; i < n; i++) acc += ys[i] + (5 / 3) * xs[i];
  const cFix = acc / n;
  const ck = Math.exp(cFix);
  let rss = 0;
  for (let i = 0; i < n; i++) {
    const r = ys[i] - (-(5 / 3) * xs[i] + cFix);
    rss += r * r;
  }
  return { ck, slopeFree, rms: Math.sqrt(rss / n), band: [kLo, kHi] };
}

/**
 * Exact kappa_S of a Gaussian incompressible isotropic velocity field:
 *   kappa_S^G = <chi_5^3> / <chi_5^2>^(3/2)
 *             = 2^(3/2) Gamma(4) / (Gamma(5/2) 5^(3/2)).
 */
export function kappaSGaussian(): number {
  return (2 ** 1.5 * gammaFn(4)) / (gammaFn(2.5) * 5 ** 1.5);
}

/**
 * Monte-Carlo cross-check of the weighted chi^2 decomposition
 * (sk_core_kappa.kappa_s_gaussian_monte_carlo).
 */
export function kappaSGaussianMonteCarlo(
  n: number,
  rand: () => number,
): number {
  let sum3 = 0;
  let sum2 = 0;
  for (let i = 0; i < n; i++) {
    let s2 = 0;
    for (let k = 0; k < 2; k++) s2 += 3 * rand() ** 2;
    for (let k = 0; k < 3; k++) s2 += 3 * rand() ** 2;
    const sabs = Math.sqrt(s2);
    sum3 += sabs ** 3;
    sum2 += s2;
  }
  const m3 = sum3 / n;
  const m2 = sum2 / n;
  return m3 / m2 ** 1.5;
}

/**
 * kappa_S from a strain/vorticity tensor field in the P5C layout (..., 9):
 * channels [Sxx, Syy, Szz, Sxy, Sxz, Syz, wx, wy, wz].
 */
export function kappaSFromTensors(t: ArrayLike<number>, count: number): number {
  let sum3 = 0;
  let sum2 = 0;
  for (let i = 0; i < count; i++) {
    const o = i * 9;
    const s2 =
      2 * (t[o] ** 2 + t[o + 1] ** 2 + t[o + 2] ** 2) +
      4 * (t[o + 3] ** 2 + t[o + 4] ** 2 + t[o + 5] ** 2);
    sum2 += s2;
    sum3 += s2 ** 1.5;
  }
  return sum3 / count / (sum2 / count) ** 1.5;
}

/** Least-squares cubic fit (study No.4 helper cubic_fit). */
export function cubicFit(
  s: ArrayLike<number>,
  y: ArrayLike<number>,
): { c: number[]; maxAbsResidual: number } {
  const n = s.length;
  const A: number[][] = [];
  const b: number[] = [];
  for (let i = 0; i < n; i++) {
    const x = s[i];
    A.push([1, x, x * x, x * x * x]);
    b.push(y[i]);
  }
  const coef = solveLeastSquares(A, b, 4);
  let worst = 0;
  for (let i = 0; i < n; i++) {
    const x = s[i];
    const v = coef[0] + coef[1] * x + coef[2] * x * x + coef[3] * x * x * x;
    worst = Math.max(worst, Math.abs(v - y[i]));
  }
  return { c: coef, maxAbsResidual: worst };
}

/** Normal equations with Gaussian elimination (small systems only). */
export function solveLeastSquares(
  A: number[][],
  b: number[],
  m: number,
): number[] {
  const ata: number[][] = Array.from({ length: m }, () => new Array(m + 1).fill(0));
  for (let i = 0; i < m; i++) {
    for (let j = 0; j < m; j++) {
      let s = 0;
      for (let r = 0; r < A.length; r++) s += A[r][i] * A[r][j];
      ata[i][j] = s;
    }
    let s = 0;
    for (let r = 0; r < A.length; r++) s += A[r][i] * b[r];
    ata[i][m] = s;
  }
  for (let i = 0; i < m; i++) {
    let piv = i;
    for (let r = i + 1; r < m; r++) {
      if (Math.abs(ata[r][i]) > Math.abs(ata[piv][i])) piv = r;
    }
    if (piv !== i) {
      const t = ata[i];
      ata[i] = ata[piv];
      ata[piv] = t;
    }
    const d = ata[i][i];
    if (Math.abs(d) < 1e-300) continue;
    for (let j = i; j <= m; j++) ata[i][j] /= d;
    for (let r = 0; r < m; r++) {
      if (r === i) continue;
      const f = ata[r][i];
      if (f === 0) continue;
      for (let j = i; j <= m; j++) ata[r][j] -= f * ata[i][j];
    }
  }
  return ata.map((row) => row[m]);
}
