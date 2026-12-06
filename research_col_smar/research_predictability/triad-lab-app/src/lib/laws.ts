/**
 * triad_lab console -- kinematic laws.
 *
 * The law layer of the laboratory: Lagrange/Kirchhoff turnover, the N-gon
 * generalization, the calibration law H1 with its admissibility gate, the
 * pulsation corrections (lemma D and the unified K), the effective
 * circulation breathing, the W7 computational time, the Jensen snapshot
 * layer and the predictability spectrum Pi(k).
 *
 * What is "witnessed" by foreign archives and what is ours (the
 * program's own provenance register):
 *
 *   [polyvortex, lemma D]   <w_kin> = w_N (1-eps^2)^(-3/2)      -> kPulsation
 *   [polyvortex, th. B]     admissibility: eps<1 <=> C_Ch>pi ln2 -> isAdmissible
 *   [polyvortex, H1]        eps = 1/(e^(C/pi)-1)                -> gaugeAmplitude
 *   [polyvortex, W7]        T_comp(N,C) (D1)                    -> tComp
 *   [TRX-13, E3]            w = Gamma_tot/(2 pi a^2), exact for any Gamma_i(t)
 *   [P7, M2/M3]             Pi(k) = 3k^(2/3)(k*^(1/3)-k^(1/3))  -> piSpectrum
 *   [P7, M7]                E[f]-f(x0) = 1/2 Tr(H Sigma)        -> jensenGap
 *
 *   [ours]                  kUnified: simultaneous size + circulation
 *                           breathing, K = (1-ea^2)^(-3/2)(1-eg*ea*cos psi).
 *   [ours, U10]             N-independence: K_N = K for any regular N-gon.
 */

import { C_STAR } from "./constants.ts";

/* ------------------------------------------------------------------ */
/* Small numeric helpers shared across the law layer                   */
/* ------------------------------------------------------------------ */

/**Thrown when a law is evaluated outside its admissible domain. */
export class InadmissibleError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "InadmissibleError";
  }
}

/** Simple 3x3 solve by Gaussian elimination with partial pivoting. */
export function solveLinearSystem(a: number[][], b: number[]): number[] {
  const n = b.length;
  const m = a.map((row, i) => [...row, b[i]!] as number[]);
  for (let col = 0; col < n; col++) {
    let piv = col;
    for (let r = col + 1; r < n; r++) {
      if (Math.abs(m[r]![col]!) > Math.abs(m[piv]![col]!)) piv = r;
    }
    [m[col], m[piv]] = [m[piv]!, m[col]!];
    const d = m[col]![col]! || 1e-18;
    for (let r = col + 1; r < n; r++) {
      const f = m[r]![col]! / d;
      for (let c = col; c <= n; c++) m[r]![c]! -= f * m[col]![c]!;
    }
  }
  const x = new Array<number>(n).fill(0);
  for (let i = n - 1; i >= 0; i--) {
    let s = m[i]![n]!;
    for (let c = i + 1; c < n; c++) s -= m[i]![c]! * x[c]!;
    x[i] = s / (m[i]![i]! || 1e-18);
  }
  return x;
}

/** Least squares solve of the 3-column design [1, cos(wt), sin(wt)] family. */
export function solve3(design: number[][], y: number[]): [number, number, number] {
  const g: number[][] = [
    [0, 0, 0],
    [0, 0, 0],
    [0, 0, 0],
  ];
  const b = [0, 0, 0];
  for (let i = 0; i < 3; i++) {
    for (let j = 0; j < 3; j++) {
      let s = 0;
      for (let r = 0; r < design.length; r++) s += design[r]![i]! * design[r]![j]!;
      g[i]![j] = s;
    }
    let t = 0;
    for (let r = 0; r < design.length; r++) t += design[r]![i]! * y[r]!;
    b[i] = t;
  }
  for (let i = 0; i < 3; i++) {
    let piv = i;
    for (let r = i + 1; r < 3; r++) {
      if (Math.abs(g[r]![i]!) > Math.abs(g[piv]![i]!)) piv = r;
    }
    [g[i], g[piv]] = [g[piv]!, g[i]!];
    [b[i], b[piv]] = [b[piv]!, b[i]!];
    const d = g[i]![i]! || 1e-18;
    for (let r = i + 1; r < 3; r++) {
      const f = g[r]![i]! / d;
      for (let c = i; c < 3; c++) g[r]![c]! -= f * g[i]![c]!;
      b[r]! -= f * b[i]!;
    }
  }
  const x = [0, 0, 0];
  for (let i = 2; i >= 0; i--) {
    let s = b[i]!;
    for (let c = i + 1; c < 3; c++) s -= g[i]![c]! * x[c]!;
    x[i] = s / (g[i]![i]! || 1e-18);
  }
  return [x[0]!, x[1]!, x[2]!];
}

