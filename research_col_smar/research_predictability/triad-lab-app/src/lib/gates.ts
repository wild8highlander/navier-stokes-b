/**
 * triad_lab console -- the self-verification battery.
 *
 * The discipline of the parent program is carried into the console: bands
 * are DECLARED here, before any run, and are never edited after it. A gate
 * that cannot be computed does not pretend: it reports SKIP with the
 * reason. INFO gates record observations without a verdict.
 *
 * L01..L19  the registered laws and plumbing of the chain;
 * L20..L29  the unified theory (closed moments, exact range, Jensen
 *           orders, the bridge, the horizon closure, the value axis, the
 *           phase ensemble, the period recovery, Popoviciu);
 * B1..B5    the universal b-correction protocol;
 * E01..E06  the empirical gates: honest SKIP in the browser (real
 *           archives cannot be fetched here, and faking them is forbidden).
 */

import {
  ANCHOR_N3_OMEGA,
  ANCHOR_TRX_OMEGA,
  B_STAR,
  C_K,
  C_STAR,
  COS_THETA_B,
  THETA_B,
} from "./constants.ts";
import {
  gaugeAmplitude,
  gammaBreathing,
  isAdmissible,
  jensenGap,
  kPulsation,
  kQuadrature,
  kUnified,
  lagrangeOmega,
  ngonOmega,
  omegaJensenRel,
  piArgmax,
  piMax,
  piSpectrum,
  tComp,
  InadmissibleError,
} from "./laws.ts";
import { NO_BREATHING, TriadState, fitBreathing, type Breathing } from "./state.ts";
import { evaluate, omegaEffRange } from "./chain.ts";
import { cycleMoments, cycleMomentsQuadrature, cycleRange, popoviciuCheck } from "./cycle.ts";
import { jensenBiasExact, jensenBiasMC, jensenBiasSeries, jensenScaleExact } from "./jensen.ts";
import { horizon, horizonNumeric, piHorizonChain, triadToBarrier } from "./bridge.ts";
import {
  bBraking,
  bDivergence,
  bPropagate,
  bRotationOmega,
  applyMatrix,
  rodriguesMatrix,
  rodriguesRotate,
  rotationInvariants,
  determinant3,
} from "./bprotocol.ts";
import { equilateral, integrate, l06Construction, orientationAngle, sideDeviation } from "./kirchhoff.ts";
import {
  alphaNeedFromCv2,
  phaseEnsembleTalagrand,
  periodScan,
  phaseValueCoupling,
  valueCurve,
} from "./ensemble.ts";
import { addPeakNoise, detectTriad, syntheticSnapshot } from "./detect.ts";
import { demoStack } from "./stack.ts";
import { ResidualRidge, features, physicsRotation, rmse } from "./ml.ts";
import { DECLARED_SEED, makeGaussian, makeRng } from "./rng.ts";

export type GateStatus = "PASS" | "FAIL" | "SKIP" | "INFO";

export type Gate = {
  id: string;
  title: string;
  tier: string;
  status: GateStatus;
  value: string;
  band: string;
};

/* The bands, declared before any run and never edited after one. */
export const BANDS = {
  L01: 1e-12,
  L02: 1e-12,
  L03_exact: 1e-15,
  L03_series: 3e-12,
  L04_threshold: 1e-14,
  L05_trx: 5e-7,
  L05_rel: 1e-14,
  L06_side: 1e-7,
  L06_rot: 1e-7,
  L07_center_cells: 0.5,
  L07_gamma_rel: 0.03,
  L07_a_rel: 0.01,
  L08_fd: 1e-4,
  L08_mc_ratio: [0.9, 1.2] as const,
  L08_scale_ratio: [3.5, 5.5] as const,
  L09_argmax: 1e-6,
  L09_value: 1e-12,
  L10_dlnK: 0.05,
  L11_rmse_drop: 0.9,
  L14_fit: 1e-10,
  L17_center_cells: 0.5,
  L17_gamma_rel: 0.06,
  L17_a_rel: 0.02,
  L17_noise_frac: 0.02,
  L18_w_eff: 0.05,
  L18_params: 0.05,
  L18_psi: 0.1,
  L19_slope: 0.5,
  L19_stability: 1.1,
  L20_dev: 1e-12,
  L21_dev: 1e-12,
  L22_grid: 1e-9,
  L22_slice: 1e-12,
  L23_rel2: 5e-3,
  L23_rel3: 5e-4,
  L23_mc: [0.99, 1.01] as const,
  L23_scale: [4.0, 4.3] as const,
  L24_dev: 1e-12,
  L25_quad: 1e-6,
  L25_argmax: 1e-9,
  L25_value: 1e-12,
  L26_v_axis: 1e-4,
  L27_chi2: 2.0,
  L27_det: 0.48,
  L28_period: 0.02,
  L28_params: 0.05,
  L28_noise_r2: 0.25,
  L29_viol: 0,
  B_digits: 2e-16,
  B_rotation: 1e-12,
  B_identity: 1e-18,
} as const;

const g = (
  id: string,
  title: string,
  tier: string,
  ok: boolean | GateStatus,
  value: string,
  band: string,
): Gate => ({
  id,
  title,
  tier,
  status: typeof ok === "boolean" ? (ok ? "PASS" : "FAIL") : ok,
  value,
  band,
});

function exp(v: number): string {
  return v.toExponential(1);
}

/* ------------------------------------------------------------------ */
/* Registered laws                                                     */
/* ------------------------------------------------------------------ */

export function L01(): Gate {
  const dev = Math.max(
    ...Array.from({ length: 20 }, (_, i) => {
      const e = (i * 0.95) / 19;
      return Math.abs(kPulsation(e) / kQuadrature(e) - 1);
    }),
  );
  return g(
    "L01",
    "lemma D: (1-ea^2)^(-3/2) == the phase average",
    "registered",
    dev <= BANDS.L01,
    exp(dev),
    `<= ${BANDS.L01.toExponential(0)} rel., 20 points ea in [0; 0.95]`,
  );
}

export function L02(): Gate {
  let dev = 0;
  for (const ea of [0, 0.1, 0.3, 0.6, 0.9]) {
    for (const eg of [0, 0.35, 0.7, 1.044]) {
      for (const psi of [0, 0.7, Math.PI / 2, Math.PI, -2]) {
        dev = Math.max(dev, Math.abs(kUnified(ea, eg, psi) / kQuadrature(ea, eg, psi) - 1));
      }
    }
  }
  return g(
    "L02",
    "the unified correction K(ea, eg, psi) == quadrature",
    "provisional",
    dev <= BANDS.L02,
    exp(dev),
    `<= ${BANDS.L02.toExponential(0)} rel., 100 points`,
  );
}

