import assert from "node:assert/strict";
import { describe, it } from "node:test";
import {
  B_STAR,
  C_STAR,
  COS_THETA_B,
  SIN_THETA_B,
  THETA_B,
  bDivergence,
  bRotationOmega,
  cycleMoments,
  cycleRange,
  evaluate,
  fitBreathing,
  jensenSeries,
  kQuadrature,
  kUnified,
  piPeak,
  piSpectrum,
  rodriguesRotate,
  triadToBarrier,
  triadToBarrierB,
} from "./triad.ts";

describe("triad_lab laws", () => {
  it("matches the published cycle at (0.37, 0.52, 0.80)", () => {
    const K = kUnified(0.37, 0.52, 0.8);
    const moments = cycleMoments(0.37, 0.52, 0.8);
    assert.ok(Math.abs(K - 1.08) < 0.005);
    assert.ok(Math.abs(moments.mean - K) < 1e-12);
    assert.ok(Math.abs(moments.cv2 - 0.166) < 0.005);
    assert.ok(Math.abs(K - kQuadrature(0.37, 0.52, 0.8)) < 1e-8);
  });

  it("keeps the E03 measured correction", () => {
    assert.ok(Math.abs(kUnified(0.155, 0.418, 2.04) - 1.067) < 0.005);
  });

  it("refuses a radius that passes through zero", () => {
    const chain = evaluate(1, 1, { ea: 1, eg: 0, psi: 0, source: "declared" }, 0);
    assert.equal(chain.status, "INADMISSIBLE");
    assert.equal(chain.K, null);
    assert.equal(chain.omegaB, null);
  });

  it("does not invent breathing from a single frame", () => {
    const chain = evaluate(1, 1, { ea: 0, eg: 0, psi: 0, source: "none" }, 0.05);
    assert.equal(chain.status, "NO_BREATHING");
    assert.ok(Math.abs(chain.J - 3 * 0.05 ** 2) < 1e-12);
    assert.equal(chain.omegaB, null);
  });

  it("marks TRX-13 circulation as unbounded", () => {
    assert.equal(cycleRange(0.2, 1.044, 0.4).status, "ILL_POSED");
  });

  it("has the closed range when circulation does not breathe", () => {
    const ea = 0.37;
    const range = cycleRange(ea, 0, 0);
    assert.equal(range.status, "OK");
    assert.ok(range.min && range.max);
    assert.ok(Math.abs(range.max / range.min - ((1 + ea) / (1 - ea)) ** 2) < 1e-4);
  });

  it("drops C_K out of the barrier recovered from the triad", () => {
    const chain = evaluate(1, 1, { ea: 0.37, eg: 0.52, psi: 0.8, source: "declared" }, 0);
    const bridge = triadToBarrier(chain.omegaEff!, 1, 0.02);
    assert.ok(Math.abs(bridge.kstar - bridge.kstarDirect) / bridge.kstar < 1e-12);
    const peak = piPeak(bridge.kstar);
    assert.ok(Math.abs(peak.k - (8 / 27) * bridge.kstar) < 1e-12);
    assert.ok(Math.abs(peak.pi - (4 / 9) * bridge.kstar) < 1e-12);
  });

  it("recovers a declared cycle from its own time series", () => {
    const period = 12;
    const ea = 0.155;
    const eg = 0.418;
    const psi = 2.04;
    const times = Array.from({ length: 16 }, (_, i) => (i * period) / 16);
    const sides = times.map((t) => 1 + ea * Math.cos((2 * Math.PI * t) / period));
    const gammas = times.map((t) => 1 + eg * Math.cos((2 * Math.PI * t) / period - psi));
    const fit = fitBreathing(times, sides, gammas, period);
    assert.ok(Math.abs(fit.ea - ea) < 1e-3);
    assert.ok(Math.abs(fit.eg - eg) < 1e-3);
    assert.ok(Math.abs(fit.psi - psi) < 0.02);
    assert.equal(fit.source, "measured");
  });

  it("keeps the admissibility threshold and the Jensen series", () => {
    assert.ok(Math.abs(C_STAR - Math.PI * Math.log(2)) < 1e-12);
    const series = jensenSeries(0.1);
    assert.ok(Math.abs(series.second - 0.0315) < 1e-6);
    assert.ok(series.third > series.second);
  });
});

