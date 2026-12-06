import assert from "node:assert/strict";
import { describe, it } from "node:test";
import {
  cycleMoments,
  cycleMomentsQuadrature,
  cycleRange,
  instantaneousW,
  jFamily,
  jQuadrature,
  popoviciuCheck,
} from "./cycle.ts";

describe("cycle statistics (U1, U2, U9)", () => {
  it("matches the published cycle at (0.37, 0.52, 0.80)", () => {
    const m = cycleMoments(0.37, 0.52, 0.8);
    assert.ok(Math.abs(m.mean - 1.08) < 0.005);
    assert.ok(Math.abs(m.cv2 - 0.166) < 0.005);
    // the mean IS the unified correction
    assert.ok(Math.abs(m.mean - m.j1 * (1 - 0.52 * 0.37 * Math.cos(0.8))) < 1e-12);
  });

  it("keeps the closed moments against the quadrature over 48 points", () => {
    for (const ea of [0.1, 0.37, 0.6, 0.9]) {
      for (const eg of [0, 0.52, 0.8, 1.0]) {
        for (const psi of [0, 0.8, Math.PI]) {
          const m = cycleMoments(ea, eg, psi);
          const q = cycleMomentsQuadrature(ea, eg, psi);
          assert.ok(Math.abs(m.mean / q.mean - 1) < 1e-12);
          assert.ok(Math.abs(m.meanSq / q.meanSq - 1) < 1e-12);
          assert.ok(Math.abs(m.std / q.std - 1) < 1e-12);
        }
      }
    }
  });

  it("verifies the J family closed forms against their quadrature", () => {
    for (const ea of [0.1, 0.5, 0.9]) {
      const [j0, j1, j2, j3] = jFamily(ea);
      assert.ok(Math.abs(j0 / jQuadrature(ea, 1) - 1) < 1e-12);
      assert.ok(Math.abs(j1 / jQuadrature(ea, 2) - 1) < 1e-12);
      assert.ok(Math.abs(j2 / jQuadrature(ea, 3) - 1) < 1e-12);
      assert.ok(Math.abs(j3 / jQuadrature(ea, 4) - 1) < 1e-12);
    }
  });

  it("finds the exact range and agrees with a fine grid", () => {
    for (const [ea, eg, psi] of [
      [0.37, 0.52, 0.8],
      [0.5, 0, 0],
      [0.9, 0.3, 1.0],
      [0.3, 0.9, 2.0],
      [0.6, 0.2, -1.0],
    ] as const) {
      const r = cycleRange(ea, eg, psi);
      assert.equal(r.status, "OK");
      const n = 1 << 18;
      let wMax = -Infinity;
      let wMin = Infinity;
      for (let i = 0; i < n; i++) {
        const w = instantaneousW((2 * Math.PI * i) / n, ea, eg, psi);
        wMax = Math.max(wMax, w);
        wMin = Math.min(wMin, w);
      }
      assert.ok(Math.abs(r.max! / wMax - 1) < 1e-9);
      assert.ok(Math.abs(r.min! / wMin - 1) < 1e-9);
    }
  });

  it("has the closed-form range on the eg=0 slice", () => {
    const ea = 0.6;
    const r = cycleRange(ea, 0, 0);
    assert.ok(Math.abs(r.ratio! - ((1 + ea) / (1 - ea)) ** 2) < 1e-12);
  });

  it("marks TRX-13 as unbounded: eg = 1.044 changes the sign", () => {
    assert.equal(cycleRange(0.5, 1.044, 0.8).status, "ILL_POSED");
    assert.equal(cycleRange(0.2, 1.044, 0.4).status, "ILL_POSED");
  });

  it("keeps Popoviciu: sigma <= (max - min)/2 with a positive margin", () => {
    const r = popoviciuCheck();
    assert.ok(r.worst <= 0);
    assert.ok(r.marginMin >= 1);
    assert.equal(r.points, 90);
  });
});
