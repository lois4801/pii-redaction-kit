import json
import pytest

from pii_redaction_kit.engine import luhn_check, redact_text
from pii_redaction_kit.reporting import format_audit_json, format_audit_markdown, redact_batch, summarize_audit
from pii_redaction_kit.schemas import PiiCategory, RedactionConfig, RedactionMode


def test_luhn_check_rejects_short_and_non_digits():
    assert luhn_check("12345") is False
    assert luhn_check("not-a-card") is False


def test_redact_text_hash_mode_produces_deterministic_tokens():
    cfg = RedactionConfig(mode=RedactionMode.HASH)
    r1 = redact_text("Email alice@example.org for details.", cfg)
    r2 = redact_text("Email alice@example.org for details.", cfg)
    assert "alice@example.org" not in r1.redacted_text
    assert r1.redacted_text == r2.redacted_text


def test_redact_text_mask_partial_mode_masks_email():
    cfg = RedactionConfig(mode=RedactionMode.MASK_PARTIAL)
    r = redact_text("Contact bob.smith@example.org now.", cfg)
    assert "bob.smith@example.org" not in r.redacted_text
    assert len(r.matches) >= 1


def test_redact_text_allowlist_domain_preserves_allowed_email():
    cfg = RedactionConfig(allowlist_domains=("safe-corp.example",))
    r = redact_text("Send to ops@safe-corp.example and leak@other.example", cfg)
    assert "ops@safe-corp.example" in r.redacted_text
    assert "leak@other.example" not in r.redacted_text


def test_redact_text_category_filter_only_redacts_selected():
    cfg = RedactionConfig(categories=(PiiCategory.EMAIL,))
    r = redact_text("Email a@b.example or call 416-555-0199", cfg)
    assert "a@b.example" not in r.redacted_text
    assert "416-555-0199" in r.redacted_text


def test_redact_batch_and_audit_json_markdown_formats():
    results, summary = redact_batch([
        "First user@example.com",
        "Second clean message with no PII",
        "Third phone 555-234-5678",
    ])
    assert len(results) == 3
    j = json.loads(format_audit_json(summary))
    assert j["documents_scanned"] == 3
    md = format_audit_markdown(summary)
    assert "3" in md


def test_redact_empty_string_returns_zero_matches():
    r = redact_text("")
    assert r.redacted_text == ""
    assert len(r.matches) == 0


def test_summarize_audit_empty_batch():
    s = summarize_audit([])
    assert s.documents_scanned == 0
    assert s.total_redactions == 0
