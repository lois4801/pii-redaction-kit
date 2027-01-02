#include <assert.h>
#include <stdio.h>

typedef struct {
    int decision;
    int risk_score;
    int matched_count;
    int budget_exceeded;
} PolicyResult;

PolicyResult evaluate_policy(const char *input, double spend_usd, double budget_cap_usd);

int main(void) {
    PolicyResult clean = evaluate_policy("Quarterly engineering release notes approved for distribution.", 0.0, 100.0);
    assert(clean.decision == 0 && clean.risk_score == 0);

    PolicyResult flagged = evaluate_policy("Contact ops at +1-555-0199 for maintenance window updates.", 0.0, 100.0);
    assert(flagged.decision == 1 && flagged.matched_count >= 1);

    PolicyResult blocked = evaluate_policy("Leaked customer SSN 123-45-6789 and key sk-live-998877 in payload.", 0.0, 100.0);
    assert(blocked.decision == 2 && blocked.risk_score >= 50);

    PolicyResult over = evaluate_policy("Quarterly engineering release notes approved for distribution.", 100.0 + 10.0, 100.0);
    assert(over.decision == 2 && over.budget_exceeded == 1);

    printf("C11 test_core passed (4/4)\n");
    return 0;
}
