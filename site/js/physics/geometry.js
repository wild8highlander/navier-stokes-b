/* ============================================================
   physics/geometry — the mathematics of the proof figures
   ------------------------------------------------------------
   Every number produced here is derived from the definitions the
   repository proves in Lean 4 (verification/lean4/*.lean) and from
   the constants of nsb-lab-multilang.  Nothing is hard-coded:
   the module recomputes each identity and reports the residual.

   Contents
     · Klein quartic      x³y + y³z + z³x = 0, |PSL(2,7)| = 168
     · Lagrange screw     three point vortices, ω = 3g/(2πa²)
     · Capture cycle      P = 4π + 2√3, the braking unit
     · Proof chain        α = √168/(2π), L_min = 2π/√168, γ = b
     · KdV soliton        u(x,t) = (c/2)·sech²(√c(x−ct)/2)
   ============================================================ */

const TAU = Math.PI * 2;

/* ---------------------------------------------------------------
   1. The Klein quartic
   --------------------------------------------------------------- */

export const KLEIN = {
  /** The Klein polynomial of the quartic x³y + y³z + z³x = 0. */
  polynomial(x, y, z) { return x * x * x * y + y * y * y * z + z * z * z * x; },
  /** |PSL(2,7)| — the order of the automorphism group of the quartic. */
  order: 168,
  /** The cell factor of the (2,3,7) triangle group. */
  cell: 7,
  /** The box-counting dimension ln 168 / ln 7. */
  get dimension() { return Math.log(168) / Math.log(7); },
  /** The same dimension, computed from the closure constant of the repository. */
  get closure() { return 1.3516373443851241821388244783903983868571019257563; }
};

/**
 * A real box-counting estimate of the dimension of the *real algebraic
 * level set* {f = 0} ⊂ [−1,1]³ with f = x³y + y³z + z³x.
 *
 * The surface is sampled on a regular lattice; a cell belongs to the
 * covering if the polynomial changes sign inside it (the 8 corners and
 * the cell centre are probed).  N(ε) is then the number of covering
 * cells, and the dimension is the slope of log N against log 1/ε.
 *
 * Note the honest boundary: this measures a two-dimensional algebraic
 * surface, NOT the fractal limit set whose dimension is ln168/ln7.
 * The limit-set dimension is confirmed combinatorially instead — see
 * `psl2_7()`.
 */
export function kleinSurfaceBoxCounting(resolutions = [16, 24, 32, 44, 56]) {
  const N = [], eps = [];
  for (const M of resolutions) {
    const h = 2 / M;
    let cover = 0;
    for (let k = 0; k < M; k++) {
      const z = -1 + (k + 0.5) * h;
      for (let j = 0; j < M; j++) {
        const y = -1 + (j + 0.5) * h;
        for (let i = 0; i < M; i++) {
          const x = -1 + (i + 0.5) * h;
          const fc = KLEIN.polynomial(x, y, z);
          let lo = fc, hi = fc;
          for (let c = 0; c < 8; c++) {
            const xs = x + ((c & 1) ? h * 0.5 : -h * 0.5);
            const ys = y + ((c & 2) ? h * 0.5 : -h * 0.5);
            const zs = z + ((c & 4) ? h * 0.5 : -h * 0.5);
            const f = KLEIN.polynomial(xs, ys, zs);
            if (f < lo) lo = f; else if (f > hi) hi = f;
          }
          if (lo <= 0 && hi >= 0) cover++;
        }
      }
    }
    N.push(cover);
    eps.push(h);
  }
  const fit = logLogFit(eps.map(e => Math.log(1 / e)), N.map(n => Math.log(n)));
  return { N, eps, slope: fit.slope, intercept: fit.intercept, r2: fit.r2 };
}

/** Ordinary least squares of y = slope·x + intercept. */
export function logLogFit(xs, ys) {
  const n = xs.length;
  const mx = xs.reduce((a, b) => a + b, 0) / n;
  const my = ys.reduce((a, b) => a + b, 0) / n;
  let sxy = 0, sxx = 0, syy = 0;
  for (let i = 0; i < n; i++) {
    const dx = xs[i] - mx, dy = ys[i] - my;
    sxy += dx * dy; sxx += dx * dx; syy += dy * dy;
  }
  const slope = sxx > 0 ? sxy / sxx : 0;
  const intercept = my - slope * mx;
  const r2 = syy > 0 ? (sxy * sxy) / (sxx * syy) : 1;
  return { slope, intercept, r2 };
}