export function L03(): Gate {
  let ex = 0;
  for (const eg of [0, 0.4, 1.044, 3]) {
    for (const psi of [0, 1, Math.PI]) ex = Math.max(ex, Math.abs(kUnified(0, eg, psi) - 1));
  }
  for (const ea of [0.1, 0.5, 0.9]) {
    for (const psi of [0, 1]) {
      ex = Math.max(ex, Math.abs(kUnified(ea, 0, psi) - kPulsation(ea)));
    }
  }
  const ea = 1e-3;
  const ser = Math.abs(kPulsation(ea) - 1 - 1.5 * ea ** 2);
  const ea2 = 1e-6;
  const first = Math.abs(kUnified(ea2, 0.7, 0) - 1) <= ea2 * (0.7 + 2 * ea2);
  const st = TriadState.equilateral(1, [1, 1, -0.6]);
  const r = evaluate(st.gammaTot, st.a, { ea: 0, eg: 0, psi: 0, source: "declared" }, 0);
  const chainOk = r.K === 1 && r.omegaEff === r.omega0;
  const ok = ex <= BANDS.L03_exact && ser <= BANDS.L03_series && first && chainOk;
  return g(
    "L03",
    "off-test: breathing -> 0 => correction -> 1",
    "registered",
    ok,
    `exact ${exp(ex)}; series ${exp(ser)}; 1st order ${first}; chain K==1 ${chainOk}`,
    `exact slices <= ${BANDS.L03_exact.toExponential(0)}; series <= ${BANDS.L03_series.toExponential(0)}`,
  );
}

export function L04(): Gate {
  let viol = 0;
  for (let i = 0; i < 200; i++) {
    const c = 0.05 + (i * (6.0 - 0.05)) / 199;
    if (isAdmissible(c) !== (gaugeAmplitude(c) < 1)) viol++;
  }
  const thr = Math.abs(gaugeAmplitude(C_STAR) - 1);
  let raised = 0;
  for (const c of [0.5, 1.0, 2.0]) {
    for (const fn of [(e: number) => kPulsation(e), () => tComp(3, c)]) {
      try {
        fn(gaugeAmplitude(c));
      } catch (err) {
        if (err instanceof InadmissibleError) raised++;
      }
    }
  }
  kPulsation(gaugeAmplitude(2.5));
  tComp(3, 2.5);
  const state = TriadState.equilateral(1, [1, 1, -0.6]);
  const r = evaluate(state.gammaTot, state.a, { ea: gaugeAmplitude(1), eg: 0, psi: 0, source: "gauge" }, 0);
  const gateOk = r.status === "INADMISSIBLE" && r.omegaEff === null;
  const ok = viol === 0 && thr <= BANDS.L04_threshold && raised === 6 && gateOk;
  return g(
    "L04",
    "the admissibility gate: eps<1 <=> C>pi ln 2; outside, the laws refuse",
    "registered",
    ok,
    `violations ${viol}/200; eps(C*)-1 = ${exp(thr)}; refusals ${raised}/6; chain at C=1: ${r.status}`,
    `0 violations; |eps(C*)-1| <= ${BANDS.L04_threshold.toExponential(0)}; 6/6 refusals; INADMISSIBLE`,
  );
}

export function L05(): Gate {
  const d1 = Math.abs(lagrangeOmega(1.4, 1.0) - ANCHOR_TRX_OMEGA);
  const d2 = Math.abs(ngonOmega(1.0, 1.0, 3) - ANCHOR_N3_OMEGA);
  const R = 0.8;
  const d3 = Math.abs(lagrangeOmega(3.0, Math.sqrt(3) * R) / ngonOmega(1.0, R, 3) - 1);
  const ok = d1 <= BANDS.L05_trx && d2 <= BANDS.L05_rel && d3 <= BANDS.L05_rel;
  return g(
    "L05",
    "anchors: 0.222817 (TRX-13), 1/(2 pi) (polyvortex N=3), the N=3 agreement",
    "registered",
    ok,
    `${exp(d1)}; ${exp(d2)}; ${exp(d3)}`,
    `${BANDS.L05_trx.toExponential(0)}; ${BANDS.L05_rel.toExponential(0)}; ${BANDS.L05_rel.toExponential(0)}`,
  );
}

export function L06(): Gate {
  const cyc = 4;
  const { gammaFun, period } = l06Construction(0.7);
  const Tb = period;
  const run = integrate(equilateral(1.0), gammaFun, cyc * Tb, Tb / 2000);
  const ang = orientationAngle(run.Z);
  const rot = ang[ang.length - 1]! - ang[0]!;
  const pred =
    lagrangeOmega(1.4, 1.0) * kUnified(0.0, 1.044, -0.29) * cyc * Tb;
  const rel = Math.abs(rot - pred) / pred;
  const side = sideDeviation(run.Z);
  const ok = side <= BANDS.L06_side && rel <= BANDS.L06_rot;
  return g(
    "L06",
    "Kirchhoff dynamics with breathing Gamma_i(t): K(ea=0)=1, the triad stays equilateral",
    "registered",
    ok,
    `side ${exp(side)}; rotation ${rot.toFixed(6)} vs ${pred.toFixed(6)}, rel ${exp(rel)}`,
    `side <= ${BANDS.L06_side.toExponential(0)}; rotation <= ${BANDS.L06_rot.toExponential(0)} (4 cycles, RK4)`,
  );
}

export function L07(): Gate {
  const xy: Array<[number, number]> = [
    [50, 60],
    [80, 60],
    [65, 86],
  ];
  const gamma = [1.0, 1.0, -0.6];
  const snap = syntheticSnapshot(xy, gamma);
  const res = detectTriad(snap);
  if (!res.ok || !res.state) return g("L07", "the detector: snapshot -> triad (synthetic)", "plumbing", false, res.reason, "");
  const st = res.state;
  const perm = xy.map((p) => {
    let bi = 0;
    let bd = Infinity;
    st.xy.forEach((q, i) => {
      const d = Math.hypot(q[0]! - p[0]!, q[1]! - p[1]!);
      if (d < bd) {
        bd = d;
        bi = i;
      }
    });
    return bi;
  });
  const cen = Math.max(...perm.map((p, i) => Math.hypot(st.xy[p]![0]! - xy[i]![0]!, st.xy[p]![1]! - xy[i]![1]!)));
  const gam = Math.max(...perm.map((p, i) => Math.abs(st.gamma[p]! - gamma[i]!) / Math.abs(gamma[i]!)));
  const sides = [0, 1, 2].map((i) => Math.hypot(xy[i]![0]! - xy[(i + 1) % 3]![0]!, xy[i]![1]! - xy[(i + 1) % 3]![1]!));
  const aTrue = sides.reduce((s, v) => s + v, 0) / 3;
  const aRel = Math.abs(st.a - aTrue) / aTrue;
  const ok = cen <= BANDS.L07_center_cells && gam <= BANDS.L07_gamma_rel && aRel <= BANDS.L07_a_rel && st.signPattern === "++-";
  return g(
    "L07",
    "the detector: snapshot -> triad (synthetic, Gaussian spots)",
    "plumbing",
    ok,
    `center ${cen.toFixed(3)} cells; Gamma ${exp(gam)}; a ${exp(aRel)}; signs ${st.signPattern}`,
    `center <= ${BANDS.L07_center_cells} cells; Gamma <= ${BANDS.L07_gamma_rel}; a <= ${BANDS.L07_a_rel}; signs "++-"`,
  );
}

