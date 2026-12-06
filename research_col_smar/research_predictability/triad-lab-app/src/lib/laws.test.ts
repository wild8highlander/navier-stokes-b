import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { ANCHOR_N3_OMEGA, ANCHOR_TRX_OMEGA, C_STAR } from "./constants.ts";
import {
  InadmissibleError,
  gaugeAmplitude,
  gammaBreathing,
  isAdmissible,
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
} from "./laws.ts";

describe("kinematic laws", () => {
  it("matches the TRX-13 anchor: w = 1.4/1.0 -> 0.222817", () => {
    assert.ok(Math.abs(lagrangeOmega(1.4, 1.0) - ANCHOR_TRX_OMEGA) < 5e-7);
  });

  it("matches the polyvortex anchor: omega_N for N=3 is 1/(2 pi)", () => {
    assert.ok(Math.abs(ngonOmega(1, 1, 3) - ANCHOR_N3_OMEGA) < 1e-14);
  });

  it("agrees between the triad and the N=3 polygon at the same geometry", () => {
    const R = 0.8;
    const ratio = lagrangeOmega(3.0, Math.sqrt(3) * R) / ngonOmega(1.0, R, 3);
    assert.ok(Math.abs(ratio - 1) < 1e-14);
  });

  it("keeps lemma D against the phase quadrature over 20 points", () => {
    for (let i = 0; i < 20; i++) {
      const ea = (i * 0.95) / 19;
      assert.ok(Math.abs(kPulsation(ea) / kQuadrature(ea) - 1) < 1e-12);
    }
  });

  it("keeps the unified correction against the quadrature over the 100-point grid", () => {
    for (const ea of [0, 0.1, 0.3, 0.6, 0.9]) {
      for (const eg of [0, 0.35, 0.7, 1.044]) {
        for (const psi of [0, 0.7, Math.PI / 2, Math.PI, -2]) {
          assert.ok(Math.abs(kUnified(ea, eg, psi) / kQuadrature(ea, eg, psi) - 1) < 1e-12);
        }
      }
    }
  });

  it("collapses to 1 when the breathing vanishes", () => {
    for (const eg of [0, 0.4, 1.044, 3]) {
      for (const psi of [0, 1, Math.PI]) assert.equal(kUnified(0, eg, psi), 1);
    }
    for (const ea of [0.1, 0.5, 0.9]) {
      for (const psi of [0, 1]) assert.equal(kUnified(ea, 0, psi), kPulsation(ea));
    }
  });

  it("expands into 1 + 1.5 ea^2 at small amplitude", () => {
    const ea = 1e-3;
    assert.ok(Math.abs(kPulsation(ea) - 1 - 1.5 * ea * ea) < 3e-12);
  });

  it("refuses outside the admissible domain: |ea| >= 1", () => {
    for (const ea of [1, 1.0001, -1.2]) {
      assert.throws(() => kPulsation(ea), InadmissibleError);
    }
  });

  it("ties admissibility to the C* = pi ln 2 threshold", () => {
    assert.equal(C_STAR, Math.PI * Math.log(2));
    assert.ok(Math.abs(gaugeAmplitude(C_STAR) - 1) <= 1e-14);
    let violations = 0;
    for (let i = 0; i < 200; i++) {
      const c = 0.05 + (i * (6.0 - 0.05)) / 199;
      if (isAdmissible(c) !== (gaugeAmplitude(c) < 1)) violations++;
    }
    assert.equal(violations, 0);
  });

  it("refuses the pulsation correction and T_comp below the threshold", () => {
    for (const c of [0.5, 1.0, 2.0]) {
      assert.throws(() => kPulsation(gaugeAmplitude(c)), InadmissibleError);
      assert.throws(() => tComp(3, c), InadmissibleError);
    }
    // above the threshold both work
    kPulsation(gaugeAmplitude(2.5));
    tComp(3, 2.5);
  });

  it("reduces the effective circulation breathing to (eg, psi) with the right phase", () => {
    // equal lags: psi = 0, eg = eps_b
    const a = gammaBreathing([1, 1, 1], 0.5, [0, 0, 0]);
    assert.ok(Math.abs(a.eg - 0.5) < 1e-12);
    assert.ok(Math.abs(a.psi) < 1e-12);
    // the TRX-13 preset: base [1, 1, -0.6], the third lagged by pi/2
    const b = gammaBreathing([1, 1, -0.6], 0.7, [0, 0, Math.PI / 2]);
    assert.ok(Math.abs(b.eg - 1.044) < 5e-4);
    assert.ok(Math.abs(b.psi - (-0.291)) < 5e-3);
  });

  it("keeps the Jensen first order at 3 (sigma/a)^2", () => {
    assert.equal(omegaJensenRel(0.05), 3 * 0.05 ** 2);
    assert.equal(omegaJensenRel(0), 0);
  });

  it("pins the Pi laws: argmax (8/27) k*, max (4/9) k*, Pi(k*) = 0", () => {
    const ks = 4.0;
    assert.ok(Math.abs(piSpectrum(piArgmax(ks), ks) - piMax(ks)) < 1e-12);
    assert.ok(Math.abs(piSpectrum(ks, ks)) < 1e-12);
  });
});
