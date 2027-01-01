import pytest

from pii_redaction_kit.engine import luhn_check, redact_text
from pii_redaction_kit.schemas import PiiCategory, RedactionConfig, RedactionMode


def test_luhn_check_distinguishes_valid_cards_from_random_ids():
    # Standard synthetic test card number (passes Luhn)
    assert luhn_check("4532-0151-1283-0366") is True
    # Random 16-digit order number (fails Luhn)
    assert luhn_check("4532-0151-1283-0367") is False
    assert luhn_check("12345") is False


def test_redact_text_default_token_mode():
    sample = (
        "Patient Jordan Lee (jordan.lee@example.com, 902-555-0194, postal B3H 4R2) "
        "paid with 4532 0151 1283 0366 and ref SSN 123-45-6789."
    )
    result = redact_text(sample)
    assert result.contains_pii is True
    assert "[EMAIL_REDACTED]" in result.redacted_text
    assert "[PHONE_REDACTED]" in result.redacted_text
    assert "[POSTAL_REDACTED]" in result.redacted_text
    assert "[CARD_REDACTED]" in result.redacted_text
    assert "[GOV_ID_REDACTED]" in result.redacted_text
    assert "jordan.lee@example.com" not in result.redacted_text
    assert "4532" not in result.redacted_text
    assert sum(result.counts_by_category.values()) == 5


def test_allowlist_domains_preserves_internal_support_email():
    cfg = RedactionConfig(allowlist_domains=("acmecloud.com",))
    res = redact_text("Send to support@acmecloud.com and cc client@external.org", cfg)
    assert "support@acmecloud.com" in res.redacted_text
    assert "[EMAIL_REDACTED]" in res.redacted_text
    assert res.counts_by_category == {"EMAIL": 1}


def test_partial_mask_and_deterministic_hash_modes():
    partial_cfg = RedactionConfig(mode=RedactionMode.MASK_PARTIAL)
    partial = redact_text("Email alice@demo.io or call 416-555-0148", partial_cfg)
    assert "a***@demo.io" in partial.redacted_text
    assert "***-0148" in partial.redacted_text

    hash_cfg = RedactionConfig(mode=RedactionMode.HASH)
    h1 = redact_text("Email alice@demo.io", hash_cfg)
    h2 = redact_text("Email ALICE@DEMO.IO", hash_cfg)
    assert h1.redacted_text == h2.redacted_text
    assert "[EMAIL_" in h1.redacted_text


def test_non_card_16_digit_order_id_not_falsely_redacted():
    text = "Order tracking reference 4532-0151-1283-0367 confirmed."
    res = redact_text(text)
    assert res.contains_pii is False
    assert res.redacted_text == text


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        redact_text(12345)  # type: ignore[arg-type]
