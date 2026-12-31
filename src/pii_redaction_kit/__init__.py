"""Lightweight pre-AI Personally Identifiable Information (PII) detection and masking."""

from .engine import luhn_check, redact_text
from .reporting import (
    format_audit_json,
    format_audit_markdown,
    redact_batch,
    summarize_audit,
)
from .schemas import (
    AuditSummary,
    DEFAULT_TOKENS,
    PiiCategory,
    PiiMatch,
    RedactionConfig,
    RedactionMode,
    RedactionResult,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "AuditSummary",
    "DEFAULT_TOKENS",
    "PiiCategory",
    "PiiMatch",
    "RedactionConfig",
    "RedactionMode",
    "RedactionResult",
    "format_audit_json",
    "format_audit_markdown",
    "luhn_check",
    "redact_batch",
    "redact_text",
    "summarize_audit",
]
