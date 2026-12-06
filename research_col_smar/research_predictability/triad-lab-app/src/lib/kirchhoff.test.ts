import assert from "node:assert/strict";
import { describe, it } from "node:test";
import {
  equilateral,
  hamiltonian,
  integrate,
  l06Construction,
  measuredRotation,
  orientationAngle,
  sideDeviation,
} from "./kirchhoff.ts";
import { kUnified, lagrangeOmega } from "./laws.ts";
import { COS_THETA_B } from "./constants.ts";

describe("the Kirchhoff dynamic anchor", () => {
  it("rotates statically by exactly w0 * T over four cycles", () => {
    const gamma = [1, 1, -0.6];
    const Tb = 10;
    const run = integrate(equilateral(1.0), () => gamma, 4 * Tb, Tb / 2000);
    const rot = (orientationAngle(run.Z).at(-1) ?? 0) - orientationAngle(run.Z)[0]!;
    const w0 = lagrangeOmega(1.4, 1.0);
    assert.ok(Math.abs(rot / (w0 * 4 * Tb) - 1) < 1e-7);
  });

  it("keeps the triad equilateral under constant circulations", () => {
    const run = integrate(equilateral(1.0), () => [1, 1, -0.6], 10, 0.005);
    assert.ok(sideDeviation(run.Z) < 1e-9);
  });

  it("conserves the Hamiltonian of the Kirchhoff system", () => {
    const gamma = [1, 1, -0.6];
    const run = integrate(equilateral(1.0), () => gamma, 8, 0.01);
    const h0 = hamiltonian(run.Z[0]!, gamma);
    const hEnd = hamiltonian(run.Z[run.Z.length - 1]!, gamma);
    assert.ok(Math.abs(hEnd - h0) < 1e-9 * Math.max(1, Math.abs(h0)));
  });

  it("carries the breathing Gamma_i(t) and hits K on the ea = 0 slice (L06)", () => {
    const cyc = 4;
    const { gammaFun, period } = l06Construction(0.7);
    const Tb = period;
    const run = integrate(equilateral(1.0), gammaFun, cyc * Tb, Tb / 2000);
    const ang = orientationAngle(run.Z);
    const rot = ang[ang.length - 1]! - ang[0]!; // the accumulated angle over 4 cycles
    const pred = lagrangeOmega(1.4, 1.0) * kUnified(0.0, 1.044, -0.29) * cyc * Tb;
    assert.ok(Math.abs(rot / pred - 1) < 1e-7);
    assert.ok(sideDeviation(run.Z) < 1e-7);
  });

  it("unwraps the orientation angle without 2 pi jumps", () => {
    const run = integrate(equilateral(1.0), () => [1, 1, -0.6], (2 * Math.PI) / 0.222817, 0.005);
    const ang = orientationAngle(run.Z);
    for (let i = 1; i < ang.length; i++) {
      assert.ok(Math.abs(ang[i]! - ang[i - 1]!) < 0.1);
    }
    assert.ok(ang[ang.length - 1]! > 2 * Math.PI); // at least one full turn accumulated
  });

  it("responds to the protocol: the measured dynamic rate brakes by cos(theta_b)", () => {
    const gamma = [1, 1, -0.6];
    const Tb = 10;
    const run = integrate(equilateral(1.0), () => gamma, 4 * Tb, Tb / 2000);
    const rate = measuredRotation(run);
    const w0 = lagrangeOmega(1.4, 1.0);
    assert.ok(Math.abs(rate / w0 - 1) < 1e-7);
    assert.ok(Math.abs(rate * COS_THETA_B - w0 * COS_THETA_B) < 1e-9);
  });
});
