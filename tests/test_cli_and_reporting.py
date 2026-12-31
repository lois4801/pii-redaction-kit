import json

from pii_redaction_kit.cli import main
from pii_redaction_kit.reporting import (
    format_audit_json,
    format_audit_markdown,
    redact_batch,
)


def test_redact_batch_and_risk_tiers():
    docs = [
        "General appointment inquiry for Tuesday morning.",
        "Reach Sam at sam@example.com or 902-555-0188.",
        "Card 4532-0151-1283-0366 on file.",
    ]
    results, summary = redact_batch(docs)
    assert len(results) == 3
    assert summary.documents_scanned == 3
    assert summary.documents_with_pii == 2
    assert summary.total_redactions == 3
    assert summary.risk_tier == "HIGH"

    audit_json = format_audit_json(summary)
    assert "sam@example.com" not in audit_json
    assert "4532" not in audit_json
    assert "HIGH" in format_audit_markdown(summary)


def test_clean_batch_reports_clean_tier():
    _, summary = redact_batch(["Hello world", "No sensitive data here"])
    assert summary.risk_tier == "CLEAN"
    assert summary.total_redactions == 0
    assert "None detected" in format_audit_markdown(summary)


def test_cli_inline_and_file_audit_modes(tmp_path, capsys):
    rc1 = main(["--text", "Email test@demo.org now"])
    assert rc1 == 0
    assert capsys.readouterr().out.strip() == "Email [EMAIL_REDACTED] now"

    f = tmp_path / "intake.txt"
    f.write_text("Phone 416-555-0199, postal M5V 2T6", encoding="utf-8")
    rc2 = main(["--input", str(f), "--audit-format", "json"])
    assert rc2 == 0
    parsed = json.loads(capsys.readouterr().out)
    assert parsed["total_redactions"] == 2
    assert parsed["risk_tier"] == "LOW"