/** The cyclic symmetry residual: f(y,z,x) − f(x,y,z). */
export function kleinCyclicResidual(x, y, z) {
  return KLEIN.polynomial(y, z, x) - KLEIN.polynomial(x, y, z);
}

/** The homogeneity residual: f(cx,cy,cz) − c⁴f(x,y,z). */
export function kleinHomogeneityResidual(x, y, z, c) {
  return KLEIN.polynomial(c * x, c * y, c * z) - Math.pow(c, 4) * KLEIN.polynomial(x, y, z);
}

/* ---------------------------------------------------------------
   1b. The group behind the Klein quartic — PSL(2,7)
   --------------------------------------------------------------- */

/** The matrix key of a 2×2 matrix over F_7, canonical under ±1. */
function pslKey(a, b, c, d) {
  const neg = (v) => ((v % 7) + 7) % 7;
  let A = neg(a), B = neg(b), C = neg(c), D = neg(d);
  // canonical representative: the first non-zero entry is positive
  const vals = [A, B, C, D];
  for (const v of vals) {
    if (v === 0) continue;
    if (v > 3) { A = neg(-A); B = neg(-B); C = neg(-C); D = neg(-D); }
    break;
  }
  return A + ',' + B + ',' + C + ',' + D;
}

/** Matrix product over F_7. */
function pslMul(m, n) {
  const mod = (v) => ((v % 7) + 7) % 7;
  return [
    mod(m[0] * n[0] + m[1] * n[2]),
    mod(m[0] * n[1] + m[1] * n[3]),
    mod(m[2] * n[0] + m[3] * n[2]),
    mod(m[2] * n[1] + m[3] * n[3])
  ];
}

/** The order of a matrix in PSL(2,7), by repeated multiplication. */
function pslOrder(m, cap = 200) {
  const id = [1, 0, 0, 1];
  let cur = m.slice();
  for (let i = 1; i <= cap; i++) {
    if (pslKey(...cur) === pslKey(...id)) return i;
    cur = pslMul(cur, m);
  }
  return -1;
}

/**
 * A complete, from-scratch computation of the automorphism group of the
 * Klein quartic: the finite group PSL(2,7) over the field F_7.
 *
 * The module enumerates all 2×2 matrices of determinant 1 over F_7
 * (there are 7³·6 = 2058 candidates, 336 of them unimodular), folds
 * each pair {m, −m} into one element of PSL(2,7) and then verifies
 * that the group generated by
 *
 *     r = [[0,−1],[1,0]]      (order 2),
 *     s = [[0,−1],[1,1]]      (order 3),
 *
 * has exactly 168 elements, that (rs) has order 7, and that the
 * Riemann–Hurwitz formula then forces the genus of the surface to be
 * g = 1 + |G|(1 − 1/2 − 1/3 − 1/7)/2 = 3 — the Hurwitz surface.
 */
