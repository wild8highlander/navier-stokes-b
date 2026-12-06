/**
 * triad_lab console -- the dynamic anchor: Kirchhoff point-vortex dynamics.
 *
 * Three point vortices with time-dependent circulations Gamma_i(t) (the
 * E1 equations of TRX-13):
 *
 *   dz_k/dt = (i / 2 pi) sum_{j != k} Gamma_j (z_k - z_j) / |z_k - z_j|^2
 *
 * integrated by the classical RK4. This is the DYNAMIC check of the
 * breathing correction: on the ea = 0 slice the triad stays equilateral
 * and the accumulated rotation of the side z2-z1 equals
 * w0 * K(0, eg, psi) * T (gate L06 of the parent program).
 *
 * The Kirchhoff system is Hamiltonian; the conserved Hamiltonian
 *   H = -(1/2 pi) sum_{i<j} Gamma_i Gamma_j ln d_ij
 * is checked alongside the rotation: conservation is the harness that
 * proves the integrator itself, not only the law.
 */

/* ------------------------------------------------------------------ */
/* Minimal complex arithmetic (pairs [re, im])                         */
/* ------------------------------------------------------------------ */

export type Cx = [number, number];

const cAdd = (a: Cx, b: Cx): Cx => [a[0]! + b[0]!, a[1]! + b[1]!];
const cSub = (a: Cx, b: Cx): Cx => [a[0]! - b[0]!, a[1]! - b[1]!];
const cMul = (a: Cx, b: Cx): Cx => [a[0]! * b[0]! - a[1]! * b[1]!, a[0]! * b[1]! + a[1]! * b[0]!];
const cScale = (a: Cx, f: number): Cx => [a[0]! * f, a[1]! * f];
const cAbs = (a: Cx): number => Math.hypot(a[0], a[1]);
const IM: Cx = [0, 1];

/** dz_k/dt = (i/2pi) sum_{j!=k} Gamma_j (z_k - z_j)/|z_k - z_j|^2. */
export function rhs(z: Cx[], gam: number[]): Cx[] {
  const out: Cx[] = [];
  for (let k = 0; k < 3; k++) {
    let acc: Cx = [0, 0];
    for (let j = 0; j < 3; j++) {
      if (j === k) continue;
      const d = cSub(z[k]!, z[j]!);
      const r2 = d[0]! * d[0]! + d[1]! * d[1]!;
      // Gamma_j * d / |d|^2
      acc = cAdd(acc, [gam[j]! * (d[0]! / r2), gam[j]! * (d[1]! / r2)]);
    }
    out.push(cScale(cMul(IM, acc), 1 / (2 * Math.PI)));
  }
  return out;
}

export type KirchhoffRun = {
  /** Time nodes, uniform. */
  t: Float64Array;
  /** Positions per node: Z[node][vortex] = [re, im]. */
  Z: Cx[][];
  /** Circulations per node (sampled at the same nodes). */
  G: Float64Array[];
};

/**
 * RK4 integration with time-dependent circulations. `gammaFun(t)` is
 * evaluated at the stage times exactly like the parent program.
 */
export function integrate(
  z0: Cx[],
  gammaFun: (t: number) => number[],
  tEnd: number,
  dt: number,
): KirchhoffRun {
  const n = Math.round(tEnd / dt);
  const t = new Float64Array(n + 1);
  const Z: Cx[][] = new Array(n + 1);
  const G: Float64Array[] = new Array(n + 1);
  let z = z0.map((c) => [c[0]!, c[1]!] as Cx);
  Z[0] = z.map((c) => [c[0]!, c[1]!] as Cx);
  G[0] = Float64Array.from(gammaFun(0));
  for (let i = 0; i < n; i++) {
    const t0 = i * dt;
    const k1 = rhs(z, gammaFun(t0));
    const k2 = rhs(
      z.map((c, v) => cAdd(c, cScale(k1[v]!, 0.5 * dt))),
      gammaFun(t0 + 0.5 * dt),
    );
    const k3 = rhs(
      z.map((c, v) => cAdd(c, cScale(k2[v]!, 0.5 * dt))),
      gammaFun(t0 + 0.5 * dt),
    );
    const k4 = rhs(
      z.map((c, v) => cAdd(c, cScale(k3[v]!, dt))),
      gammaFun(t0 + dt),
    );
    z = z.map(
      (c, v) =>
        cAdd(c, [
          (dt / 6) *
            (k1[v]![0]! + 2 * k2[v]![0]! + 2 * k3[v]![0]! + k4[v]![0]!),
          (dt / 6) *
            (k1[v]![1]! + 2 * k2[v]![1]! + 2 * k3[v]![1]! + k4[v]![1]!),
        ] as Cx),
    );
    t[i + 1] = t0 + dt;
    Z[i + 1] = z.map((c) => [c[0]!, c[1]!] as Cx);
    G[i + 1] = Float64Array.from(gammaFun(t0 + dt));
  }
  return { t, Z, G };
}

