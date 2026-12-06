import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { horizon, horizonB, horizonNumeric, piHorizonChain, piPeak, triadToBarrier } from "./bridge.ts";
import { kUnified, piSpectrum } from "./laws.ts";
import { C_K, COS_THETA_B } from "./constants.ts";

describe("the triad -> barrier bridge and the horizon (U4, U5)", () => {
  const wEff = 0.2228 * kUnified(0.3, 0.2, 0.3);

  it("closes the bridge: gamma(k_a) returns w_eff", () => {
    const t = triadToBarrier(wEff, 1.0, 1e-4);
    const gammaBack = Math.sqrt(C_K) * t.eps ** (1 / 3) * t.kA ** (2 / 3);
    assert.ok(Math.abs(gammaBack / wEff - 1) < 1e-12);
  });

  it("drops C_K out of the barrier recovered from the triad", () => {
    const t = triadToBarrier(wEff, 1.0, 1e-4);
    assert.ok(Math.abs(t.kstar - t.kstarDirect) / t.kstar < 1e-12);
  });

  it("keeps the scale law w_eff x2 -> k* x 2^(3/4)", () => {
    const t = triadToBarrier(wEff, 1.0, 1e-4);
    const t2 = triadToBarrier(2 * wEff, 1.0, 1e-4);
    assert.ok(Math.abs(t2.kstar / t.kstar - 2 ** 0.75) < 1e-12);
  });

  it("refuses a non-positive viscosity", () => {
    assert.throws(() => triadToBarrier(wEff, 1.0, 0));
    assert.throws(() => triadToBarrier(0, 1.0, 1e-4));
    assert.throws(() => triadToBarrier(wEff, 0, 1e-4));
  });

  it("matches the closed horizon against the numeric integral (2.3)", () => {
    const t = triadToBarrier(wEff, 1.0, 1e-4);
    const ks = t.kstar;
    const closed = horizon(0.05 * ks, ks, t.eps);
    const numeric = horizonNumeric(0.05 * ks, ks, t.eps);
    assert.ok(Math.abs(closed / numeric - 1) < 1e-6);
  });

  it("keeps the Pi peak at (8/27, 4/9) k* and t_h(k*) = 0", () => {
    const t = triadToBarrier(wEff, 1.0, 1e-4);
    const ks = t.kstar;
    const peak = piPeak(ks);
    assert.ok(Math.abs(peak.k - (8 / 27) * ks) < 1e-12);
    assert.ok(Math.abs(peak.pi - (4 / 9) * ks) < 1e-12);
    assert.ok(Math.abs(piSpectrum(peak.k, ks) - peak.pi) < 1e-12);
    const ch = piHorizonChain([ks], ks, t.eps);
    assert.equal(ch.tH[0], 0);
  });

  it("keeps t_h monotone decreasing toward the barrier", () => {
    const t = triadToBarrier(wEff, 1.0, 1e-4);
    const ks = t.kstar;
    const k = Array.from({ length: 128 }, (_, i) => (0.05 + 0.94 * (i / 127)) * ks);
    const ch = piHorizonChain(k, ks, t.eps);
    for (let i = 0; i < ch.tH.length - 1; i++) {
      assert.ok(ch.tH[i + 1]! <= ch.tH[i]! + 1e-15);
    }
  });

  it("brakes the barrier by cos^(3/4) and eps by cos^3 under the protocol", () => {
    const t = triadToBarrier(wEff, 1.0, 1e-4);
    const tb = triadToBarrier(wEff * COS_THETA_B, 1.0, 1e-4);
    assert.ok(Math.abs(tb.kstar / t.kstar - COS_THETA_B ** 0.75) < 1e-12);
    assert.ok(Math.abs(tb.eps / t.eps - COS_THETA_B ** 3) < 1e-12);
    assert.ok(Math.abs(tb.kstar - tb.kstarDirect) / tb.kstar < 1e-12);
  });

  it("recomputes the horizon at the braked pair instead of rescaling it", () => {
    const t = triadToBarrier(wEff, 1.0, 1e-4);
    const ks = t.kstar;
    const raw = horizon(0.05 * ks, ks, t.eps);
    const braked = horizonB(0.05 * ks, ks, t.eps);
    // not a pure scale: the braked horizon differs from both the raw value and its cos-scaling
    assert.ok(Math.abs(braked - raw) / raw > 1e-6);
    const explicit = horizon(0.05 * ks, ks * COS_THETA_B ** 0.75, t.eps * COS_THETA_B ** 3);
    assert.equal(braked, explicit);
  });
});
