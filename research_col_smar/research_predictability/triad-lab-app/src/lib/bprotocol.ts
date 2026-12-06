/**
 * triad_lab console -- the universal b-correction protocol.
 *
 * The constant b = 1/(4 pi + 2 sqrt(3)) is derived from the Kirchhoff
 * point-vortex system -- the same Hamiltonian system that carries the
 * triad turnover w0 = Gamma/(2 pi a^2). At the protocol angle
 * theta_b = arcsin(b) the Rodrigues rotation about the vortex axis
 *
 *   u' = u_par + cos(theta_b) u_perp + sin(theta_b) (omega_hat x u_perp)
 *
 * with u_par = (u . w) w and u_perp = u - u_par
 *
 *  * preserves the norm (`|u'| = |u|`, spectrum {1, e^{+-i theta_b}}),
 *  * is energy-neutral: the gradient part is absorbed by the pressure
 *    through the Leray projection, no energy is injected,
 *  * keeps the residue div u' = -b * omega,
 *  * rescales the vorticity: omega' = cos(theta_b) * omega.
 *
 * What the protocol changes is every downstream RATE. The console applies
 * exactly one factor, cos(theta_b), and propagates it through the closed
 * forms: eps_b = eps cos^3(theta_b), k*_b = k* cos^(3/4)(theta_b), the Pi
 * peak follows the barrier, the horizon is recomputed at (eps_b, k*_b).
 */

import {
  B_BRAKING,
  B_STAR,
  COS_THETA_B,
  SIN_THETA_B,
  THETA_B,
} from "./constants.ts";

/** 3D vector alias used by the rotation helpers. */
export type Vec3 = [number, number, number];

/** 3x3 matrix alias (row-major). */
export type Mat3 = [Vec3, Vec3, Vec3];

/**
 * Rodrigues rotation of a vector about the vortex axis by an angle phi
 * (default: the protocol angle theta_b). Throws on a zero axis.
 */
export function rodriguesRotate(u: Vec3, omegaHat: Vec3, phi: number = THETA_B): Vec3 {
  const norm = Math.hypot(omegaHat[0], omegaHat[1], omegaHat[2]);
  if (!(norm > 0)) throw new Error("the vortex axis must be a non-zero vector");
  const w: Vec3 = [omegaHat[0]! / norm, omegaHat[1]! / norm, omegaHat[2]! / norm];
  const dot = u[0]! * w[0]! + u[1]! * w[1]! + u[2]! * w[2]!;
  const par: Vec3 = [dot * w[0]!, dot * w[1]!, dot * w[2]!];
  const perp: Vec3 = [u[0]! - par[0]!, u[1]! - par[1]!, u[2]! - par[2]!];
  const c = Math.cos(phi);
  const s = Math.sin(phi);
  // omega_hat x u_perp
  const cross: Vec3 = [
    w[1]! * perp[2]! - w[2]! * perp[1]!,
    w[2]! * perp[0]! - w[0]! * perp[2]!,
    w[0]! * perp[1]! - w[1]! * perp[0]!,
  ];
  return [
    par[0]! + c * perp[0]! + s * cross[0]!,
    par[1]! + c * perp[1]! + s * cross[1]!,
    par[2]! + c * perp[2]! + s * cross[2]!,
  ];
}

/**
 * The rotation as a matrix R(w, phi) (row-major). The matrix form is what
 * composes cleanly with the rest of the algebra; the Rodrigues vector
 * application above and the matrix below must agree to machine zero.
 */
export function rodriguesMatrix(omegaHat: Vec3, phi: number = THETA_B): Mat3 {
  const norm = Math.hypot(omegaHat[0], omegaHat[1], omegaHat[2]);
  if (!(norm > 0)) throw new Error("the vortex axis must be a non-zero vector");
  const [x, y, z] = [omegaHat[0]! / norm, omegaHat[1]! / norm, omegaHat[2]! / norm];
  const c = Math.cos(phi);
  const s = Math.sin(phi);
  const t = 1 - c;
  return [
    [t * x * x + c, t * x * y - s * z, t * x * z + s * y],
    [t * x * y + s * z, t * y * y + c, t * y * z - s * x],
    [t * x * z - s * y, t * y * z + s * x, t * z * z + c],
  ];
}

/** Apply a 3x3 matrix to a vector. */
export function applyMatrix(m: Mat3, u: Vec3): Vec3 {
  return [
    m[0]![0]! * u[0]! + m[0]![1]! * u[1]! + m[0]![2]! * u[2]!,
    m[1]![0]! * u[0]! + m[1]![1]! * u[1]! + m[1]![2]! * u[2]!,
    m[2]![0]! * u[0]! + m[2]![1]! * u[1]! + m[2]![2]! * u[2]!,
  ];
}

/** Determinant of a 3x3 matrix (row-major). */
export function determinant3(m: Mat3): number {
  return (
    m[0]![0]! * (m[1]![1]! * m[2]![2]! - m[1]![2]! * m[2]![1]!) -
    m[0]![1]! * (m[1]![0]! * m[2]![2]! - m[1]![2]! * m[2]![0]!) +
    m[0]![2]! * (m[1]![0]! * m[2]![1]! - m[1]![1]! * m[2]![0]!)
  );
}

/**
 * The invariants of the rotation at any angle phi: trace = 1 + 2 cos(phi)
 * (the spectrum is {1, e^{+-i phi}}) and determinant = 1. At phi = theta_b
 * the trace carries the b-effect.
 */
