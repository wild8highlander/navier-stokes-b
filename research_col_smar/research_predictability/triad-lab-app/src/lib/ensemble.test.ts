import assert from "node:assert/strict";
import { describe, it } from "node:test";
import {
  alphaNeedFromCv2,
  harmonicR2,
  phaseEnsembleTalagrand,
  phaseValueCoupling,
  periodScan,
  valueCurve,
} from "./ensemble.ts";
import { cycleMoments } from "./cycle.ts";
import { fitBreathing } from "./state.ts";
import { DECLARED_SEED, makeGaussian, makeRng } from "./rng.ts";
void makeRng;

describe("the ensemble layer (U6, U7, U8)", () => {
  it("keeps the phase ensemble calibrated: the rank histogram is uniform (L27)", () => {
    const r = phaseEnsembleTalagrand(0.37, 0.52, 0.8);
    assert.ok(r.chi2PerK <= 2.0);
    // the phase-blind deterministic forecast is biased below 0.5
    assert.ok(r.detAbove <= 0.48);
    assert.ok(r.detAbove < 0.5);
    // the observed ranks cover all M+1 bins
    assert.equal(r.obs.length, 33);
    assert.ok(r.obs.every((v) => v > 0));
  });

  it("recovers the period of the breathing from a noisy series (L28)", () => {
    const gauss = makeGaussian(DECLARED_SEED ^ 0x28);
    const PTrue = 12.0;
    const n = 30;
    const om = (2 * Math.PI) / PTrue;
    const t = Array.from({ length: n }, (_, i) => i * 0.5);
    const [ea, eg, psi] = [0.4, 0.5, 0.9];
    const a = t.map((ti) => 1.7 * (1 + ea * Math.cos(om * ti)) + gauss() * 0.01 * 1.7);
    const gamma = t.map((ti) => 1.4 * (1 + eg * Math.cos(om * ti - psi)) + gauss() * 0.005 * 1.4);
    const grid = Array.from({ length: 115 }, (_, i) => 3 + i * 0.5);
    const scan = periodScan(t, a, gamma, grid);
    assert.ok(Math.abs(scan.P - PTrue) / PTrue <= 0.02);
    const br = fitBreathing(t, a, gamma, scan.P);
    assert.ok(Math.abs(br.ea - ea) <= 0.05);
    assert.ok(Math.abs(br.eg - eg) <= 0.05);
    // negative control: pure noise stays at the noise level
    const aNoise = t.map(() => 1.7 * (1 + gauss() * 0.01));
    const gNoise = t.map(() => 1.4 * (1 + gauss() * 0.005));
    const scanNoise = periodScan(t, aNoise, gNoise, grid);
    assert.ok(scanNoise.r2 <= 0.25);
  });

  it("scores the harmonic fit by R^2 honestly", () => {
    const P = 12;
    const t = Array.from({ length: 48 }, (_, i) => (i * P) / 48);
    const y = t.map((ti) => 0.4 * Math.cos((2 * Math.PI * ti) / P));
    const r2 = harmonicR2(t, y, P);
    assert.ok(r2 > 0.999);
    const wrong = harmonicR2(t, y, 9);
    assert.ok(wrong < r2);
  });

  it("keeps the CRPS strict minimum at the calibrated alpha = 1", () => {
    const grid = [0.6, 0.8, 1.0, 1.2, 1.4];
    const vc = valueCurve(grid);
    assert.ok(vc.crps[2]! < Math.min(vc.crps[0]!, vc.crps[1]!));
    assert.ok(vc.crps[2]! < Math.min(vc.crps[3]!, vc.crps[4]!));
    // CRPS decreases with better calibration toward alpha = 1 from both sides
    assert.ok(vc.crps[1]! < vc.crps[0]!);
    assert.ok(vc.crps[3]! < vc.crps[4]!);
  });

  it("declares the coupling alpha_need = sqrt(1 + CV^2)", () => {
    const cv2 = cycleMoments(0.37, 0.52, 0.8).cv2;
    assert.ok(Math.abs(alphaNeedFromCv2(cv2) - 1.08) < 0.01);
    const coup = phaseValueCoupling(0.37, 0.52, 0.8, [0.6, 0.8, 1.0, 1.2, 1.4]);
    assert.ok(Math.abs(coup.alphaNeed - alphaNeedFromCv2(cv2)) < 1e-12);
    assert.ok(coup.vAt1 > 0);
  });
});
