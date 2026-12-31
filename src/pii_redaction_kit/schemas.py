"""Typed schemas and configuration validation for pii-redaction-kit."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class PiiCategory(str, Enum):
    """Supported Personally Identifiable Information (PII) entity categories."""

    EMAIL = "EMAIL"
    PHONE = "PHONE"
    POSTAL_CODE = "POSTAL_CODE"
    CREDIT_CARD = "CREDIT_CARD"
    GOV_ID = "GOV_ID"


class RedactionMode(str, Enum):
    """Replacement strategy applied to detected PII spans."""

    TOKEN = "token"
    MASK_PARTIAL = "mask_partial"
    HASH = "hash"


DEFAULT_TOKENS: dict[PiiCategory, str] = {
    PiiCategory.EMAIL: "[EMAIL_REDACTED]",
    PiiCategory.PHONE: "[PHONE_REDACTED]",
    PiiCategory.POSTAL_CODE: "[POSTAL_REDACTED]",
    PiiCategory.CREDIT_CARD: "[CARD_REDACTED]",
    PiiCategory.GOV_ID: "[GOV_ID_REDACTED]",
}


@dataclass(frozen=True)
class RedactionConfig:
    """Configuration controlling which PII categories are detected and how they are masked."""

    categories: tuple[PiiCategory, ...] = (
        PiiCategory.EMAIL,
        PiiCategory.PHONE,
        PiiCategory.POSTAL_CODE,
        PiiCategory.CREDIT_CARD,
        PiiCategory.GOV_ID,
    )
    mode: RedactionMode = RedactionMode.TOKEN
    custom_tokens: dict[PiiCategory, str] = field(default_factory=dict)
    allowlist_domains: tuple[str, ...] = field(default_factory=tuple)
    require_luhn_for_cards: bool = True

    def __post_init__(self) -> None:
        if not self.categories:
            raise ValueError("At least one PiiCategory must be enabled.")
        for cat in self.categories:
            if not isinstance(cat, PiiCategory):
                raise TypeError(f"Invalid category: {cat!r}")
        if not isinstance(self.mode, RedactionMode):
            raise TypeError(f"Invalid redaction mode: {self.mode!r}")

    def token_for(self, category: PiiCategory) -> str:
        return self.custom_tokens.get(category, DEFAULT_TOKENS[category])


@dataclass(frozen=True)
class PiiMatch:
    """Metadata for a single detected PII span (never stores raw sensitive value in audit export)."""

    category: PiiCategory
    start: int
    end: int
    replacement: str
    length: int

    def to_audit_dict(self) -> dict[str, Any]:
        return {
            "category": self.category.value,
            "start": self.start,
            "end": self.end,
            "replacement": self.replacement,
            "length": self.length,
        }


@dataclass(frozen=True)
class RedactionResult:
    """Result of redacting a single text payload."""

    redacted_text: str
    matches: tuple[PiiMatch, ...]
    counts_by_category: dict[str, int]
    contains_pii: bool

    def to_audit_dict(self) -> dict[str, Any]:
        return {
            "contains_pii": self.contains_pii,
            "total_redactions": len(self.matches),
            "counts_by_category": dict(self.counts_by_category),
            "spans": [m.to_audit_dict() for m in self.matches],
        }


@dataclass(frozen=True)
class AuditSummary:
    """Aggregate zero-leak compliance audit summary across one or more documents."""

    documents_scanned: int
    documents_with_pii: int
    total_redactions: int
    counts_by_category: dict[str, int]
    risk_tier: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