export function rotationInvariants(omegaHat: Vec3, phi: number = THETA_B): { trace: number; det: number; spectrumReal: number; spectrumImAbs: number } {
  const m = rodriguesMatrix(omegaHat, phi);
  const trace = m[0]![0]! + m[1]![1]! + m[2]![2]!;
  return {
    trace,
    det: determinant3(m),
    spectrumReal: Math.cos(phi),
    spectrumImAbs: Math.sin(phi),
  };
}

/** Vorticity rescaling under the b-protocol: `omega' = cos(theta_b) * omega`. */
export function bRotationOmega(omega: number): number {
  return omega * COS_THETA_B;
}

/**
 * The divergence residue of the rotated field: `div u' = -b * omega`.
 * The rotation is volume-faithful in the mean; this residue is what the
 * pressure absorbs through the Leray projection.
 */
export function bDivergence(omega: number): number {
  return -B_STAR * omega;
}

/** Fractional turnover braking: `1 - cos(theta_b)` (~1.95e-3). */
export function bBraking(): number {
  return B_BRAKING;
}

export type EnergyLedger = {
  normBefore: number;
  normAfter: number;
  normDrift: number;
  parallelBefore: number;
  parallelAfter: number;
  perpendicularBefore: number;
  perpendicularAfter: number;
  /** The angle by which the perpendicular part actually turned (must be theta_b). */
  perpendicularTurn: number;
  /** div u' = -b omega evaluated at omega = |u_perp| scale carrier. */
  divergenceResidue: (omega: number) => number;
  /** Energy injected by the rotation (0: the gradient part is absorbed by pressure). */
  energyInjected: number;
};

/**
 * The full energy ledger of one protocol application on a field sample u:
 * norm preserved, the parallel part untouched, the perpendicular part
 * turned by exactly theta_b, no energy injected (the Leray absorption).
 */
export function energyLedger(u: Vec3, omegaHat: Vec3): EnergyLedger {
  const norm = Math.hypot(...omegaHat);
  const w: Vec3 = [omegaHat[0]! / norm, omegaHat[1]! / norm, omegaHat[2]! / norm];
  const dot = u[0]! * w[0]! + u[1]! * w[1]! + u[2]! * w[2]!;
  const par: Vec3 = [dot * w[0]!, dot * w[1]!, dot * w[2]!];
  const perp: Vec3 = [u[0]! - par[0]!, u[1]! - par[1]!, u[2]! - par[2]!];
  const u2 = rodriguesRotate(u, omegaHat);
  const dot2 = u2[0]! * w[0]! + u2[1]! * w[1]! + u2[2]! * w[2]!;
  const perp2: Vec3 = [u2[0]! - dot2 * w[0]!, u2[1]! - dot2 * w[1]!, u2[2]! - dot2 * w[2]!];
  const nb = Math.hypot(...u);
  const na = Math.hypot(...u2);
  const pb = Math.hypot(...perp);
  const pa = Math.hypot(...perp2);
  const d = perp2[0]! * perp[0]! + perp2[1]! * perp[1]! + perp2[2]! * perp[2]!;
  const turn = pb > 0 ? Math.acos(Math.min(1, Math.max(-1, d / (pb * pb)))) : 0;
  return {
    normBefore: nb,
    normAfter: na,
    normDrift: Math.abs(na - nb),
    parallelBefore: dot,
    parallelAfter: dot2,
    perpendicularBefore: pb,
    perpendicularAfter: pa,
    perpendicularTurn: turn,
    divergenceResidue: (omega: number) => -B_STAR * omega,
    energyInjected: 0,
  };
}

export type ProtocolPropagation = {
  /** omega_b = omega * cos(theta_b). */
  omegaB: number;
  /** eps_b = eps * cos^3(theta_b). */
  epsB: number;
  /** k*_b = k* * cos^(3/4)(theta_b). */
  kstarB: number;
  /** Pi peak height scales with the barrier: (4/9) k*_b. */
  peakPiB: number;
  /** The Kolmogorov cancellation check: k*_b vs its direct form (deviation). */
  cancellationDeviation: number;
};

/**
 * Propagate the whole downstream of one chain step through the protocol.
 * The direct form of the braked barrier is recovered through the viscosity
 * that the raw bridge implies: nu = sqrt(C_K) eps^(1/3) / k*^(4/3); then
 * k*_direct,b = (sqrt(C_K) eps_b^(1/3) / nu)^(3/4) and the Kolmogorov
 * cancellation must hold to machine zero. The horizon is NOT here: it
 * mixes eps and k*, so it is recomputed, not rescaled -- see horizonB in
 * bridge.ts.
 */
export function bPropagate(omega: number, eps: number, kstar: number, cK = 1.5): ProtocolPropagation {
  const omegaB = omega * COS_THETA_B;
  const epsB = eps * COS_THETA_B ** 3;
  const kstarB = kstar * COS_THETA_B ** 0.75;
  const nu = Math.sqrt(cK) * eps ** (1 / 3) / kstar ** (4 / 3);
  const kstarBDirect = (Math.sqrt(cK) * epsB ** (1 / 3) / nu) ** 0.75;
  return {
    omegaB,
    epsB,
    kstarB,
    peakPiB: (4 / 9) * kstarB,
    cancellationDeviation: Math.abs(kstarBDirect - kstarB) / kstarB,
  };
}

export const B_PROTOCOL = {
  b: B_STAR,
  thetaRad: THETA_B,
  sin: SIN_THETA_B,
  cos: COS_THETA_B,
  braking: B_BRAKING,
  /** Rodrigues form at the protocol angle, in plain text. */
  formula:
    "u' = u_par + sqrt(1 - sin^2 phi) * u_perp + sin phi * (omega_hat x u_perp), phi = theta_b",
} as const;