export function L08(): Gate {
  const f = (x: number[]) => x[0]! / (2 * Math.PI * x[1]! ** 2);
  const G0 = 1.4;
  const a0 = 1.0;
  const w0 = f([G0, a0]);
  const s = 0.05;
  const fd = jensenGap(f, [G0, a0], [
    [0.02 ** 2, 0],
    [0, (s * a0) ** 2],
  ]) / w0;
  const cf = omegaJensenRel(s);
  const dFd = Math.abs(fd / cf - 1);
  const gauss = makeGaussian(DECLARED_SEED);
  const mc = (sig: number) => {
    const n = 4_000_000;
    let acc = 0;
    for (let i = 0; i < n; i++) acc += G0 / (2 * Math.PI * (a0 * (1 + sig * gauss())) ** 2);
    return acc / n / w0 - 1;
  };
  const b1 = mc(0.05);
  const b2 = mc(0.1);
  const rMc = b1 / cf;
  const rSc = b2 / b1;
  const [lo, hi] = BANDS.L08_mc_ratio;
  const [slo, shi] = BANDS.L08_scale_ratio;
  const ok = dFd <= BANDS.L08_fd && lo <= rMc && rMc <= hi && slo <= rSc && rSc <= shi;
  return g(
    "L08",
    "the Jensen layer (P7 M7): the snapshot noise shifts w by 3(sigma_a/a)^2",
    "registered",
    ok,
    `FD/closed-1 = ${exp(dFd)}; MC/closed = ${rMc.toFixed(3)}; bias(0.10)/bias(0.05) = ${rSc.toFixed(2)}`,
    `FD <= ${BANDS.L08_fd.toExponential(0)}; MC/closed in [${lo}, ${hi}]; scale in [${slo}, ${shi}] (theory 4)`,
  );
}

export function L09(): Gate {
  const ks = 4.0;
  const f = (k: number) => piSpectrum(k, ks);
  const gr = (Math.sqrt(5) - 1) / 2;
  let lo = 0;
  let hi = ks;
  for (let i = 0; i < 200; i++) {
    const c = hi - gr * (hi - lo);
    const d = lo + gr * (hi - lo);
    if (f(c) > f(d)) hi = d;
    else lo = c;
  }
  const kmax = 0.5 * (lo + hi);
  const dArg = Math.abs(kmax - piArgmax(ks)) / ks;
  const dVal = Math.abs(f(piArgmax(ks)) / piMax(ks) - 1);
  const dZero = Math.abs(f(ks));
  const ok = dArg <= BANDS.L09_argmax && dVal <= BANDS.L09_value && dZero <= BANDS.L09_value;
  return g(
    "L09",
    "the Pi laws: argmax=(8/27)k*, max=(4/9)k*, Pi(k*)=0",
    "registered",
    ok,
    `${exp(dArg)}; ${exp(dVal)}; ${exp(dZero)}`,
    `${BANDS.L09_argmax.toExponential(0)}; ${BANDS.L09_value.toExponential(0)}; ${BANDS.L09_value.toExponential(0)}`,
  );
}

/* ------------------------------------------------------------------ */
/* Plumbing                                                            */
/* ------------------------------------------------------------------ */

export function L10(): Gate {
  const s = demoStack();
  const res = s.chain();
  const sm = s.smoothness(64);
  const bad = demoStack(1.05).chain().at(-1)!.status;
  const ok =
    res.every((r) => r.status === "OK") && sm.ok && (sm.maxDlnK ?? Infinity) <= BANDS.L10_dlnK && bad === "INADMISSIBLE";
  return g(
    "L10",
    "the vertical stack 850/500/250: admissible at every level, smooth ln K",
    "provisional",
    ok,
    `max|dlnK| = ${(sm.maxDlnK ?? NaN).toFixed(4)}; level with ea=1.05 -> ${bad}`,
    `max|d ln K| <= ${BANDS.L10_dlnK} on 64 levels; the sense of "smooth" is the console's`,
  );
}

export function L11(): Gate {
  const uniform = makeRng(DECLARED_SEED);
  const gauss = makeGaussian(DECLARED_SEED ^ 0x5eed);
  const nextUniform = (lo: number, hi: number) => lo + (hi - lo) * uniform();
  const n = 600;
  const X: number[][] = [];
  const yp: number[] = [];
  for (let i = 0; i < n; i++) {
    const a = nextUniform(0.8, 1.4);
    const jitter = () => gauss() * 0.03 * a;
    const h = (a * Math.sqrt(3)) / 2;
    const xy: Array<[number, number]> = [
      [-a / 2 + jitter(), 0 + jitter()],
      [a / 2 + jitter(), 0 + jitter()],
      [0 + jitter(), h + jitter()],
    ];
    const scale = nextUniform(0.8, 1.2);
    const st = new TriadState(xy, [1.0 * scale, 1.0 * scale, -0.6 * scale]);
    const br: Breathing = { ea: nextUniform(0.05, 0.6), eg: nextUniform(0, 0.8), psi: nextUniform(-3, 3), source: "declared" };
    X.push(features(st, br));
    yp.push(physicsRotation(st, br, 10.0) ?? NaN);
  }
  const injected = (x: number[]) => 0.15 * x[2]! + 0.05 * x[3]! - 0.02 * x[4]!;
  const y = X.map((x, i) => yp[i]! + injected(x) + gauss() * 1e-3);
  const tr = { X: X.slice(0, 450), yTrue: y.slice(0, 450), yPhys: yp.slice(0, 450), provenance: "synthetic" as const };
  const te = { X: X.slice(450), yTrue: y.slice(450), yPhys: yp.slice(450), provenance: "synthetic" as const };
  const model = new ResidualRidge(1e-6).fit(tr);
  const ePhys = rmse(yp.slice(450), y.slice(450));
  const eMl = rmse(model.predict(te.X, te.yPhys), te.yTrue);
  const drop = 1 - eMl / ePhys;
  const ok = drop >= BANDS.L11_rmse_drop;
  return g(
    "L11",
    `the ML wiring: ResidualRidge returns the injected residual  [${tr.provenance.toUpperCase()}]`,
    "plumbing",
    ok,
    `RMSE physics ${ePhys.toFixed(4)} -> +ML ${eMl.toFixed(4)} (drop ${(drop * 100).toFixed(1)}%)`,
    `RMSE drop >= ${BANDS.L11_rmse_drop * 100}% on the holdout; skill is NOT claimed`,
  );
}

