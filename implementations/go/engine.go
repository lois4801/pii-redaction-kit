// Package piiredaction provides the Go implementation of PII Detection & Deterministic Redaction Engine.
package piiredaction

import "strings"

type PolicyRule struct {
	ID     string
	Token  string
	Weight int
	Mask   string
}

type PolicyEvaluation struct {
	Decision       string
	RiskScore      int
	MatchedRules   []string
	SanitizedText  string
	BudgetExceeded bool
}

const (
	BlockThreshold   = 50
	FlagThreshold    = 25
	DefaultBudgetCap = 100.0
)

var DefaultRules = []PolicyRule{
	{ID: "email_address", Token: "@", Weight: 35, Mask: "[REDACTED_EMAIL]"},
	{ID: "ssn_pattern", Token: "123-45-", Weight: 50, Mask: "[REDACTED_SSN]"},
	{ID: "api_secret", Token: "sk-live-", Weight: 60, Mask: "[REDACTED_SECRET]"},
	{ID: "phone_pattern", Token: "+1-555-", Weight: 25, Mask: "[REDACTED_PHONE]"},
}

func EvaluatePolicy(input string, spendUSD float64, budgetCapUSD float64, rules []PolicyRule) PolicyEvaluation {
	if len(rules) == 0 {
		rules = DefaultRules
	}
	lower := strings.ToLower(input)
	risk := 0
	matched := []string{}
	sanitized := input

	for _, r := range rules {
		if strings.Contains(lower, strings.ToLower(r.Token)) {
			risk += r.Weight
			matched = append(matched, r.ID)
			sanitized = replaceCaseInsensitive(sanitized, r.Token, r.Mask)
		}
	}

	budgetExceeded := spendUSD > budgetCapUSD
	if budgetExceeded {
		risk += BlockThreshold
		matched = append(matched, "budget_cap_exceeded")
	}

	decision := "ALLOW"
	if risk >= BlockThreshold {
		decision = "BLOCK"
	} else if risk >= FlagThreshold {
		decision = "FLAG"
	}

	return PolicyEvaluation{
		Decision:       decision,
		RiskScore:      risk,
		MatchedRules:   matched,
		SanitizedText:  sanitized,
		BudgetExceeded: budgetExceeded,
	}
}

func replaceCaseInsensitive(src, token, mask string) string {
	lowerSrc := strings.ToLower(src)
	lowerTok := strings.ToLower(token)
	idx := strings.Index(lowerSrc, lowerTok)
	if idx < 0 {
		return src
	}
	return src[:idx] + mask + replaceCaseInsensitive(src[idx+len(token):], token, mask)
}
