import pytest

from pii_redaction_kit.schemas import (
    AuditSummary,
    PiiCategory,
    PiiMatch,
    RedactionConfig,
    RedactionMode,
    RedactionResult,
)


def test_default_config_tokens():
    cfg = RedactionConfig()
    assert cfg.token_for(PiiCategory.EMAIL) == "[EMAIL_REDACTED]"
    assert cfg.token_for(PiiCategory.CREDIT_CARD) == "[CARD_REDACTED]"


def test_custom_token_override():
    cfg = RedactionConfig(custom_tokens={PiiCategory.EMAIL: "<HIDDEN_EMAIL>"})
    assert cfg.token_for(PiiCategory.EMAIL) == "<HIDDEN_EMAIL>"


def test_config_validation_errors():
    with pytest.raises(ValueError, match="At least one"):
        RedactionConfig(categories=())
    with pytest.raises(TypeError, match="Invalid category"):
        RedactionConfig(categories=("EMAIL",))  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="Invalid redaction mode"):
        RedactionConfig(mode="token")  # type: ignore[arg-type]


def test_redaction_result_audit_dict_never_contains_raw_text():
    match = PiiMatch(PiiCategory.EMAIL, 8, 25, "[EMAIL_REDACTED]", 17)
    res = RedactionResult(
        redacted_text="Contact [EMAIL_REDACTED]",
        matches=(match,),
        counts_by_category={"EMAIL": 1},
        contains_pii=True,
    )
    audit = res.to_audit_dict()
    assert audit["total_redactions"] == 1
    assert "redacted_text" not in audit
    assert audit["spans"][0]["category"] == "EMAIL"


def test_audit_summary_serialization():
    summary = AuditSummary(10, 4, 7, {"EMAIL": 5, "PHONE": 2}, "MODERATE")
    assert summary.to_dict()["risk_tier"] == "MODERATE"