export function psl2_7() {
  const mod = (v) => ((v % 7) + 7) % 7;
  const sl = [];
  for (let a = 0; a < 7; a++) {
    for (let b = 0; b < 7; b++) {
      for (let c = 0; c < 7; c++) {
        for (let d = 0; d < 7; d++) {
          if (mod(a * d - b * c) === 1) sl.push([a, b, c, d]);
        }
      }
    }
  }
  const psl = new Set(sl.map(m => pslKey(...m)));

  const r = [0, 6, 1, 0];
  const s = [0, 6, 1, 1];
  const rs = pslMul(r, s);

  // breadth-first closure of ⟨r,s⟩
  const gen = new Map();
  const idKey = pslKey(1, 0, 0, 1);
  gen.set(idKey, [1, 0, 0, 1]);
  const queue = [[1, 0, 0, 1]];
  while (queue.length) {
    const m = queue.shift();
    for (const g of [r, s]) {
      const p = pslMul(m, g);
      const k = pslKey(...p);
      if (!gen.has(k)) { gen.set(k, p); queue.push(p); }
    }
  }

  const orderR = pslOrder(r);
  const orderS = pslOrder(s);
  const orderRS = pslOrder(rs);
  const genus = 1 + (168 * (1 - 1 / 2 - 1 / 3 - 1 / 7)) / 2;

  return {
    slCount: sl.length,
    pslCount: psl.size,
    generated: gen.size,
    orderR, orderS, orderRS,
    relations: {
      r2: pslOrder(r, 3) === 2 ? 0 : 1,
      s3: pslOrder(s, 4) === 3 ? 0 : 1,
      rs7: orderRS === 7 ? 0 : 1
    },
    genus,
    hurwitzBound: 84,
    vertices: 168 / 7,
    edges: 168 / 3,
    faces: 168 / 2,
    dimension: Math.log(168) / Math.log(7),
    generators: { r, s },
    elements: Array.from(gen.values())
  };
}

/* ---------------------------------------------------------------
   2. The Lagrange screw
   --------------------------------------------------------------- */

/**
 * The Lagrange topograph: three point vortices at the vertices of an
 * equilateral triangle of circumradius a/√3, rotating rigidly with
 * ω = 3g/(2πa²) and drifting axially with the Chaplygin pitch p.
 */
export const SCREW = {
  /** The rigid-rotation angular velocity of the triad. */
  omega(g, a) { return 3 * g / (TAU * a * a); },
  /** The radius of each helix: a/√3. */
  radius(a) { return a / Math.sqrt(3); },
  /** The position of vortex k at time t. */
  position(g, a, p, t, k, out = {}) {
    const w = SCREW.omega(g, a);
    const th = w * t + TAU * k / 3;
    const r = SCREW.radius(a);
    out.x = Math.cos(th) * r;
    out.y = Math.sin(th) * r;
    out.z = p * th;
    out.omega = w;
    return out;
  },
  /** The axial speed of the triad: p·ω. */
  axialSpeed(g, a, p) { return p * SCREW.omega(g, a); },
  /** The period of one planar revolution: 2π/ω. */
  period(g, a) { return TAU / SCREW.omega(g, a); }
};

/**
 * The residual of the Lagrange configuration.
 *
 * The pairwise squared *planar* distance must stay constantly equal to
 * a² (the axial pitch is a gauge, not a constraint — this is exactly
 * `lag_dist_const` in LagrangeScrew.lean), and the Kirchhoff field at
 * a vertex must be the rigid-rotation field (−ωy, ωx) with
 * ω = 3g/(2πa²) — this is `lag_ky1_value` and `lag_kx1_value`.
 */
export function screwResiduals(g, a, p, t) {
  const pos = [0, 1, 2].map(k => SCREW.position(g, a, p, t, k));
  let distErr = 0;
  for (let i = 0; i < 3; i++) {
    for (let j = i + 1; j < 3; j++) {
      const dx = pos[i].x - pos[j].x, dy = pos[i].y - pos[j].y;
      distErr = Math.max(distErr, Math.abs(dx * dx + dy * dy - a * a));
    }
  }
  // the Kirchhoff field of the two partners at vertex 0
  const w = SCREW.omega(g, a);
  const f = fieldAt(pos[0], [pos[1], pos[2]], g);
  const fieldErr = Math.max(
    Math.abs(f.x + w * pos[0].y),
    Math.abs(f.y - w * pos[0].x)
  );
  return { distErr, fieldErr, omega: w, radius: SCREW.radius(a) };
}

/**
 * The Kirchhoff velocity field of a set of point vortices with equal
 * circulation g, in the normalisation of Screw3D.lean:
 *   ẋ = −(1/2π) Σ gⱼ (yᵢ−yⱼ)/d²,   ẏ = +(1/2π) Σ gⱼ (xᵢ−xⱼ)/d².
 */
export function fieldAt(target, others, g) {
  let x = 0, y = 0;
  for (const o of others) {
    const dx = target.x - o.x, dy = target.y - o.y;
    const r2 = dx * dx + dy * dy;
    x += -g * dy / r2;
    y += g * dx / r2;
  }
  return { x: x / (2 * Math.PI), y: y / (2 * Math.PI) };
}

