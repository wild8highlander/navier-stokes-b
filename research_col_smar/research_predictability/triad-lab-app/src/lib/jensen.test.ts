import assert from "node:assert/strict";
import { describe, it } from "node:test";
import {
  jensenBiasExact,
  jensenBiasMC,
  jensenBiasSeries,
  jensenScaleExact,
} from "./jensen.ts";
import { jensenGap, jensenSeries, omegaJensenRel } from "./laws.ts";
import { JENSEN_SCALE_PINNED } from "./constants.ts";

describe("the Jensen layer (U3)", () => {
  it("matches the second-order series to the exact expectation within 5e-3", () => {
    for (const s of [0.05, 0.1]) {
      const ex = jensenBiasExact(s);
      const { second, third } = jensenBiasSeries(s);
      assert.ok(Math.abs(second / ex - 1) < 5e-3);
      assert.ok(Math.abs(third / ex - 1) < 5e-4);
      assert.ok(third > second);
    }
  });

  it("matches the closed series of the law module", () => {
    for (const s of [0.05, 0.1]) {
      assert.equal(jensenBiasSeries(s).second, jensenSeries(s).second);
      assert.equal(jensenBiasSeries(s).third, jensenSeries(s).third);
    }
  });

  it("keeps the exact scale law bias(2 sigma)/bias(sigma) = 4.162457564794418, not 4", () => {
    const { ratio, deviationFromPinned } = jensenScaleExact();
    assert.ok(deviationFromPinned <= 1e-12);
    assert.ok(Math.abs(ratio - JENSEN_SCALE_PINNED) <= 1e-12);
    assert.ok(Math.abs(ratio - 4) > 0.1);
  });

  it("is confirmed by a seeded Monte Carlo within the declared band", () => {
    const ex05 = jensenBiasExact(0.05);
    const ex10 = jensenBiasExact(0.1);
    const mc05 = jensenBiasMC(0.05);
    const mc10 = jensenBiasMC(0.1);
    assert.ok(mc05 / ex05 > 0.99 && mc05 / ex05 < 1.01);
    assert.ok(mc10 / ex10 > 0.99 && mc10 / ex10 < 1.01);
    const mcScale = mc10 / mc05;
    assert.ok(mcScale > 4.0 && mcScale < 4.3);
  });

  it("reproduces the closed form through the full Hessian gap", () => {
    const f = (x: number[]) => x[0]! / (2 * Math.PI * x[1]! ** 2);
    const G0 = 1.4;
    const a0 = 1.0;
    const w0 = f([G0, a0]);
    const fd = jensenGap(f, [G0, a0], [
      [0.02 ** 2, 0],
      [0, (0.05 * a0) ** 2],
    ]) / w0;
    const closed = omegaJensenRel(0.05);
    assert.ok(Math.abs(fd / closed - 1) < 1e-4);
  });
});