/** Equilateral triad of circumradius R = a/sqrt(3), one vortex per 120 deg. */
export function equilateral(a = 1, phase = 0): [Cx, Cx, Cx] {
  const R = a / Math.sqrt(3);
  return [0, 1, 2].map((k) => {
    const ang = phase + (k * 2 * Math.PI) / 3;
    return [R * Math.cos(ang), R * Math.sin(ang)] as Cx;
  }) as [Cx, Cx, Cx];
}

/**
 * Unwrapped orientation angle of the side z2 - z1. The center of vorticity
 * is NOT used (it is singular when Gamma_tot(t) = 0).
 */
export function orientationAngle(Z: Cx[][]): Float64Array {
  const out = new Float64Array(Z.length);
  let prev = 0;
  for (let i = 0; i < Z.length; i++) {
    const side = cSub(Z[i]![1]!, Z[i]![0]!);
    const ang = Math.atan2(side[1]!, side[0]!);
    let d = ang - prev;
    while (d > Math.PI) d -= 2 * Math.PI;
    while (d < -Math.PI) d += 2 * Math.PI;
    prev = i === 0 ? ang : prev + d;
    out[i] = prev;
  }
  return out;
}

/**
 * Worst relative side deviation over the run: max over time of
 * (max side - min side)/mean side. A breathing Gamma_i(t) keeps the triad
 * equilateral only in the mean; the deviation is the honesty meter.
 */
export function sideDeviation(Z: Cx[][]): number {
  let worst = 0;
  for (const z of Z) {
    const s = [
      cAbs(cSub(z[1]!, z[2]!)),
      cAbs(cSub(z[2]!, z[0]!)),
      cAbs(cSub(z[0]!, z[1]!)),
    ];
    const mean = (s[0]! + s[1]! + s[2]!) / 3;
    const dev = (Math.max(...s) - Math.min(...s)) / mean;
    if (dev > worst) worst = dev;
  }
  return worst;
}

/** Hamiltonian H = -(1/2pi) sum_{i<j} Gamma_i Gamma_j ln d_ij. */
export function hamiltonian(z: Cx[], gam: number[]): number {
  let acc = 0;
  for (let i = 0; i < 3; i++) {
    for (let j = i + 1; j < 3; j++) {
      const d = cAbs(cSub(z[i]!, z[j]!));
      acc += gam[i]! * gam[j]! * Math.log(d);
    }
  }
  return -acc / (2 * Math.PI);
}

/** Accumulated rotation of the side over the run divided by the elapsed time. */
export function measuredRotation(run: KirchhoffRun): number {
  const ang = orientationAngle(run.Z);
  return (ang[ang.length - 1]! - ang[0]!) / run.t[run.t.length - 1]!;
}

/**
 * The L06 dynamic gate construction: base circulations [1, 1, -0.6]
 * breathing with amplitude eps on the total, the third vortex shifted by
 * pi/2; the breathing period Tb = 76/3 (20 min in time units a^2/G1).
 * K is evaluated on the ea = 0 slice where it is exactly 1 -- the dynamic
 * anchor of the unified correction.
 */
export function l06Construction(eps = 0.7): { gammaFun: (t: number) => number[]; period: number } {
  const period = 76 / 3;
  const base = [1, 1, -0.6];
  return {
    period,
    gammaFun: (t: number) => {
      const m1 = 1 + eps * Math.cos((2 * Math.PI * t) / period);
      const m2 = 1 + eps * Math.cos((2 * Math.PI * t) / period - Math.PI / 2);
      return [base[0]! * m1, base[1]! * m1, base[2]! * m2];
    },
  };
}