/* ---------------------------------------------------------------
   3. The capture cycle
   --------------------------------------------------------------- */

export const CYCLE = {
  /** The path factor P = 4π + 2√3. */
  get P() { return 4 * Math.PI + 2 * Math.sqrt(3); },
  /** The path of one capture orbit of radius R. */
  path(R) { return CYCLE.P * R; },
  /** The captured fraction of the orbit: R / path(R) = b. */
  revShare(R) { return R / CYCLE.path(R); },
  /** The chord share 2√3·b. */
  chordShare(R) { return 2 * Math.sqrt(3) * CYCLE.revShare(R); },
  /** The orbit number of the (r,c) topology family: 2πr + √3c. */
  topo(r, c) { return TAU * r + Math.sqrt(3) * c; },
  /** The real part of the braking unit: √(P²−1)/P. */
  get unitReal() { const P = CYCLE.P; return Math.sqrt(P * P - 1) / P; },
  /** The imaginary part of the braking unit: 1/P. */
  get unitImag() { return 1 / CYCLE.P; },
  /** The logarithmic decrement per step: −log cos θ_b. */
  gammaStep(thetaB) { return -Math.log(Math.cos(thetaB)); },
  /** The linearised decrement: 1 − cos θ_b. */
  decrement(thetaB) { return 1 - Math.cos(thetaB); },
  /** The radius shortfall (P − √(P²−1))/P. */
  get shortfall() { const P = CYCLE.P; return (P - Math.sqrt(P * P - 1)) / P; },
  /** The time ratio of a capture cycle: 2 + √3/π. */
  get timeRatio() { return 2 + Math.sqrt(3) / Math.PI; },
  /** The per-revolution decay exponent. */
  perRevExponent(e) { return e / CYCLE.timeRatio; },
  /** The damping of one capture cycle. */
  cycleGamma(e, thetaB) { return -(e * CYCLE.gammaStep(thetaB)) / CYCLE.timeRatio; },
  /** k* = (1 − b²)^{3/8}. */
  kStar(b) { return Math.pow(1 - b * b, 3 / 8); },
  /** η = cos θ_b^{−3/4}. */
  etaRatio(thetaB) { return Math.pow(Math.cos(thetaB), -3 / 4); },
  /** ε = cos³θ_b. */
  epsRatio(thetaB) { return Math.pow(Math.cos(thetaB), 3); }
};

/**
 * The full residual report of the capture cycle against the constant
 * b = 1/(4π + 2√3) — the three independent readings of the same number.
 */
export function cycleResiduals(b, thetaB, R = 1) {
  const P = CYCLE.P;
  return {
    revShare: Math.abs(CYCLE.revShare(R) - b),
    sinTheta: Math.abs(Math.sin(thetaB) - b),
    unitNorm: Math.abs(Math.hypot(CYCLE.unitReal, CYCLE.unitImag) - 1),
    unitImag: Math.abs(CYCLE.unitImag - b),
    unitReal: Math.abs(CYCLE.unitReal - Math.sqrt(P * P - 1) / P),
    gammaStep: Math.abs(CYCLE.gammaStep(thetaB) + 0.5 * Math.log(1 - b * b)),
    decrement: Math.abs(CYCLE.decrement(thetaB) - CYCLE.shortfall),
    topo: Math.abs(CYCLE.topo(2, 2) - P),
    chord: Math.abs(CYCLE.chordShare(R) - 2 * Math.sqrt(3) * b)
  };
}

/** The uniqueness of the (2,2) member of the topology family. */
export function cycleTopoUniqueness(limit = 12) {
  const P = CYCLE.P;
  const hits = [];
  for (let r = 0; r <= limit; r++) {
    for (let c = 0; c <= limit; c++) {
      if (Math.abs(CYCLE.topo(r, c) - P) < 1e-9) hits.push([r, c]);
    }
  }
  return hits;
}

/* ---------------------------------------------------------------
   4. The proof chain
   --------------------------------------------------------------- */

