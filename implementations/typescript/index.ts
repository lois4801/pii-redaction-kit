// PII Detection & Deterministic Redaction Engine — TypeScript Reference Implementation (pii-redaction-kit)

export interface PolicyRule {
  id: string;
  token: string;
  weight: number;
  mask: string;
}

export interface PolicyEvaluation {
  decision: "ALLOW" | "FLAG" | "BLOCK";
  riskScore: number;
  matchedRules: string[];
  sanitizedText: string;
  budgetExceeded: boolean;
}

export const DEFAULT_RULES: readonly PolicyRule[] = [
  {
    "id": "email_address",
    "token": "@",
    "weight": 35,
    "mask": "[REDACTED_EMAIL]"
  },
  {
    "id": "ssn_pattern",
    "token": "123-45-",
    "weight": 50,
    "mask": "[REDACTED_SSN]"
  },
  {
    "id": "api_secret",
    "token": "sk-live-",
    "weight": 60,
    "mask": "[REDACTED_SECRET]"
  },
  {
    "id": "phone_pattern",
    "token": "+1-555-",
    "weight": 25,
    "mask": "[REDACTED_PHONE]"
  }
];

export const BLOCK_THRESHOLD = 50;
export const FLAG_THRESHOLD = 25;
export const DEFAULT_BUDGET_CAP = 100.0;

export function evaluatePolicy(
  input: string,
  spendUsd = 0,
  budgetCapUsd = DEFAULT_BUDGET_CAP,
  rules: readonly PolicyRule[] = DEFAULT_RULES,
): PolicyEvaluation {
  const lower = input.toLowerCase();
  let riskScore = 0;
  const matchedRules: string[] = [];
  let sanitizedText = input;

  for (const rule of rules) {
    if (lower.includes(rule.token.toLowerCase())) {
      riskScore += rule.weight;
      matchedRules.push(rule.id);
      sanitizedText = sanitizedText.split(rule.token).join(rule.mask);
      if (sanitizedText === input) {
        const idx = sanitizedText.toLowerCase().indexOf(rule.token.toLowerCase());
        if (idx >= 0) sanitizedText = sanitizedText.slice(0, idx) + rule.mask + sanitizedText.slice(idx + rule.token.length);
      }
    }
  }

  const budgetExceeded = spendUsd > budgetCapUsd;
  if (budgetExceeded) {
    riskScore += BLOCK_THRESHOLD;
    matchedRules.push("budget_cap_exceeded");
  }

  const decision: "ALLOW" | "FLAG" | "BLOCK" =
    riskScore >= BLOCK_THRESHOLD ? "BLOCK" : riskScore >= FLAG_THRESHOLD ? "FLAG" : "ALLOW";

  return { decision, riskScore, matchedRules, sanitizedText, budgetExceeded };
}