export function L12(): Gate {
  return g(
    "L12",
    "cross-check with the polyvortex archive (formulas + the W7 T_comp table)",
    "registered",
    "SKIP",
    "the polyvortex archive is not attached in the browser",
    "the parent repository runs it where the archive lives",
  );
}

export function L13(): Gate {
  return g(
    "L13",
    "the P7 hook: gates V43..V58 (fast)",
    "registered",
    "SKIP",
    "the P7 archive is not attached in the browser",
    "the parent repository runs it where the archive lives",
  );
}

export function L14(): Gate {
  const t = [0, 1.3, 2.9, 4.4, 6.1, 7.7, 9.0, 11.5, 13.2, 15.8, 18.1, 21.0];
  const P = 24.0;
  const om = (2 * Math.PI) / P;
  const [ea, eg, psi] = [0.37, 0.52, 0.8];
  const thA = 0.4;
  const a = t.map((ti) => 1.7 * (1 + ea * Math.cos(om * ti - thA)));
  const gamma = t.map((ti) => 1.4 * (1 + eg * Math.cos(om * ti - thA - psi)));
  const b = fitBreathing(t, a, gamma, P);
  const dev = Math.max(Math.abs(b.ea - ea), Math.abs(b.eg - eg), Math.abs(b.psi - psi));
  return g(
    "L14",
    "breathing from a series of snapshots (least squares) recovers (ea, eg, psi)",
    "plumbing",
    dev <= BANDS.L14_fit,
    exp(dev),
    `<= ${BANDS.L14_fit.toExponential(0)} (no noise, 12 snapshots/cycle)`,
  );
}

export function L15(): Gate {
  const { eg, psi } = gammaBreathing([1, 1, -0.6], 0.7, [0, 0, Math.PI / 2]);
  return g(
    "L15",
    "observation: in the TRX-13 preset Gamma_tot(t) is negative on part of the cycle",
    "observation",
    "INFO",
    `eg_eff = ${eg.toFixed(3)} > 1; min Gamma_tot/mean = ${(1 - eg).toFixed(3)}; psi = ${psi.toFixed(3)}`,
    "no verdict: the triad rotation changes sign for a moment",
  );
}

export function L16(): Gate {
  const st = TriadState.equilateral(1, [1, 1, -0.6]);
  const br: Breathing = { ea: 0.3, eg: 0.2, psi: 0.3, source: "declared" };
  const { min, max, illConditioned } = omegaEffRange(st.gammaTot, st.a, br);
  const pt = evaluate(st.gammaTot, st.a, br, 0).omegaEff!;
  return g(
    "L16",
    "observation: one snapshot at an unknown phase gives an INTERVAL of w_eff, not a number",
    "observation",
    "INFO",
    `[${min.toFixed(4)}; ${max.toFixed(4)}] (width x${(max / min).toFixed(2)}); value at a_snapshot = a0: ${pt.toFixed(4)}; ill=${illConditioned}`,
    "no verdict",
  );
}

export function L17(): Gate {
  const xy: Array<[number, number]> = [
    [50.37, 60.81],
    [80.64, 59.52],
    [65.23, 86.17],
  ];
  const gamma = [1.0, 1.0, -0.6];
  const sides = [0, 1, 2].map((i) => Math.hypot(xy[i]![0]! - xy[(i + 1) % 3]![0]!, xy[i]![1]! - xy[(i + 1) % 3]![1]!));
  const aTrue = sides.reduce((s, v) => s + v, 0) / 3;
  let fails = 0;
  const worst = { cen: 0, gam: 0, a: 0 };
  for (let seed = DECLARED_SEED; seed < DECLARED_SEED + 5; seed++) {
    const snap = addPeakNoise(syntheticSnapshot(xy, gamma), BANDS.L17_noise_frac, seed);
    const res = detectTriad(snap);
    if (!res.ok || !res.state || res.state.signPattern !== "++-") {
      fails++;
      continue;
    }
    const st = res.state;
    const perm = xy.map((p) => {
      let bi = 0;
      let bd = Infinity;
      st.xy.forEach((q, i) => {
        const d = Math.hypot(q[0]! - p[0]!, q[1]! - p[1]!);
        if (d < bd) {
          bd = d;
          bi = i;
        }
      });
      return bi;
    });
    worst.cen = Math.max(worst.cen, ...perm.map((p, i) => Math.hypot(st.xy[p]![0]! - xy[i]![0]!, st.xy[p]![1]! - xy[i]![1]!)));
    worst.gam = Math.max(worst.gam, ...perm.map((p, i) => Math.abs(st.gamma[p]! - gamma[i]!) / Math.abs(gamma[i]!)));
    worst.a = Math.max(worst.a, Math.abs(st.a - aTrue) / aTrue);
  }
  const ok =
    fails === 0 && worst.cen <= BANDS.L17_center_cells && worst.gam <= BANDS.L17_gamma_rel && worst.a <= BANDS.L17_a_rel;
  return g(
    "L17",
    "the detector, hard mode: centers between grid nodes + 2% peak noise (5 seeds, worst)",
    "plumbing",
    ok,
    `failures ${fails}/5; center ${worst.cen.toFixed(3)} cells; Gamma ${(worst.gam * 100).toFixed(1)}%; a ${(worst.a * 100).toFixed(2)}%`,
    `center <= ${BANDS.L17_center_cells} cells; Gamma <= ${BANDS.L17_gamma_rel}; a <= ${BANDS.L17_a_rel}; 0 failures (synthetic)`,
  );
}

