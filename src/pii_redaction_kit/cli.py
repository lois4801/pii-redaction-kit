"""Command-line interface for pii-redaction-kit."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .engine import redact_text
from .reporting import format_audit_json, format_audit_markdown, summarize_audit
from .schemas import RedactionConfig, RedactionMode


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pii-redaction-kit",
        description="Redact Personally Identifiable Information (PII) before AI processing.",
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", help="Inline text to redact.")
    src.add_argument("--input", help="Path to a UTF-8 text file to redact.")
    parser.add_argument(
        "--mode",
        choices=[m.value for m in RedactionMode],
        default=RedactionMode.TOKEN.value,
        help="Replacement strategy.",
    )
    parser.add_argument(
        "--audit-format",
        choices=["none", "json", "markdown"],
        default="none",
        help="Emit zero-leak audit summary instead of redacted text.",
    )
    args = parser.parse_args(argv)

    raw_text = args.text if args.text is not None else Path(args.input).read_text(encoding="utf-8")
    cfg = RedactionConfig(mode=RedactionMode(args.mode))
    result = redact_text(raw_text, config=cfg)

    if args.audit_format == "json":
        summary = summarize_audit([result])
        print(format_audit_json(summary))
    elif args.audit_format == "markdown":
        summary = summarize_audit([result])
        print(format_audit_markdown(summary))
    else:
        print(result.redacted_text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