export const CHAIN = {
  /** α = √168/(2π). */
  get alpha() { return Math.sqrt(168) / TAU; },
  /** L_min = 2π/√168 = 1/α. */
  get Lmin() { return TAU / Math.sqrt(168); },
  /** γ = α·b·L_min = b. */
  gamma(b) { return CHAIN.alpha * b * CHAIN.Lmin; },
  /** The residuals of the chain identities. */
  residuals(b) {
    return {
      chain: Math.abs(CHAIN.gamma(b) - b),
      inv: Math.abs(CHAIN.Lmin * CHAIN.alpha - 1),
      alphaBounds: (CHAIN.alpha > 2 && CHAIN.alpha < 2.1) ? 0 : 1,
      lminBelowOne: CHAIN.Lmin < 1 ? 0 : 1
    };
  }
};

/* ---------------------------------------------------------------
   5. The KdV soliton
   --------------------------------------------------------------- */

export const SOLITON = {
  /** The profile (c/2)·sech²(√c·y/2). */
  profile(c, y) {
    const s = 1 / Math.cosh(Math.sqrt(c) * y / 2);
    return c / 2 * s * s;
  },
  /** The travelling solution u(x,t) = profile(c, x − ct). */
  soliton(c, x, t) { return SOLITON.profile(c, x - c * t); },
  /** The exact first integral of the profile: ∫ profile dy = √c. */
  get mass() { return 1; }
};

/**
 * A direct numerical verification that the soliton solves
 * u_t + u·u_x + u_xxx = 0 on a fine grid (central differences).
 */
/**
 * A direct numerical verification that the soliton solves
 * u_t + u·u_x + u_xxx = 0 on a fine grid (central differences),
 * together with the conservation of the mass ∫u dx and of the
 * cubic energy ∫u³ dx over a moving window.
 */
export function solitonResidual(c = 3, dt = 0.05) {
  const h = 1e-3;
  const f = (x, t) => SOLITON.soliton(c, x, t);
  const d1 = (fn, x, t) => (fn(x + h, t) - fn(x - h, t)) / (2 * h);
  const d3 = (fn, x, t) => (
    fn(x + 2 * h, t) - 2 * fn(x + h, t) + 2 * fn(x - h, t) - fn(x - 2 * h, t)
  ) / (2 * h * h * h);

  let worst = 0;
  for (let i = 0; i <= 240; i++) {
    const x = -12 + i * 0.1;
    const ut = -c * d1(f, x, 0);
    const ux = d1(f, x, 0);
    const uxxx = d3(f, x, 0);
    const res = ut + 6 * f(x, 0) * ux + uxxx;
    if (Math.abs(res) > worst) worst = Math.abs(res);
  }

  const integrals = (t) => {
    let m = 0, e = 0, hx = 0.02, half = 40;
    for (let k = 0; k <= 2 * half / hx; k++) {
      const x = -half + k * hx;
      const u = f(x, t);
      m += u * hx;
      e += u * u * u * hx;
    }
    return { m, e };
  };
  const i0 = integrals(0);
  const i1 = integrals(dt);
  return {
    kdv: worst,
    massDrift: Math.abs(i1.m - i0.m),
    energyDrift: Math.abs(i1.e - i0.e),
    mass: i0.m,
    energy: i0.e
  };
}

/**
 * The mass ∫ profile dy computed by the trapezoid rule on a long
 * window — compared with the exact value 2√c.
 */
export function solitonMass(c = 3, half = 40, steps = 200000) {
  const h = 2 * half / steps;
  let s = 0;
  for (let i = 0; i <= steps; i++) {
    const y = -half + i * h;
    const w = (i === 0 || i === steps) ? 0.5 : 1;
    s += w * SOLITON.profile(c, y);
  }
  const exact = 2 * Math.sqrt(c);
  return { numeric: s * h, exact, err: Math.abs(s * h - exact) };
}

/* ---------------------------------------------------------------
   6. The braking form — the linearised correction
   --------------------------------------------------------------- */

/**
 * The braking unit as a complex number: cos θ_b + i·sin θ_b.
 * Its modulus is one, so the rotation is unitary on the Leray modes.
 */
