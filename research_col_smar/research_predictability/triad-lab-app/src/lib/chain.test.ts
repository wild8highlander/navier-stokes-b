import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { evaluate, omegaEffRange } from "./chain.ts";
import { NO_BREATHING, TriadState, fitBreathing, regimeLabel, breathingIsValid } from "./state.ts";
import { COS_THETA_B } from "./constants.ts";

describe("the snapshot -> rotation chain", () => {
  const declared = { ea: 0.37, eg: 0.52, psi: 0.8, source: "declared" as const };

  it("closes with K and both turnovers, and brakes by cos(theta_b)", () => {
    const r = evaluate(1, 1, declared, 0.05);
    assert.equal(r.status, "OK");
    assert.ok(Math.abs(r.omegaB! - r.omegaEff! * COS_THETA_B) < 1e-18);
    assert.ok(r.omegaEff! > r.omega0);
    assert.ok(r.omegaB! < r.omegaEff!);
  });

  it("refuses a radius that passes through zero", () => {
    const r = evaluate(1, 1, { ea: 1, eg: 0, psi: 0, source: "declared" }, 0);
    assert.equal(r.status, "INADMISSIBLE");
    assert.equal(r.K, null);
    assert.equal(r.omegaEff, null);
    assert.equal(r.omegaB, null);
  });

  it("does not invent breathing from a single frame", () => {
    const r = evaluate(1, 1, NO_BREATHING, 0.05);
    assert.equal(r.status, "NO_BREATHING");
    assert.ok(Math.abs(r.J - 3 * 0.05 ** 2) < 1e-12);
    assert.equal(r.omegaB, null);
  });

  it("is exact when the breathing is zero but declared", () => {
    const r = evaluate(1, 1, { ea: 0, eg: 0, psi: 0, source: "declared" }, 0);
    assert.equal(r.K, 1);
    assert.equal(r.omegaEff, r.omega0);
    assert.equal(r.omegaB, r.omega0 * COS_THETA_B);
  });

  it("brackets the true turnover by the honest phase interval", () => {
    const st = TriadState.equilateral(1, [1, 1, -0.6]);
    const br = { ea: 0.3, eg: 0.2, psi: 0.3, source: "declared" as const };
    const { min, max, illConditioned } = omegaEffRange(st.gammaTot, st.a, br);
    assert.equal(illConditioned, false);
    const point = evaluate(st.gammaTot, st.a, br, 0).omegaEff!;
    assert.ok(point >= min && point <= max);
    assert.ok(max / min > 1.5); // the interval is honest, not decorative
  });

  it("flags an ill-conditioned interval when eg >= 1", () => {
    const st = TriadState.equilateral(1, [1, 1, -0.6]);
    const br = { ea: 0.3, eg: 1.044, psi: 0.4, source: "declared" as const };
    const { illConditioned } = omegaEffRange(st.gammaTot, st.a, br);
    assert.equal(illConditioned, true);
  });

  it("recovers a declared cycle from its own time series", () => {
    const period = 12;
    const [ea, eg, psi] = [0.155, 0.418, 2.04];
    const times = Array.from({ length: 16 }, (_, i) => (i * period) / 16);
    const sides = times.map((t) => 1 + ea * Math.cos((2 * Math.PI * t) / period));
    const gammas = times.map((t) => 1 + eg * Math.cos((2 * Math.PI * t) / period - psi));
    const fit = fitBreathing(times, sides, gammas, period);
    assert.ok(Math.abs(fit.ea - ea) < 1e-3);
    assert.ok(Math.abs(fit.eg - eg) < 1e-3);
    assert.ok(Math.abs(fit.psi - psi) < 0.02);
    assert.equal(fit.source, "measured");
    assert.ok(breathingIsValid(fit));
  });

  it("labels the regime by rule, not by learning", () => {
    const st = TriadState.equilateral(1, [1, 1, -0.6]);
    assert.equal(regimeLabel(st, { ...declared }), "++-/equilateral/pulsation-admissible");
    assert.equal(regimeLabel(st, NO_BREATHING), "++-/equilateral/breathing-unknown");
    const deformed = new TriadState(
      [
        [-0.5, 0],
        [0.9, 0],
        [0, 0.9],
      ],
      [1, 1, -0.6],
    );
    assert.ok(regimeLabel(deformed, { ...declared }).includes("deformed"));
  });

  it("marks degenerate states", () => {
    const collinear = new TriadState(
      [
        [0, 0],
        [1, 0],
        [2, 0],
      ],
      [1, 1, -0.6],
    );
    assert.equal(collinear.isDegenerate, true);
    assert.equal(regimeLabel(collinear, { ...declared }), "degenerate");
  });

  it("computes the geometry of the equilateral constructor", () => {
    const st = TriadState.equilateral(1, [1, 1, -0.6]);
    assert.ok(Math.abs(st.a - 1) < 1e-12);
    assert.ok(st.deficit < 1e-12);
    assert.ok(Math.abs(st.gammaTot - 1.4) < 1e-12);
    assert.equal(st.signPattern, "++-");
    assert.ok(Math.abs(st.omegaLagrange - 1.4 / (2 * Math.PI)) < 1e-12);
    assert.ok(Math.abs(st.area - Math.sqrt(3) / 4) < 1e-12);
  });
});
