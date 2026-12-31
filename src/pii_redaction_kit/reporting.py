"""Batch redaction and zero-leak compliance audit reporting."""

from __future__ import annotations

import json
from collections import Counter
from typing import Sequence

from .engine import redact_text
from .schemas import AuditSummary, PiiCategory, RedactionConfig, RedactionResult

_HIGH_SENSITIVITY = {PiiCategory.CREDIT_CARD.value, PiiCategory.GOV_ID.value}


def redact_batch(
    documents: Sequence[str],
    config: RedactionConfig | None = None,
) -> tuple[list[RedactionResult], AuditSummary]:
    """Redact a batch of text documents and return both results and a zero-leak AuditSummary."""
    results = [redact_text(doc, config=config) for doc in documents]
    return results, summarize_audit(results)


def summarize_audit(results: Sequence[RedactionResult]) -> AuditSummary:
    """Aggregate redaction counts and classify privacy risk tier without storing raw PII."""
    counts: Counter[str] = Counter()
    docs_with_pii = 0
    for res in results:
        if res.contains_pii:
            docs_with_pii += 1
        for cat, n in res.counts_by_category.items():
            counts[cat] += n

    total_redactions = sum(counts.values())
    if total_redactions == 0:
        risk_tier = "CLEAN"
    elif any(counts[cat] > 0 for cat in _HIGH_SENSITIVITY):
        risk_tier = "HIGH"
    elif total_redactions >= 5:
        risk_tier = "MODERATE"
    else:
        risk_tier = "LOW"

    return AuditSummary(
        documents_scanned=len(results),
        documents_with_pii=docs_with_pii,
        total_redactions=total_redactions,
        counts_by_category=dict(counts),
        risk_tier=risk_tier,
    )


def format_audit_json(summary: AuditSummary) -> str:
    """Serialize a zero-leak AuditSummary to indented JSON."""
    return json.dumps(summary.to_dict(), indent=2)


def format_audit_markdown(summary: AuditSummary) -> str:
    """Render a zero-leak Markdown compliance audit summary."""
    lines = [
        f"### Pre-AI Privacy Redaction Audit (Risk Tier: {summary.risk_tier})",
        "",
        f"- **Documents Scanned**: `{summary.documents_scanned}`",
        f"- **Documents Containing PII**: `{summary.documents_with_pii}`",
        f"- **Total Spans Redacted**: `{summary.total_redactions}`",
        "",
        "| PII Category | Redacted Count |",
        "| --- | --- |",
    ]
    if summary.counts_by_category:
        for cat, count in sorted(summary.counts_by_category.items()):
            lines.append(f"| `{cat}` | `{count}` |")
    else:
        lines.append("| None detected | `0` |")
    return "\n".join(lines)
