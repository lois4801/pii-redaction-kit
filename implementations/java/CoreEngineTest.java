public final class CoreEngineTest {
    private static void check(boolean cond, String msg) {
        if (!cond) throw new AssertionError(msg);
    }

    public static void main(String[] args) {
        var clean = CoreEngine.evaluatePolicy("Quarterly engineering release notes approved for distribution.", 0.0, CoreEngine.DEFAULT_BUDGET_CAP);
        check("ALLOW".equals(clean.decision()) && clean.riskScore() == 0, "clean payload must ALLOW");

        var flagged = CoreEngine.evaluatePolicy("Contact ops at +1-555-0199 for maintenance window updates.", 0.0, CoreEngine.DEFAULT_BUDGET_CAP);
        check("FLAG".equals(flagged.decision()) && !flagged.matchedRules().isEmpty(), "flagged payload must FLAG");

        var blocked = CoreEngine.evaluatePolicy("Leaked customer SSN 123-45-6789 and key sk-live-998877 in payload.", 0.0, CoreEngine.DEFAULT_BUDGET_CAP);
        check("BLOCK".equals(blocked.decision()) && blocked.riskScore() >= CoreEngine.BLOCK_THRESHOLD, "blocked payload must BLOCK");

        var over = CoreEngine.evaluatePolicy("Quarterly engineering release notes approved for distribution.", CoreEngine.DEFAULT_BUDGET_CAP + 10.0, CoreEngine.DEFAULT_BUDGET_CAP);
        check("BLOCK".equals(over.decision()) && over.budgetExceeded(), "budget cap must BLOCK");
        System.out.println("Java CoreEngineTest passed (4/4)");
    }
}