/* ------------------------------------------------------------------ */
/* Hard rotation (Lagrange / Kirchhoff)                                */
/* ------------------------------------------------------------------ */

/**
 * Lagrange turnover of an equilateral point-vortex triad with side `a`:
 * `w = Gamma_tot / (2 pi a^2)`. Exact for any time dependence of the
 * individual circulations (TRX-13, E3) as long as the triangle stays
 * equilateral.
 */
export function lagrangeOmega(gammaTot: number, a: number): number {
  return gammaTot / (2 * Math.PI * a * a);
}

/**
 * Rotation of a regular N-gon of equal vortices with circirculation
 * `gamma` each at circumradius `R`: `w_N = gamma (N-1) / (4 pi R^2)`.
 * The `R^-2` structure is the same as the triad's `a^-2` (up to constants),
 * which is why the breathing correction is N-independent (U10).
 */
export function ngonOmega(gamma: number, bigR: number, n: number): number {
  return (gamma * (n - 1)) / (4 * Math.PI * bigR * bigR);
}

/* ------------------------------------------------------------------ */
/* The calibration law H1 and admissibility                            */
/* ------------------------------------------------------------------ */

/** Gauge amplitude of the calibration law H1: `eps(C) = 1/(exp(C/pi) - 1)`. */
export function gaugeAmplitude(cCh: number): number {
  return 1 / (Math.exp(cCh / Math.PI) - 1);
}

/** Gauge frequency of H1: `w = (2 pi / T) exp(C/pi)`. */
export function gaugeFrequency(cCh: number, tPeriod: number): number {
  return ((2 * Math.PI) / tPeriod) * Math.exp(cCh / Math.PI);
}

/** Admissibility of the calibration amplitude: `C > C* = pi ln 2` <=> `eps < 1`. */
export function isAdmissible(cCh: number): boolean {
  return cCh > C_STAR;
}

/* ------------------------------------------------------------------ */
/* Pulsation corrections                                               */
/* ------------------------------------------------------------------ */

/**
 * Lemma D: the phase-average pulsation correction of the turnover for pure
 * size breathing `a(t) = a0 (1 + ea cos phi)`:
 * `K = <(1 + ea cos phi)^-2> = (1 - ea^2)^(-3/2)`.
 * Admissible only for `|ea| < 1`; outside, the radius passes through zero
 * and the law refuses (it does not extrapolate).
 */
export function kPulsation(ea: number): number {
  if (!(Math.abs(ea) < 1)) {
    throw new InadmissibleError(`|ea|=${Math.abs(ea).toPrecision(6)} >= 1: the correction is not defined`);
  }
  return (1 - ea * ea) ** -1.5;
}

/**
 * Unified breathing correction (lemma D + Gamma breathing). For
 * `a(t) = a0 (1 + ea cos phi)` and `Gamma(t) = G0 (1 + eg cos(phi - psi))`:
 * `K = (1 - ea^2)^(-3/2) (1 - eg ea cos psi)`.
 *
 * Derivation: `<1/(1+e cos)^2> = (1-e^2)^(-3/2)`;
 * `<cos/(1+e cos)^2> = -e (1-e^2)^(-3/2)` (derivative in e of
 * `<1/(1+e cos)> = (1-e^2)^(-1/2)`); `<sin/(...)^2> = 0` by symmetry.
 * Kinematic law (lemma C: a symmetrically pulsing regular polygon is not a
 * Kirchhoff orbit); dynamically checked on the ea = 0 slice (Kirchhoff
 * dynamics, gate L06).
 */
export function kUnified(ea: number, eg = 0, psi = 0): number {
  return kPulsation(ea) * (1 - eg * ea * Math.cos(psi));
}

/** Independent check of K: the periodic-trapezoid phase average, n nodes. */
export function kQuadrature(ea: number, eg = 0, psi = 0, n = 1 << 16): number {
  let sum = 0;
  for (let i = 0; i < n; i++) {
    const phi = (2 * Math.PI * i) / n;
    sum += (1 + eg * Math.cos(phi - psi)) / (1 + ea * Math.cos(phi)) ** 2;
  }
  return sum / n;
}

/**
 * Effective (eg, psi) of the TOTAL circulation when each vortex of the
 * triad breathes with the same amplitude eps_b at its own lag:
 * `Gamma_i(t) = G_i (1 + eps_b cos(phi - lag_i))`. Then
 * `Gamma_tot(t) = G_tot [1 + eg cos(phi - psi)]` with
 * `eg = eps_b |sum_i G_i e^{-i lag_i}| / sum_i G_i` and
 * `psi = -arg(sum_i G_i e^{-i lag_i})`. eg may exceed 1 -- the total
 * circulation then changes sign over the cycle (the TRX-13 case).
 */
