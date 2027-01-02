// PII Detection & Deterministic Redaction Engine — C# / .NET 8 Reference Implementation (pii-redaction-kit)
using System.Text.RegularExpressions;

namespace PiiRedactionKit;

public sealed record PolicyRule(string Id, string Token, int Weight, string Mask);
public sealed record PolicyEvaluation(string Decision, int RiskScore, IReadOnlyList<string> MatchedRules, string SanitizedText, bool BudgetExceeded);

public static class CoreEngine
{
    public const int BlockThreshold = 50;
    public const int FlagThreshold = 25;
    public const double DefaultBudgetCap = 100.0;

    public static readonly IReadOnlyList<PolicyRule> DefaultRules = new[]
    {
        new PolicyRule("email_address", "@", 35, "[REDACTED_EMAIL]"),
        new PolicyRule("ssn_pattern", "123-45-", 50, "[REDACTED_SSN]"),
        new PolicyRule("api_secret", "sk-live-", 60, "[REDACTED_SECRET]"),
        new PolicyRule("phone_pattern", "+1-555-", 25, "[REDACTED_PHONE]")
    };

    public static PolicyEvaluation EvaluatePolicy(string input, double spendUsd = 0.0, double budgetCapUsd = DefaultBudgetCap)
    {
        var lower = input.ToLowerInvariant();
        var risk = 0;
        var matched = new List<string>();
        var sanitized = input;

        foreach (var rule in DefaultRules)
        {
            if (lower.Contains(rule.Token.ToLowerInvariant(), StringComparison.Ordinal))
            {
                risk += rule.Weight;
                matched.Add(rule.Id);
                sanitized = Regex.Replace(sanitized, Regex.Escape(rule.Token), rule.Mask, RegexOptions.IgnoreCase);
            }
        }

        var budgetExceeded = spendUsd > budgetCapUsd;
        if (budgetExceeded)
        {
            risk += BlockThreshold;
            matched.Add("budget_cap_exceeded");
        }

        var decision = risk >= BlockThreshold ? "BLOCK" : risk >= FlagThreshold ? "FLAG" : "ALLOW";
        return new PolicyEvaluation(decision, risk, matched, sanitized, budgetExceeded);
    }
}
