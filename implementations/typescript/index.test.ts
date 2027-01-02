import test from "node:test";
import assert from "node:assert/strict";
import { evaluatePolicy, DEFAULT_BUDGET_CAP } from "./index.ts";

test("allows clean compliant payload", () => {
  const res = evaluatePolicy("Quarterly engineering release notes approved for distribution.", 0);
  assert.equal(res.decision, "ALLOW");
  assert.equal(res.riskScore, 0);
  assert.equal(res.matchedRules.length, 0);
});

test("flags medium-risk payload and masks finding", () => {
  const res = evaluatePolicy("Contact ops at +1-555-0199 for maintenance window updates.", 0);
  assert.equal(res.decision, "FLAG");
  assert.ok(res.matchedRules.length >= 1);
  assert.notEqual(res.sanitizedText, "Contact ops at +1-555-0199 for maintenance window updates.");
});

test("blocks high-risk payload with multiple violations", () => {
  const res = evaluatePolicy("Leaked customer SSN 123-45-6789 and key sk-live-998877 in payload.", 0);
  assert.equal(res.decision, "BLOCK");
  assert.ok(res.riskScore >= 50);
  assert.ok(res.matchedRules.length >= 1);
});

test("blocks when FinOps budget cap is exceeded", () => {
  const res = evaluatePolicy("Quarterly engineering release notes approved for distribution.", DEFAULT_BUDGET_CAP + 10);
  assert.equal(res.decision, "BLOCK");
  assert.equal(res.budgetExceeded, true);
  assert.ok(res.matchedRules.includes("budget_cap_exceeded"));
});