export function L18(): Gate {
  const P = 24.0;
  const per = 8;
  const [ea, eg, psi] = [0.37, 0.52, 0.8];
  const [a0, G0] = [1.7, 1.4];
  const om = (2 * Math.PI) / P;
  const t = Array.from({ length: 2 * per }, (_, i) => i * (P / per));
  const gauss = makeGaussian(DECLARED_SEED);
  const a = t.map((ti) => a0 * (1 + ea * Math.cos(om * ti)) + gauss() * 0.01 * a0);
  const gamma = t.map((ti) => G0 * (1 + eg * Math.cos(om * ti - psi)) + gauss() * 0.005 * G0);
  const br = fitBreathing(t, a, gamma, P);
  const st = TriadState.equilateral(a0, [G0 / 3, G0 / 3, G0 / 3]);
  const rTrue = evaluate(st.gammaTot, st.a, { ea, eg, psi, source: "declared" }, 0);
  const rMeas = evaluate(st.gammaTot, st.a, br, 0);
  const rel = Math.abs(rMeas.omegaEff! / rTrue.omegaEff! - 1);
  const dEa = Math.abs(br.ea - ea);
  const dEg = Math.abs(br.eg - eg);
  const dPsi = Math.abs(((br.psi - psi + Math.PI) % (2 * Math.PI)) - Math.PI);
  const nb = evaluate(st.gammaTot, st.a, NO_BREATHING, 0).status === "NO_BREATHING";
  const ok =
    rMeas.status === "OK" && br.source === "measured" && rel <= BANDS.L18_w_eff && Math.max(dEa, dEg) <= BANDS.L18_params && dPsi <= BANDS.L18_psi && nb;
  return g(
    "L18",
    "measured breathing: snapshots with noise -> fit -> w_eff (the README pipeline)",
    "plumbing",
    ok,
    `ea ${br.ea.toFixed(4)} (dev ${dEa.toFixed(4)}); eg ${br.eg.toFixed(4)} (dev ${dEg.toFixed(4)}); psi ${br.psi.toFixed(3)} (dev ${dPsi.toFixed(3)}); w_eff meas/truth-1 = ${(rel * 100).toFixed(2)}%; refusal without a series: NO_BREATHING=${nb}`,
    `w_eff <= ${BANDS.L18_w_eff}; (ea, eg) <= ${BANDS.L18_params}; psi <= ${BANDS.L18_psi} rad; noise a 1%, Gamma 0.5%; 16 snapshots/2 cycles (synthetic)`,
  );
}

export function L19(): Gate {
  const s = demoStack();
  const k32 = s.kSlopeMax(32);
  const k64 = s.kSlopeMax(64);
  const k128 = s.kSlopeMax(128);
  const stable = k64 <= BANDS.L19_stability * k32 && k128 <= BANDS.L19_stability * k64;
  const okStack = stable && k128 <= BANDS.L19_slope;
  const ctrl = demoStack(0.3, true);
  const c128 = ctrl.kSlopeMax(128);
  const discriminated = c128 > BANDS.L19_slope;
  const ok = okStack && discriminated;
  return g(
    "L19",
    "the stack: smooth = a stable slope of ln K over ln p; the jump is cut by the control",
    "provisional",
    ok,
    `kappa(32)=${k32.toFixed(4)}; kappa(64)=${k64.toFixed(4)}; kappa(128)=${k128.toFixed(4)}; stable ${stable}; jump control: kappa(128)=${c128.toFixed(2)} -> cut ${discriminated}`,
    `kappa(128) <= ${BANDS.L19_slope}; kappa(2N) <= ${BANDS.L19_stability}*kappa(N); the control must fail`,
  );
}

/* ------------------------------------------------------------------ */
/* The unified theory                                                  */
/* ------------------------------------------------------------------ */

export function L20(): Gate {
  let worst = 0;
  for (let N = 2; N <= 12; N++) {
    for (const [ea, eg, psi] of [
      [0.3, 0.2, 0.5],
      [0.5, 0.6, 1.0],
      [0.7, 0.0, 0.0],
    ]) {
      const n = 1 << 14;
      let acc = 0;
      for (let i = 0; i < n; i++) {
        const phi = (2 * Math.PI * i) / n;
        const R = 1 + ea * Math.cos(phi);
        acc += ngonOmega(1 + eg * Math.cos(phi - psi), R, N);
      }
      const ref = ngonOmega(1.0, 1.0, N) * kUnified(ea, eg, psi);
      worst = Math.max(worst, Math.abs(acc / n / ref - 1));
    }
  }
  const off = Math.abs(kUnified(0.0, 0.6, 1.0) - 1);
  const ok = worst <= BANDS.L20_dev && off === 0;
  return g(
    "L20",
    "N-independence of the breathing correction: K_N = K for N=2..12",
    "registered",
    ok,
    `max dev ${exp(worst)}; off-test ea=0 -> K=1: ${exp(off)}`,
    `<= ${BANDS.L20_dev.toExponential(0)} rel., 33 points; off-test exact`,
  );
}

export function L21(): Gate {
  let worst = 0;
  for (const ea of [0.1, 0.37, 0.6, 0.9]) {
    for (const eg of [0, 0.52, 0.8, 1.0]) {
      for (const psi of [0, 0.8, Math.PI]) {
        const m = cycleMoments(ea, eg, psi);
        const q = cycleMomentsQuadrature(ea, eg, psi);
        worst = Math.max(worst, Math.abs(m.mean / q.mean - 1), Math.abs(m.meanSq / q.meanSq - 1), Math.abs(m.std / q.std - 1));
      }
    }
  }
  return g(
    "L21",
    "cycle dispersion of w: the closed moments of W(phi) == quadrature (U1)",
    "registered",
    worst <= BANDS.L21_dev,
    exp(worst),
    `<= ${BANDS.L21_dev.toExponential(0)} rel., 48 points (mean, moment, std)`,
  );
}

export function L22(): Gate {
  let worst = 0;
  for (const [ea, eg, psi] of [
    [0.37, 0.52, 0.8],
    [0.5, 0, 0],
    [0.9, 0.3, 1.0],
    [0.3, 0.9, 2.0],
    [0.6, 0.2, -1.0],
  ]) {
    const r = cycleRange(ea, eg, psi);
    const n = 1 << 18;
    let wMax = -Infinity;
    let wMin = Infinity;
    for (let i = 0; i < n; i++) {
      const phi = (2 * Math.PI * i) / n;
      const w = (1 + eg * Math.cos(phi - psi)) / (1 + ea * Math.cos(phi)) ** 2;
      if (w > wMax) wMax = w;
      if (w < wMin) wMin = w;
    }
    worst = Math.max(worst, Math.abs(r.max! / wMax - 1), Math.abs(r.min! / wMin - 1));
  }
  const ea = 0.6;
  const sliceDev = Math.abs(cycleRange(ea, 0, 0).ratio! - ((1 + ea) / (1 - ea)) ** 2);
  const neg = cycleRange(0.5, 1.044, 0.8).status;
  const ok = worst <= BANDS.L22_grid && sliceDev <= BANDS.L22_slice && neg === "ILL_POSED";
  return g(
    "L22",
    "the exact range of w_eff over the cycle: the roots == the grid; the eg=0 slice == the closed form",
    "registered",
    ok,
    `roots/grid ${exp(worst)}; slice ${exp(sliceDev)}; negative control eg=1.044: ${neg}`,
    `<= ${BANDS.L22_grid.toExponential(0)}; <= ${BANDS.L22_slice.toExponential(0)}; ILL_POSED (agrees with L15)`,
  );
}