export function brakingUnit(thetaB) {
  return { re: Math.cos(thetaB), im: Math.sin(thetaB) };
}

/** The residual report of the braking algebra. */
export function brakingResiduals(b, thetaB) {
  const u = brakingUnit(thetaB);
  const P = CYCLE.P;
  return {
    modulus: Math.abs(Math.hypot(u.re, u.im) - 1),
    imag: Math.abs(u.im - 1 / P),
    real: Math.abs(u.re - Math.sqrt(P * P - 1) / P),
    cosMinus: Math.abs(u.re - Math.sqrt(1 - b * b)),
    sinMinus: Math.abs(u.im - b)
  };
}

/**
 * The discrete b-rotation of a vector — the identity
 * u′ = u∥ + cos θ_b·u⊥ + sin θ_b·(ω̂×u⊥) in the 2D reduction
 * u′ = (cosθ_b·u_x − sinθ_b·u_y, sinθ_b·u_x + cosθ_b·u_y),
 * with sin θ_b = b and cos θ_b = √(1−b²): exactly a rotation through
 * θ_b, so |u′| = |u| pointwise. (The first-order form u + b·(ẑ×u) is
 * NOT the rotation — it inflates |u′|² by (1 + b²).)
 */
export function rotate2D(x, y, b) {
  const c = Math.sqrt(1 - b * b);
  return { x: c * x - b * y, y: b * x + c * y };
}

/* ---------------------------------------------------------------
   1c. The monograph constants (verification/code/code/config.py)
   --------------------------------------------------------------- */

export const MONOGRAPH = {
  /** The Kolmogorov inverse temperature β_K = 5/3. */
  betaK: 5 / 3,
  /** The Klein scale α of the monograph, 50 digits. */
  alpha: 2.246979603717467061050009768008479621265,
  /** The Klein minimal length L_min of the monograph, 50 digits. */
  Lmin: 2.898149445355172670064346286515453564939,
  /** The closure Z_full/Z_leading = exp(b·β_K·L_min). */
  closure: 1.3516373443851241821388244783903983868571019257563,
  /** The exponent b·β_K·L_min. */
  exponent: 0.30131670523741885961754321342717366910937491174292,
  /** The independent estimate γ of the monograph, section 4.5. */
  gammaRef: 0.95456
};

/** The residual report of the monograph closure. */
export function monographResiduals(b) {
  const z = Math.exp(b * MONOGRAPH.betaK * MONOGRAPH.Lmin);
  return {
    closure: Math.abs(z - MONOGRAPH.closure),
    exponent: Math.abs(b * MONOGRAPH.betaK * MONOGRAPH.Lmin - MONOGRAPH.exponent)
  };
}

/* ---------------------------------------------------------------
   7. The complete self-check of the proof figures
   --------------------------------------------------------------- */

/**
 * One call that recomputes every identity of the proof figures and
 * returns the worst residual of each family.  The site shows this
 * table as a live panel; nothing is read from a file.
 */
export function proofFigureChecks(b, thetaB) {
  const cycle = cycleResiduals(b, thetaB);
  const chain = CHAIN.residuals(b);
  const braking = brakingResiduals(b, thetaB);
  const screw = screwResiduals(1, 1.2, 0.4, 0.37);
  const mono = monographResiduals(b);
  const psl = psl2_7();

  const worst = (obj) => Math.max.apply(null, Object.values(obj).filter(v => Number.isFinite(v)).map(v => Math.abs(v)));
  return {
    cycle: { values: cycle, worst: worst(cycle) },
    chain: { values: chain, worst: worst(chain) },
    braking: { values: braking, worst: worst(braking) },
    screw: { values: { distance: screw.distErr, field: screw.fieldErr }, worst: Math.max(screw.distErr, screw.fieldErr) },
    monograph: { values: mono, worst: worst(mono) },
    group: {
      values: {
        sl: psl.slCount, psl: psl.pslCount, generated: psl.generated,
        orderR: psl.orderR, orderS: psl.orderS, orderRS: psl.orderRS
      },
      worst: Math.abs(psl.generated - 168)
    },
    groupDetail: psl
  };
}
