"""Core pre-AI Personally Identifiable Information (PII) detection and masking engine."""

from __future__ import annotations

import hashlib
import re
from collections import Counter

from .schemas import PiiCategory, PiiMatch, RedactionConfig, RedactionMode, RedactionResult

# Priority order when two patterns overlap (higher priority wins before longest-span tiebreaker)
_CATEGORY_PRIORITY: dict[PiiCategory, int] = {
    PiiCategory.CREDIT_CARD: 5,
    PiiCategory.GOV_ID: 4,
    PiiCategory.EMAIL: 3,
    PiiCategory.PHONE: 2,
    PiiCategory.POSTAL_CODE: 1,
}

_PATTERNS: dict[PiiCategory, re.Pattern[str]] = {
    PiiCategory.EMAIL: re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),
    PiiCategory.PHONE: re.compile(
        r"(?<!\w)(?:\+?1[-.\s]?)?(?:\(\d{3}\)|\d{3})[-.\s]\d{3}[-.\s]\d{4}(?!\w)"
    ),
    PiiCategory.POSTAL_CODE: re.compile(
        r"\b(?:[ABCEGHJ-NPRSTVXY]\d[ABCEGHJ-NPRSTV-Z][\s-]?\d[ABCEGHJ-NPRSTV-Z]\d|\d{5}(?:-\d{4})?)\b",
        re.IGNORECASE,
    ),
    PiiCategory.CREDIT_CARD: re.compile(
        r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"
    ),
    PiiCategory.GOV_ID: re.compile(
        r"(?<!\d)(?:\d{3}-\d{2}-\d{4}|\d{3}-\d{3}-\d{3})(?!\d)"
    ),
}


def luhn_check(raw_number: str) -> bool:
    """Validate a candidate payment card number using the Luhn checksum algorithm."""
    digits = [int(ch) for ch in raw_number if ch.isdigit()]
    if not 13 <= len(digits) <= 19:
        return False
    checksum = 0
    parity = len(digits) % 2
    for idx, digit in enumerate(digits):
        if idx % 2 == parity:
            digit *= 2
            if digit > 9:
                digit -= 9
        checksum += digit
    return checksum % 10 == 0


def _mask_partial(category: PiiCategory, raw_value: str) -> str:
    """Return a partially masked string preserving minimal non-sensitive shape."""
    if category == PiiCategory.EMAIL and "@" in raw_value:
        local, domain = raw_value.split("@", 1)
        return f"{local[:1]}***@{domain}"
    if category in (PiiCategory.CREDIT_CARD, PiiCategory.PHONE, PiiCategory.GOV_ID):
        digits = [ch for ch in raw_value if ch.isdigit()]
        tail = "".join(digits[-4:]) if len(digits) >= 4 else "****"
        return f"***-{tail}"
    return f"{raw_value[:2]}***"


def _hash_token(category: PiiCategory, raw_value: str) -> str:
    """Return a deterministic short SHA-256 pseudonym token."""
    digest = hashlib.sha256(raw_value.strip().lower().encode("utf-8")).hexdigest()[:8]
    return f"[{category.value}_{digest}]"


def _format_replacement(category: PiiCategory, raw_value: str, config: RedactionConfig) -> str:
    if config.mode == RedactionMode.TOKEN:
        return config.token_for(category)
    if config.mode == RedactionMode.MASK_PARTIAL:
        return _mask_partial(category, raw_value)
    return _hash_token(category, raw_value)


def redact_text(text: str, config: RedactionConfig | None = None) -> RedactionResult:
    """Detect and mask configured PII categories in text without leaking raw values into metadata."""
    if not isinstance(text, str):
        raise TypeError("text must be a string.")
    cfg = config or RedactionConfig()
    allowlist = {d.lower().lstrip("@") for d in cfg.allowlist_domains}

    candidates: list[tuple[int, int, PiiCategory, str]] = []
    for category in cfg.categories:
        pattern = _PATTERNS[category]
        for match in pattern.finditer(text):
            raw_val = match.group(0)
            if category == PiiCategory.CREDIT_CARD:
                if cfg.require_luhn_for_cards and not luhn_check(raw_val):
                    continue
            if category == PiiCategory.EMAIL and allowlist:
                domain = raw_val.split("@", 1)[1].lower()
                if domain in allowlist:
                    continue
            candidates.append((match.start(), match.end(), category, raw_val))

    # Resolve overlapping spans: highest priority first, then longest span, then earliest start
    candidates.sort(
        key=lambda item: (-_CATEGORY_PRIORITY[item[2]], -(item[1] - item[0]), item[0])
    )
    selected: list[tuple[int, int, PiiCategory, str]] = []
    for start, end, cat, raw_val in candidates:
        if any(not (end <= s or start >= e) for s, e, _, _ in selected):
            continue
        selected.append((start, end, cat, raw_val))

    selected.sort(key=lambda item: item[0])

    parts: list[str] = []
    matches: list[PiiMatch] = []
    counts: Counter[str] = Counter()
    cursor = 0
    for start, end, cat, raw_val in selected:
        parts.append(text[cursor:start])
        replacement = _format_replacement(cat, raw_val, cfg)
        parts.append(replacement)
        matches.append(
            PiiMatch(
                category=cat,
                start=start,
                end=end,
                replacement=replacement,
                length=end - start,
            )
        )
        counts[cat.value] += 1
        cursor = end
    parts.append(text[cursor:])

    return RedactionResult(
        redacted_text="".join(parts),
        matches=tuple(matches),
        counts_by_category=dict(counts),
        contains_pii=bool(matches),
    )