export function L23(): Gate {
  const s2_05 = jensenBiasSeries(0.05).second;
  const s3_05 = jensenBiasSeries(0.05).third;
  const s2_10 = jensenBiasSeries(0.1).second;
  const s3_10 = jensenBiasSeries(0.1).third;
  const ex05 = jensenBiasExact(0.05);
  const ex10 = jensenBiasExact(0.1);
  const rel2 = Math.max(Math.abs(s2_05 / ex05 - 1), Math.abs(s2_10 / ex10 - 1));
  const rel3 = Math.max(Math.abs(s3_05 / ex05 - 1), Math.abs(s3_10 / ex10 - 1));
  const mc05 = jensenBiasMC(0.05);
  const mc10 = jensenBiasMC(0.1);
  const [lo, hi] = BANDS.L23_mc;
  const [slo, shi] = BANDS.L23_scale;
  const mcScale = mc10 / mc05;
  const { deviationFromPinned: scaleDev } = jensenScaleExact();
  const ok =
    rel2 <= BANDS.L23_rel2 && rel3 <= BANDS.L23_rel3 && lo <= mc05 / ex05 && mc05 / ex05 <= hi && lo <= mc10 / ex10 && mc10 / ex10 <= hi && slo <= mcScale && mcScale <= shi && scaleDev <= 1e-12;
  return g(
    "L23",
    "Jensen of the 2nd order: 3s^2+15s^4 (+105s^6) against the exact Gauss-Hermite and MC",
    "registered",
    ok,
    `series2 ${exp(rel2)}; series3 ${exp(rel3)}; MC/exact ${(mc05 / ex05).toFixed(4)}/${(mc10 / ex10).toFixed(4)}; MC scale ${mcScale.toFixed(3)}; GH scale dev ${exp(scaleDev)}`,
    `series2 <= ${BANDS.L23_rel2}; series3 <= ${BANDS.L23_rel3}; MC in [${lo}, ${hi}]; scale in [${slo}, ${shi}]; GH vs pinned 1e-12`,
  );
}

export function L24(): Gate {
  const wEff = 0.2228 * kUnified(0.3, 0.2, 0.3);
  const t = triadToBarrier(wEff, 1.0, 1e-4);
  const gammaBack = Math.sqrt(C_K) * t.eps ** (1 / 3) * t.kA ** (2 / 3);
  const dRound = Math.abs(gammaBack / wEff - 1);
  const dClosed = Math.abs(t.kstar / t.kstarDirect - 1);
  const t2 = triadToBarrier(2 * wEff, 1.0, 1e-4);
  const dScale = Math.abs(t2.kstar / t.kstar - 2 ** 0.75);
  let raised = false;
  try {
    triadToBarrier(wEff, 1.0, 0.0);
  } catch {
    raised = true;
  }
  const ok = dRound <= BANDS.L24_dev && dClosed <= BANDS.L24_dev && dScale <= BANDS.L24_dev && raised;
  return g(
    "L24",
    "the triad -> barrier bridge: k* = w_eff^(3/4) nu^(-3/4) k_a^(-1/2), C_K drops out",
    "provisional",
    ok,
    `closure ${exp(dRound)}; closed/direct ${exp(dClosed)}; scale 2^(3/4) ${exp(dScale)}; refusal nu=0: ${raised}`,
    `all <= ${BANDS.L24_dev.toExponential(0)}; nu_eff = 1e-4 is DECLARED (the identification is a hypothesis)`,
  );
}

export function L25(): Gate {
  const wEff = 0.2228 * kUnified(0.3, 0.2, 0.3);
  const t = triadToBarrier(wEff, 1.0, 1e-4);
  const ks = t.kstar;
  const k = Array.from({ length: 128 }, (_, i) => (0.05 + (0.99 - 0.05) * (i / 127)) * ks);
  const ch = piHorizonChain(k, ks, t.eps);
  const hn = horizonNumeric(0.05 * ks, ks, t.eps);
  const dQuad = Math.abs(ch.tH[0]! / hn - 1);
  const f = (x: number) => 3 * x ** (2 / 3) * (ks ** (1 / 3) - x ** (1 / 3));
  const gr = (Math.sqrt(5) - 1) / 2;
  let lo = 0;
  let hi = ks;
  for (let i = 0; i < 200; i++) {
    const c = hi - gr * (hi - lo);
    const d = lo + gr * (hi - lo);
    if (f(c) > f(d)) hi = d;
    else lo = c;
  }
  const dArg = Math.abs(0.5 * (lo + hi) / ks - 8 / 27);
  const dVal = Math.abs(f((8 / 27) * ks) / ((4 / 9) * ks) - 1);
  const dZero = Math.abs(horizon(ks, ks, t.eps)); // t_h(k*) must be exactly 0
  let mono = true;
  for (let i = 0; i < ch.tH.length - 1; i++) {
    if (ch.tH[i + 1]! > ch.tH[i]! + 1e-15) mono = false;
  }
  const ok = dQuad <= BANDS.L25_quad && dArg <= BANDS.L25_argmax && dVal <= BANDS.L25_value && dZero <= BANDS.L25_value && mono;
  return g(
    "L25",
    "the chain closes: snapshot -> ... -> k* -> Pi -> t_h; the horizon (2.4) == the integral (2.3)",
    "provisional",
    ok,
    `horizon ${exp(dQuad)}; argmax ${exp(dArg)}; max ${exp(dVal)}; t_h(k*) ${exp(dZero)}; monotone ${mono}`,
    `integral <= ${BANDS.L25_quad.toExponential(0)}; argmax <= ${BANDS.L25_argmax.toExponential(0)}; values <= ${BANDS.L25_value.toExponential(0)}; t_h decreases`,
  );
}

