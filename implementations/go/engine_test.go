package piiredaction

import "testing"

func TestEvaluatePolicyAllow(t *testing.T) {
	res := EvaluatePolicy("Quarterly engineering release notes approved for distribution.", 0, DefaultBudgetCap, nil)
	if res.Decision != "ALLOW" || res.RiskScore != 0 {
		t.Fatalf("expected ALLOW with score 0, got %+v", res)
	}
}

func TestEvaluatePolicyFlag(t *testing.T) {
	res := EvaluatePolicy("Contact ops at +1-555-0199 for maintenance window updates.", 0, DefaultBudgetCap, nil)
	if res.Decision != "FLAG" || len(res.MatchedRules) == 0 {
		t.Fatalf("expected FLAG with matches, got %+v", res)
	}
}

func TestEvaluatePolicyBlock(t *testing.T) {
	res := EvaluatePolicy("Leaked customer SSN 123-45-6789 and key sk-live-998877 in payload.", 0, DefaultBudgetCap, nil)
	if res.Decision != "BLOCK" || res.RiskScore < BlockThreshold {
		t.Fatalf("expected BLOCK, got %+v", res)
	}
}

func TestEvaluatePolicyBudgetKillSwitch(t *testing.T) {
	res := EvaluatePolicy("Quarterly engineering release notes approved for distribution.", DefaultBudgetCap+10, DefaultBudgetCap, nil)
	if res.Decision != "BLOCK" || !res.BudgetExceeded {
		t.Fatalf("expected budget kill-switch BLOCK, got %+v", res)
	}
}
