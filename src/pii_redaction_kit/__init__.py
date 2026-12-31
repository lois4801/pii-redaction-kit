"""Lightweight pre-AI Personally Identifiable Information (PII) detection and masking."""

from .engine import luhn_check, redact_text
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
    "luhn_check",
    "redact_text",
]