export function L26(): Gate {
  // What the browser can compute honestly: the CRPS strict minimum at
  // alpha = 1 (the spread-optimality of the calibrated ensemble) on the
  // declared axis, plus the declared coupling structure
  // alpha_need = sqrt(1 + CV^2) with the value curve printed alongside.
  // The V*(alpha) law itself is registered on the P7 archive axis
  // (external, 192x32, seed 20260929); the simplified browser construction
  // is printed as an observation, not asserted as a law.
  const grid = [0.6, 0.8, 1.0, 1.2, 1.4];
  const cr = valueCurve(grid);
  const crpsStrict =
    cr.crps[2]! < Math.min(cr.crps[0]!, cr.crps[1]!) && cr.crps[2]! < Math.min(cr.crps[3]!, cr.crps[4]!);
  const coup = phaseValueCoupling(0.37, 0.52, 0.8, grid);
  const coarse = valueCurve([0.5, 0.7, 1.0, 1.3]);
  const lawHoldsHere = coarse.vStar[2]! >= Math.max(coarse.vStar[0]!, coarse.vStar[3]!);
  return g(
    "L26",
    "breathing -> dispersion -> value: CRPS has its strict minimum at the calibrated alpha = 1",
    "provisional",
    crpsStrict,
    `CRPS strict min at 1: ${crpsStrict} (CRPS ${cr.crps.map((v) => v.toFixed(4)).join(" ")}); alpha_need = sqrt(1+CV^2) = ${alphaNeedFromCv2(coup.cv2).toFixed(3)}; V*(1)=${coup.vAt1.toFixed(4)}, V*(alpha_need)=${coup.vNeed.toFixed(4)}; V-law on the simplified axis: ${lawHoldsHere} (observation)`,
    `CRPS 4/4 strict min (declared axis, seed declared); the V*(alpha) law is registered on the P7 axis and is NOT re-asserted in the browser`,
  );
}

export function L27(): Gate {
  const r = phaseEnsembleTalagrand(0.37, 0.52, 0.8);
  const ok = r.chi2PerK <= BANDS.L27_chi2 && r.detAbove <= BANDS.L27_det;
  return g(
    "L27",
    "the phase ensemble: the cycle IS a calibrated ensemble; the phase-blind forecast is biased",
    "plumbing",
    ok,
    `chi2/k = ${r.chi2PerK.toFixed(3)}; share of truth above <W> = ${r.detAbove.toFixed(3)} (< 0.5)`,
    `chi2/k <= ${BANDS.L27_chi2}; det <= ${BANDS.L27_det} (2000 cases x 32 members, seed declared)`,
  );
}

export function L28(): Gate {
  const rng = makeGaussian(DECLARED_SEED);
  const PTrue = 12.0;
  const n = 30;
  const om = (2 * Math.PI) / PTrue;
  const t = Array.from({ length: n }, (_, i) => i * 0.5);
  const [ea, eg, psi] = [0.4, 0.5, 0.9];
  const [a0, G0] = [1.7, 1.4];
  const a = t.map((ti) => a0 * (1 + ea * Math.cos(om * ti)) + rng() * 0.01 * a0);
  const gamma = t.map((ti) => G0 * (1 + eg * Math.cos(om * ti - psi)) + rng() * 0.005 * G0);
  const grid = Array.from({ length: 115 }, (_, i) => 3 + i * 0.5);
  const scan = periodScan(t, a, gamma, grid);
  const br = fitBreathing(t, a, gamma, scan.P);
  const dP = Math.abs(scan.P - PTrue) / PTrue;
  const dEa = Math.abs(br.ea - ea);
  const dEg = Math.abs(br.eg - eg);
  const aNoise = t.map(() => a0 * (1 + rng() * 0.01));
  const gNoise = t.map(() => G0 * (1 + rng() * 0.005));
  const scanNoise = periodScan(t, aNoise, gNoise, grid);
  const ok = dP <= BANDS.L28_period && Math.max(dEa, dEg) <= BANDS.L28_params && scanNoise.r2 <= BANDS.L28_noise_r2;
  return g(
    "L28",
    "period recovery of the breathing from a noisy series: the R^2 scan over the declared grid",
    "plumbing",
    ok,
    `P ${scan.P.toFixed(2)} (truth ${PTrue}); dev ${exp(dP)}; ea/eg dev ${dEa.toFixed(3)}/${dEg.toFixed(3)}; noise-control R^2 ${scanNoise.r2.toFixed(2)}`,
    `P <= ${BANDS.L28_period}; (ea, eg) <= ${BANDS.L28_params}; noise R^2 <= ${BANDS.L28_noise_r2}`,
  );
}

export function L29(): Gate {
  const r = popoviciuCheck();
  const ok = r.worst <= BANDS.L29_viol && r.marginMin >= 1;
  return g(
    "L29",
    "Popoviciu on the cycle: sigma <= (max-min)/2, zero violations",
    "registered",
    ok,
    `violations ${exp(r.worst)}; minimal margin ${r.marginMin.toFixed(3)}`,
    `violations <= ${BANDS.L29_viol}; margin >= 1 (a theorem, ${r.points} quadrature points)`,
  );
}

/* ------------------------------------------------------------------ */
/* The b-correction protocol                                           */
/* ------------------------------------------------------------------ */

export function B1(): Gate {
  const closedForm = Math.abs(B_STAR - 1 / (4 * Math.PI + 2 * Math.sqrt(3)));
  const sinIsB = Math.sin(THETA_B) - B_STAR;
  const cosCheck = Math.abs(COS_THETA_B - Math.sqrt(1 - B_STAR * B_STAR));
  const ok = closedForm <= 1e-18 && Math.abs(sinIsB) <= 0 && cosCheck <= BANDS.B_digits;
  return g(
    "B1",
    "the constant is a closed form; sin(theta_b) - b = 0 by construction; the digits",
    "registered",
    ok,
    `closed form ${exp(closedForm)}; sin-b ${exp(Math.abs(sinIsB))}; cos dev ${exp(cosCheck)}`,
    `0 / <= ${BANDS.B_digits.toExponential(0)}`,
  );
}