describe("b-correction protocol", () => {
  // Gate B1 (L1-style): the constant is a closed form; sin(theta_b) - b = 0 by construction.
  it("is a closed form with sin(theta_b) = b exactly", () => {
    assert.equal(SIN_THETA_B - B_STAR, 0);
    assert.ok(Math.abs(B_STAR - 1 / (4 * Math.PI + 2 * Math.sqrt(3))) < 1e-18);
    assert.ok(Math.abs(B_STAR - 0.06238119412102823) < 1e-17);
    assert.ok(Math.abs(COS_THETA_B - 0.9980523967307701) < 2e-16);
    assert.ok(Math.abs(COS_THETA_B - Math.sqrt(1 - B_STAR * B_STAR)) < 2e-16);
    assert.ok(Math.abs(THETA_B - 0.062421723636155446) < 5e-18);
  });

  // Gate B2 (L2-style): the Rodrigues rotation preserves norms and splits the field.
  it("rotates without stretching: |u'| = |u| and the decomposition is exact", () => {
    const w: [number, number, number] = [0.3, -1.2, 0.45];
    const u: [number, number, number] = [1.7, -0.4, 2.2];
    const wn = Math.hypot(...w);
    const unit: [number, number, number] = [w[0] / wn, w[1] / wn, w[2] / wn];
    const dot = u[0] * unit[0] + u[1] * unit[1] + u[2] * unit[2];
    const par: [number, number, number] = [dot * unit[0], dot * unit[1], dot * unit[2]];
    const perp: [number, number, number] = [u[0] - par[0], u[1] - par[1], u[2] - par[2]];
    const u2 = rodriguesRotate(u, w, THETA_B);
    // the norm is untouched, the parallel part is untouched
    assert.ok(Math.abs(Math.hypot(...u2) - Math.hypot(...u)) < 1e-12);
    const dot2 = u2[0] * unit[0] + u2[1] * unit[1] + u2[2] * unit[2];
    assert.ok(Math.abs(dot2 - dot) < 1e-12);
    // the perpendicular part keeps its length and turns by exactly the angle phi
    const perp2: [number, number, number] = [u2[0] - par[0], u2[1] - par[1], u2[2] - par[2]];
    assert.ok(Math.abs(Math.hypot(...perp2) - Math.hypot(...perp)) < 1e-12);
    const d = perp2[0] * perp[0] + perp2[1] * perp[1] + perp2[2] * perp[2];
    const cosPhi = d / (Math.hypot(...perp) ** 2);
    assert.ok(Math.abs(cosPhi - Math.cos(THETA_B)) < 1e-12);
    // energy-neutrality at an arbitrary protocol angle as well
    const u3 = rodriguesRotate(u, w, 1.234);
    assert.ok(Math.abs(Math.hypot(...u3) - Math.hypot(...u)) < 1e-12);
  });

  // Gate B3 (L4-style): omega' = cos(theta_b) * omega, div u' = -b * omega.
  it("rescales the vorticity and leaves the divergence residue", () => {
    const omega = 2.71;
    assert.ok(Math.abs(bRotationOmega(omega) - omega * COS_THETA_B) < 1e-18);
    assert.ok(Math.abs(bDivergence(omega) + B_STAR * omega) < 1e-18);
    assert.ok(bDivergence(omega) < 0);
    // the braking is 1 - cos(theta_b) ~ 1.95e-3
    assert.ok(Math.abs(1 - COS_THETA_B - 1.9476e-3) < 1e-6);
  });

  // Gate B4: the b-protocol multiplies the closed chain by exactly cos(theta_b).
  it("brakes the closed chain by cos(theta_b) and refuses honestly", () => {
    const br = { ea: 0.37, eg: 0.52, psi: 0.8, source: "declared" as const };
    const chain = evaluate(1, 1, br, 0.05);
    assert.equal(chain.status, "OK");
    assert.ok(Math.abs(chain.omegaB! - chain.omegaEff! * COS_THETA_B) < 1e-18);
    const refused = evaluate(1, 1, { ea: 0, eg: 0, psi: 0, source: "none" }, 0);
    assert.equal(refused.omegaB, null);
  });

  // Gate B5: the Kolmogorov-constant cancellation survives the b-protocol,
  // and the barrier moves by exactly cos^(3/4)(theta_b).
  it("keeps the barrier self-consistent under the b-protocol", () => {
    const br = { ea: 0.37, eg: 0.52, psi: 0.8, source: "declared" as const };
    const chain = evaluate(1, 1, br, 0);
    const raw = triadToBarrier(chain.omegaEff!, 1, 0.02);
    const braked = triadToBarrierB(chain.omegaEff!, 1, 0.02);
    assert.ok(Math.abs(braked.kstar - braked.kstarDirect) / braked.kstar < 1e-12);
    assert.ok(Math.abs(braked.kstar / raw.kstar - COS_THETA_B ** 0.75) < 1e-12);
    assert.ok(Math.abs(braked.eps / raw.eps - COS_THETA_B ** 3) < 1e-12);
    // the spectrum stays pinned to its own barrier
    const peak = piPeak(braked.kstar);
    assert.ok(Math.abs(piSpectrum(peak.k, braked.kstar) - peak.pi) < 1e-12);
  });
});
