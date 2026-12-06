import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { runAll, summarize, GATE_RUNNERS } from "./gates.ts";

describe("the self-verification battery", () => {
  it("declares a full registry of gates", () => {
    assert.equal(GATE_RUNNERS.length, 40); // L01..L29 + B1..B5 + E01..E06
  });

  it("runs the whole battery with zero FAIL: bands declared before the run", () => {
    const gates = runAll();
    const fails = gates.filter((x) => x.status === "FAIL");
    assert.deepEqual(
      fails.map((x) => x.id),
      [],
      `failing gates: ${fails.map((x) => `${x.id} :: ${x.value}`).join("; ")}`,
    );
    const npass = gates.filter((x) => x.status === "PASS").length;
    assert.ok(npass >= 30);
    // the empirical gates and the external-archive bridges skip honestly
    const skips = gates.filter((x) => x.status === "SKIP").map((x) => x.id);
    assert.ok(skips.includes("L12") && skips.includes("L13") && skips.includes("E01"));
    assert.match(summarize(gates), /^PASS \d+ \/ FAIL 0/);
  });

  it("never lets a gate pretend: every SKIP carries a reason", () => {
    for (const gt of runAll()) {
      if (gt.status === "SKIP") {
        assert.ok(gt.value.length > 10, `${gt.id} skipped without a reason`);
      }
    }
  });
});