export function gammaBreathing(
  gammas: number[],
  epsB: number,
  lagsRad: number[],
): { eg: number; psi: number } {
  let zr = 0;
  let zi = 0;
  let gSum = 0;
  for (let i = 0; i < gammas.length; i++) {
    const g = gammas[i]!;
    gSum += g;
    zr += g * Math.cos(lagsRad[i]!);
    zi -= g * Math.sin(lagsRad[i]!);
  }
  return { eg: (epsB * Math.hypot(zr, zi)) / gSum, psi: -Math.atan2(zi, zr) };
}

/**
 * D1 (polyvortex W7): the computational time of an N-gon configuration,
 * `T_comp = 2 pi e^(C/pi) 4 pi C (1-eps^2)^(3/2) / (gamma (N-1))`.
 * Throws outside the admissible domain, like every law here.
 */
export function tComp(n: number, cCh: number, gamma = 1): number {
  const eps = gaugeAmplitude(cCh);
  kPulsation(eps); // throws outside the admissible domain
  return (
    (2 * Math.PI * Math.exp(cCh / Math.PI) * 4 * Math.PI * cCh * (1 - eps * eps) ** 1.5) /
    (gamma * (n - 1))
  );
}

/* ------------------------------------------------------------------ */
/* Jensen layer (P7, M7): snapshot noise shifts a derived quantity     */
/* ------------------------------------------------------------------ */

/**
 * First-order Jensen correction of the side noise. For
 * `w = G / (2 pi a^2)` with independent G and a:
 * `E[w]/w(x0) - 1 = 3 (sigma_a/a)^2 + O(sigma^4)`.
 */
export function omegaJensenRel(sigmaARel: number): number {
  return 3 * sigmaARel * sigmaARel;
}

/**
 * Higher orders of the same bias series on even powers, coefficients
 * (2k-1)!!: `E[(1+eps)^-2] - 1 = 3 s^2 + 15 s^4 + 105 s^6 - ...`
 * The second order is `3 s^2 + 15 s^4`, the third adds `105 s^6`.
 */
export function jensenSeries(sigma: number): { second: number; third: number } {
  const s2 = sigma * sigma;
  const s4 = s2 * s2;
  const second = 3 * s2 + 15 * s4;
  return { second, third: second + 105 * s4 * s2 };
}

/**
 * Full Jensen gap `1/2 Tr(H Sigma)` for any scalar function of the
 * snapshot vector: the Hessian is built by central finite differences
 * with relative steps. This is the general form of which
 * `omegaJensenRel` is the closed special case.
 */
export function jensenGap(
  f: (x: number[]) => number,
  x0: number[],
  cov: number[][],
  relStep = 1e-3,
): number {
  const n = x0.length;
  const h = x0.map((v) => relStep * Math.max(Math.abs(v), 1e-12));
  const f0 = f(x0);
  const hess: number[][] = Array.from({ length: n }, () => new Array<number>(n).fill(0));
  for (let i = 0; i < n; i++) {
    const ei = new Array<number>(n).fill(0);
    ei[i] = h[i]!;
    hess[i]![i]! = (f(x0.map((v, k) => v + ei[k]!)) - 2 * f0 + f(x0.map((v, k) => v - ei[k]!))) / h[i]! ** 2;
    for (let j = i + 1; j < n; j++) {
      const ej = new Array<number>(n).fill(0);
      ej[j] = h[j]!;
      const v =
        (f(x0.map((vv, k) => vv + ei[k]! + ej[k]!)) -
          f(x0.map((vv, k) => vv + ei[k]! - ej[k]!)) -
          f(x0.map((vv, k) => vv - ei[k]! + ej[k]!)) +
          f(x0.map((vv, k) => vv - ei[k]! - ej[k]!))) /
        (4 * h[i]! * h[j]!);
      hess[i]![j] = hess[j]![i] = v;
    }
  }
  let tr = 0;
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < n; j++) tr += hess[i]![j]! * cov[j]![i]!;
  }
  return 0.5 * tr;
}

/* ------------------------------------------------------------------ */
/* Predictability spectrum (P7, M2/M3) -- k* is given from outside     */
/* ------------------------------------------------------------------ */

/** `Pi(k) = 3 k^(2/3) (k*^(1/3) - k^(1/3))`; negative beyond the barrier. */
export function piSpectrum(k: number, kstar: number): number {
  return 3 * k ** (2 / 3) * (kstar ** (1 / 3) - k ** (1 / 3));
}

/** Argmax of Pi: `k = (8/27) k*`. */
export function piArgmax(kstar: number): number {
  return (8 / 27) * kstar;
}

/** Max of Pi: `Pi((8/27) k*) = (4/9) k*`. */
export function piMax(kstar: number): number {
  return (4 / 9) * kstar;
}
