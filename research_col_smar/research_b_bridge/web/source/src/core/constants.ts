/**
 * constants.ts - the pinned constants of the b-bridge program.
 *
 * Every value here is taken from the repository (research_col_smar /
 * research_b_bridge) or from the pinned protocol JSON files in src/protocols.
 * Nothing in this file is invented: the laboratory only recomputes the
 * derived quantities, it never re-declares the anchors.
 */

/** The geometric constant of the program: b = 1/(4*pi + 2*sqrt(3)). */
export const B_CONST = 1 / (4 * Math.PI + 2 * Math.sqrt(3));

/** The physical angle of the program: theta_b = arcsin(b). */
export const THETA_B = Math.asin(B_CONST);

/** sin(theta_b) - identical to b by construction, kept explicit. */
export const SIN_THETA_B = Math.sin(THETA_B);

/** Literature anchors for the Kolmogorov constant. */
export const CK_SREENIVASAN = 1.5;
export const CK_LHDIA = 1.52;
export const CK_DIA = 1.77;

/** Lilly's Smagorinsky constant for a sharp cutoff with C_K = 1.5. */
export const CS_LILLY = 0.17326;

/** Gamma(2/3). */
export const GAMMA_23 = 1.3541179394264005;

/** Exact Gaussian benchmark of the third strain moment: kappa_S^G. */
export const KAPPA_S_GAUSSIAN = (2 ** 1.5 * 6) / (0.8862269254527580 * 5 ** 1.5);

/** Filter families supported by the master relation. */
export type FilterType = "sharp" | "gaussian" | "box";

/** The three filter widths used by the pinned protocols (in units of dx). */
export const DELTA_LIST = [2, 3, 4, 6] as const;

/** Pinned protocol of the master track (study No.4). */
export const P4 = {
  n: 48,
  nu: 0.0035,
  dt: 0.004,
  steps: 1600,
  statSkip: 400,
  sampleEvery: 4,
  fcut: 2.5,
  pInject: 0.1,
  seed: 424242,
} as const;

/** Pinned protocol of the synthetic triad study (No.2). */
export const P2 = {
  n: 48,
  nu: 0.036399186030679126,
  eta: 0.08333333333333333,
  seed: 20261210,
  deltaDx: 4,
} as const;

/** Test filters of the pinned protocols. */
export const TEST_FILTER_SHARP_DX4 = "sharp, Delta = 4 dx";
export const TEST_FILTER_GAUSSIAN_2D = "gaussian 2Delta";

/** The two routes of the program. */
export const ROUTE_A = "A";
export const ROUTE_B = "B";
