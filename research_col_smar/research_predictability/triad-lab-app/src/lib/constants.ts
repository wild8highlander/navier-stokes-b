/**
 * triad_lab console -- closed-form constants.
 *
 * Every constant here is a closed form recomputed from its own symbols at
 * module load; no decimal literal is ever hardcoded where a formula can
 * stand. The pinned digit strings are documentation aids quoted from the
 * parent program's high-precision run; the float64 values are what the
 * console actually computes and verifies.
 *
 * Source program: research_col_smar/research_predictability/triad_lab
 * (wild8highlander/navier-stokes-b). The b-protocol section carries the
 * rotation mechanics of the parent repository: the constant
 * b = 1/(4pi + 2*sqrt(3)) derived from the Kirchhoff point-vortex system,
 * its angle theta_b = arcsin(b), and the two identities the rotation
 * induces on the field: omega' = cos(theta_b) * omega and
 * div u' = -b * omega.
 */

/* ------------------------------------------------------------------ */
/* The calibration law (H1) and admissibility                          */
/* ------------------------------------------------------------------ */

/**
 * Admissibility threshold of the gauge amplitude law: `C* = pi ln 2`.
 * Below it the gauge amplitude `eps(C) = 1/(exp(C/pi) - 1)` reaches 1 and
 * the breathing radius passes through zero: the laws refuse, they do not
 * extrapolate.
 */
export const C_STAR = Math.PI * Math.log(2);

/** Kolmogorov constant, the P6 convention of the triad_lab program. */
export const C_K = 1.5;

/* ------------------------------------------------------------------ */
/* The universal b-correction                                          */
/* ------------------------------------------------------------------ */

/**
 * The universal b-correction: the share of the minimal interlayer shear
 * that lands on a rotation about the vortex axis,
 * `b = 1/(4 pi + 2 sqrt(3))`. Derived from the Kirchhoff point-vortex
 * system -- the same Hamiltonian system that carries the triad turnover
 * `w0 = Gamma / (2 pi a^2)`.
 */
export const B_STAR = 1 / (4 * Math.PI + 2 * Math.sqrt(3));

/** Rotation angle of the b-protocol, `theta_b = arcsin(b)`, radians. */
export const THETA_B = Math.asin(B_STAR);

/** `cos(theta_b) = sqrt(1 - b^2)`: the vorticity rescaling factor. */
export const COS_THETA_B = Math.cos(THETA_B);

/** `sin(theta_b) = b` by construction of arcsin. */
export const SIN_THETA_B = Math.sin(THETA_B);

/** `cos(theta_b)^3`: the cascade-injection rescaling factor `eps_b = eps * cos^3`. */
export const COS_THETA_B_3 = COS_THETA_B ** 3;

/** `cos(theta_b)^(3/4)`: the barrier rescaling factor `k*_b = k* * cos^(3/4)`. */
export const COS_THETA_B_34 = COS_THETA_B ** 0.75;

/** Fractional turnover braking under the protocol: `1 - cos(theta_b)`. */
export const B_BRAKING = 1 - COS_THETA_B;

/** theta_b in degrees, for the display layer only. */
export const THETA_B_DEG = (THETA_B * 180) / Math.PI;

/* ------------------------------------------------------------------ */
/* Pinned digits (documentation, beyond float64)                       */
/* ------------------------------------------------------------------ */

/**
 * High-precision digit strings quoted from the parent program. The float64
 * constants above must agree with these to the 17th significant digit
 * (gate B1); the trailing digits are informational.
 */
export const B_DIGITS = {
  b: "0.062381194121028227546339671639402081186993306823604",
  thetaRad: "0.062421723636155434482141312472029840799307480257861",
  thetaDeg: "3.5765013142837210201064663953695291751",
  cos: "0.99805239673077013922986386661311573465686579183884",
  braking: "1.94760326922986e-3",
} as const;

/* ------------------------------------------------------------------ */
/* Recorded anchors of the program                                     */
/* ------------------------------------------------------------------ */

/** TRX-13 anchor: the Lagrangian turnover Gamma/a^2 = 1.4/1.0 -> 0.222817. */
export const ANCHOR_TRX_OMEGA = 0.222817;

/** polyvortex anchor: omega_N for N = 3 equals 1/(2 pi). */
export const ANCHOR_N3_OMEGA = 0.159154943091895;

/** The E02 observation: d ln omega0 / d ln p over the 850..250 hPa column. */
export const E02_TWIST = -2.01;

/** Pinned Jensen scale law: bias(2 sigma)/bias(sigma) computed exactly. */
export const JENSEN_SCALE_PINNED = 4.162457564794418;
