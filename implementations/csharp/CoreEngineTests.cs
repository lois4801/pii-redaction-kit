using Xunit;

namespace PiiRedactionKit;

public sealed class CoreEngineTests
{
    [Fact]
    public void AllowsCleanPayload()
    {
        var res = CoreEngine.EvaluatePolicy("Quarterly engineering release notes approved for distribution.");
        Assert.Equal("ALLOW", res.Decision);
        Assert.Equal(0, res.RiskScore);
    }

    [Fact]
    public void FlagsMediumRiskPayload()
    {
        var res = CoreEngine.EvaluatePolicy("Contact ops at +1-555-0199 for maintenance window updates.");
        Assert.Equal("FLAG", res.Decision);
        Assert.NotEmpty(res.MatchedRules);
    }

    [Fact]
    public void BlocksHighRiskPayload()
    {
        var res = CoreEngine.EvaluatePolicy("Leaked customer SSN 123-45-6789 and key sk-live-998877 in payload.");
        Assert.Equal("BLOCK", res.Decision);
        Assert.True(res.RiskScore >= CoreEngine.BlockThreshold);
    }

    [Fact]
    public void BlocksWhenBudgetExceeded()
    {
        var res = CoreEngine.EvaluatePolicy("Quarterly engineering release notes approved for distribution.", CoreEngine.DefaultBudgetCap + 10.0);
        Assert.Equal("BLOCK", res.Decision);
        Assert.True(res.BudgetExceeded);
    }
}
