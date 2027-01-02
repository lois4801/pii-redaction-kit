// PII Detection & Deterministic Redaction Engine — Java 21 Reference Implementation (pii-redaction-kit)
import java.util.*;

public final class CoreEngine {
    public record PolicyRule(String id, String token, int weight, String mask) {}
    public record PolicyEvaluation(String decision, int riskScore, List<String> matchedRules, String sanitizedText, boolean budgetExceeded) {}

    public static final int BLOCK_THRESHOLD = 50;
    public static final int FLAG_THRESHOLD = 25;
    public static final double DEFAULT_BUDGET_CAP = 100.0;

    public static final List<PolicyRule> DEFAULT_RULES = List.of(
        new PolicyRule("email_address", "@", 35, "[REDACTED_EMAIL]"),
        new PolicyRule("ssn_pattern", "123-45-", 50, "[REDACTED_SSN]"),
        new PolicyRule("api_secret", "sk-live-", 60, "[REDACTED_SECRET]"),
        new PolicyRule("phone_pattern", "+1-555-", 25, "[REDACTED_PHONE]")
    );

    public static PolicyEvaluation evaluatePolicy(String input, double spendUsd, double budgetCapUsd) {
        String lower = input.toLowerCase(Locale.ROOT);
        int risk = 0;
        List<String> matched = new ArrayList<>();
        String sanitized = input;

        for (PolicyRule r : DEFAULT_RULES) {
            if (lower.contains(r.token().toLowerCase(Locale.ROOT))) {
                risk += r.weight();
                matched.add(r.id());
                sanitized = sanitized.replaceAll("(?i)" + java.util.regex.Pattern.quote(r.token()), r.mask());
            }
        }

        boolean budgetExceeded = spendUsd > budgetCapUsd;
        if (budgetExceeded) {
            risk += BLOCK_THRESHOLD;
            matched.add("budget_cap_exceeded");
        }

        String decision = risk >= BLOCK_THRESHOLD ? "BLOCK" : (risk >= FLAG_THRESHOLD ? "FLAG" : "ALLOW");
        return new PolicyEvaluation(decision, risk, List.copyOf(matched), sanitized, budgetExceeded);
    }
}