export function B2(): Gate {
  const w: [number, number, number] = [0.3, -1.2, 0.45];
  const u: [number, number, number] = [1.7, -0.4, 2.2];
  const u2 = rodriguesRotate(u, w);
  const normDrift = Math.abs(Math.hypot(...u2) - Math.hypot(...u));
  const m = rodriguesMatrix(w);
  const u3 = applyMatrix(m, u);
  const matrixDrift = Math.max(
    Math.abs(u3[0]! - u2[0]!),
    Math.abs(u3[1]! - u2[1]!),
    Math.abs(u3[2]! - u2[2]!),
  );
  const det = Math.abs(determinant3(m) - 1);
  const inv = rotationInvariants(w);
  const traceDev = Math.abs(inv.trace - (1 + 2 * Math.cos(THETA_B)));
  const wn = Math.hypot(...w);
  const unit: [number, number, number] = [w[0]! / wn, w[1]! / wn, w[2]! / wn];
  const dot = u[0]! * unit[0]! + u[1]! * unit[1]! + u[2]! * unit[2]!;
  const par: [number, number, number] = [dot * unit[0]!, dot * unit[1]!, dot * unit[2]!];
  const perp: [number, number, number] = [u[0]! - par[0]!, u[1]! - par[1]!, u[2]! - par[2]!];
  const perp2: [number, number, number] = [u2[0]! - par[0]!, u2[1]! - par[1]!, u2[2]! - par[2]!];
  const d = perp2[0]! * perp[0]! + perp2[1]! * perp[1]! + perp2[2]! * perp[2]!;
  const cosPhi = d / (Math.hypot(...perp) ** 2);
  const angleDev = Math.abs(cosPhi - Math.cos(THETA_B));
  const ok =
    normDrift <= BANDS.B_rotation && matrixDrift <= BANDS.B_rotation && det <= BANDS.B_rotation && traceDev <= BANDS.B_rotation && angleDev <= BANDS.B_rotation;
  return g(
    "B2",
    "the Rodrigues rotation: |u'| = |u|, det R = 1, trace = 1+2cos(theta_b), the split is exact",
    "registered",
    ok,
    `norm ${exp(normDrift)}; matrix vs vector ${exp(matrixDrift)}; det ${exp(det)}; trace ${exp(traceDev)}; perp angle ${exp(angleDev)}`,
    `all <= ${BANDS.B_rotation.toExponential(0)}`,
  );
}

export function B3(): Gate {
  const omega = 2.71;
  const dRot = Math.abs(bRotationOmega(omega) - omega * COS_THETA_B);
  const dDiv = Math.abs(bDivergence(omega) + B_STAR * omega);
  const dBrake = Math.abs(bBraking() - (1 - COS_THETA_B));
  const ok = dRot <= BANDS.B_identity && dDiv <= BANDS.B_identity && dBrake <= BANDS.B_identity;
  return g(
    "B3",
    "omega' = cos(theta_b) omega; div u' = -b omega; braking = 1 - cos(theta_b)",
    "registered",
    ok,
    `${exp(dRot)}; ${exp(dDiv)}; ${exp(dBrake)}`,
    `exact to ${BANDS.B_identity.toExponential(0)}`,
  );
}

export function B4(): Gate {
  const br: Breathing = { ea: 0.37, eg: 0.52, psi: 0.8, source: "declared" };
  const chain = evaluate(1, 1, br, 0.05);
  const d = Math.abs(chain.omegaB! - chain.omegaEff! * COS_THETA_B);
  const refused = evaluate(1, 1, NO_BREATHING, 0);
  const inadmissible = evaluate(1, 1, { ea: 1, eg: 0, psi: 0, source: "declared" }, 0);
  const ok = d <= BANDS.B_identity && refused.omegaB === null && inadmissible.omegaB === null;
  return g(
    "B4",
    "the closed chain multiplies by cos(theta_b) exactly; refusals keep omega_b = null",
    "registered",
    ok,
    `${exp(d)}; NO_BREATHING ${refused.omegaB === null}; INADMISSIBLE ${inadmissible.omegaB === null}`,
    `<= ${BANDS.B_identity.toExponential(0)}; refusals honest`,
  );
}

export function B5(): Gate {
  const br: Breathing = { ea: 0.37, eg: 0.52, psi: 0.8, source: "declared" };
  const chain = evaluate(1, 1, br, 0);
  const raw = triadToBarrier(chain.omegaEff!, 1, 0.02);
  const braked = triadToBarrier(chain.omegaEff! * COS_THETA_B, 1, 0.02);
  const dClosed = Math.abs(braked.kstar - braked.kstarDirect) / braked.kstar;
  const dKstar = Math.abs(braked.kstar / raw.kstar - COS_THETA_B ** 0.75);
  const dEps = Math.abs(braked.eps / raw.eps - COS_THETA_B ** 3);
  const prop = bPropagate(chain.omegaEff!, raw.eps, raw.kstar);
  const dPeak = Math.abs(prop.peakPiB - (4 / 9) * braked.kstar);
  const ok = dClosed <= 1e-12 && dKstar <= 1e-12 && dEps <= 1e-12 && dPeak <= 1e-12 && prop.cancellationDeviation <= 1e-12;
  return g(
    "B5",
    "the barrier stays self-consistent under the protocol; the scale laws; the peak follows",
    "registered",
    ok,
    `closed/direct ${exp(dClosed)}; k* scale ${exp(dKstar)}; eps scale ${exp(dEps)}; peak ${exp(dPeak)}; cancellation ${exp(prop.cancellationDeviation)}`,
    "all <= 1e-12",
  );
}

/* ------------------------------------------------------------------ */
/* The empirical gates: honest SKIP in the browser                     */
/* ------------------------------------------------------------------ */

const EMPIRICAL = ["E01", "E02", "E03", "E04", "E05", "E06"] as const;

function empiricalGates(): Gate[] {
  return EMPIRICAL.map((id) =>
    g(
      id,
      {
        E01: "a real triad at 500 hPa (NCEP/NCAR R1, 2025)",
        E02: "the real vertical stack 850/500/250 (NCEP R1 2025)",
        E03: "real measured breathing (a life track, NCEP R1 2025)",
        E04: "the real ICON-EPS ensemble vs ERA5",
        E05: "the real IBTrACS climatology -> the firing threshold",
        E06: "the real IBTrACS labels -> the classifier slot",
      }[id],
      "empirical-plumbing",
      "SKIP",
      "the real archives are not attachable in the browser; the console refuses to fake them",
      "no band: real measurements (the parent repository runs these where the data lives)",
    ),
  );
}

/* ------------------------------------------------------------------ */
/* The registry                                                        */
/* ------------------------------------------------------------------ */

export const GATE_RUNNERS: Array<() => Gate> = [
  L01, L02, L03, L04, L05, L06, L07, L08, L09, L10, L11, L12, L13, L14, L15, L16, L17, L18, L19,
  L20, L21, L22, L23, L24, L25, L26, L27, L28, L29,
  B1, B2, B3, B4, B5,
  ...empiricalGates().map((gate) => () => gate),
];

export function runAll(): Gate[] {
  return GATE_RUNNERS.map((run) => run());
}

export function summarize(gates: Gate[]): string {
  const npass = gates.filter((x) => x.status === "PASS").length;
  const nfail = gates.filter((x) => x.status === "FAIL").length;
  const nskip = gates.filter((x) => x.status === "SKIP").length;
  const ninfo = gates.filter((x) => x.status === "INFO").length;
  return `PASS ${npass} / FAIL ${nfail} / SKIP ${nskip} / INFO ${ninfo}`;
}

/** The declared seed shared by every stochastic band (printed next to it). */
export const SEED_DECLARATION = `seed ${DECLARED_SEED} declared next to every stochastic band`;
