# pii-redaction-kit

[![CI](https://github.com/lois4801/pii-redaction-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/lois4801/pii-redaction-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-047857)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-0D9488)
![License](https://img.shields.io/badge/license-MIT-059669)

A lightweight, zero-dependency Python package for **pre-Artificial Intelligence (AI) Personally Identifiable Information (PII) detection, Luhn-verified masking, and zero-leak compliance auditing**.

---

## 1. What This Repository Is For (Plain English)

Before customer chat messages, intake forms, or scanned Optical Character Recognition (OCR) documents ever reach an AI model or analytics log, sensitive personal details must be stripped out reliably—without accidentally mangling normal business identifiers like 16-digit order tracking numbers or internal support emails.

`pii-redaction-kit` provides a fast, deterministic privacy layer that:
- Detects **Emails**, **North American Phone Numbers**, **Canadian & US Postal Codes**, **Payment Card Numbers** (verified with the **Luhn checksum algorithm** to prevent false positives), and **Social Insurance Number (SIN) / Social Security Number (SSN)-shaped Government IDs**.
- Resolves overlapping pattern matches deterministically by priority and span length.
- Supports three masking modes: **Standard Tokens** (`[EMAIL_REDACTED]`), **Partial Masking** (`a***@demo.io`), and **Deterministic SHA-256 Pseudonym Hashes** (`[EMAIL_9f2a1c04]`).
- Produces a **zero-leak Audit Summary** (`CLEAN`, `LOW`, `MODERATE`, `HIGH` risk tiers) that never stores or prints raw sensitive text.

---

## 2. Where It Is Applied in the Live Lodeeka Suite

While the core commercial **Lodeeka** applications remain private software, `pii-redaction-kit` extracts the generic pre-AI sanitization utility layer applied inside **Shieldra AI** before downstream handoff to **Wayline AI**:

| Live Lodeeka App | Role in Ecosystem | How `pii-redaction-kit` Applies | Live URL |
| --- | --- | --- | --- |
| **Shieldra AI** | The Privacy Shield | Runs pre-AI PII detection and masking over live text, native Tesseract OCR scans, and multi-page PDFs with zero-leak audit logging. | [shieldra.lodeeka.com](https://shieldra.lodeeka.com) |
| **Wayline AI** | Voice & Chat Concierge | Consumes pre-redacted customer payloads so personal details never enter downstream prompt logs. | [wayline.lodeeka.com](https://wayline.lodeeka.com) |
| **Jay Lois Portfolio Hub** | Live Engineering Showcase | Full architecture, role matrix, and verified accomplishments across the Lodeeka suite. | [engrjaylois.lodeeka.com](https://engrjaylois.lodeeka.com) |

---

## 3. Animated Visual Walkthrough

### End-to-End Pre-AI Privacy Sanitization Workflow

![End-to-End Pre-AI Privacy Sanitization Pipeline](assets/workflow-process.gif)

**What you are seeing:** Raw intake text or OCR output from **Shieldra AI** enters the multi-entity scanner (`engine.py`). Candidate spans pass through the Luhn payment-card checksum and domain allowlist filter so ordinary order IDs and approved internal addresses stay intact. Overlapping matches are resolved by priority, sensitive spans are masked, and two clean outputs emerge: a **sanitized payload** safe for **Wayline AI** and a **zero-leak compliance audit summary** containing only category counts and risk tiers.

### False-Positive Guard & Risk-Tier Decision Tree

![False-Positive Guard and Risk-Tier Decision Logic](assets/decision-tree.gif)

**What you are seeing:** Every candidate span detected by regex is tested before masking. If a 16-digit number fails the Luhn checksum or an email belongs to an allowlisted company domain, it is preserved untouched so business context is never lost. Valid matches go through priority overlap resolution (`Card > Gov ID > Email > Phone > Postal`). Payment cards and government IDs automatically elevate the document's audit summary to `HIGH` sensitivity, while contact-only redactions classify as `LOW` or `MODERATE`.

### Modular Privacy Architecture & Shieldra Boundary

![Modular Privacy Architecture and Shieldra Boundary](assets/architecture-flow.gif)

**What you are seeing:** The package separates privacy contracts (`schemas.py`), stateless detection/masking (`engine.py`), and batch compliance reporting/CLI (`reporting.py & cli.py`) across three focused Pull Requests—each gated by GitHub Actions Continuous Integration (CI) across Python 3.11 and 3.12 (15/15 passing tests). This clean interface lets **Shieldra AI** embed the generic redactor while keeping all proprietary Lodeeka workflows private.

---

## 4. Quickstart & Runnable Example

```bash
git clone https://github.com/lois4801/pii-redaction-kit.git
cd pii-redaction-kit
pip install -e ".[dev]"
pytest -v
```

```python
from pii_redaction_kit import RedactionConfig, redact_batch, format_audit_markdown

cfg = RedactionConfig(allowlist_domains=("lodeeka.com",))
docs = [
    "Reach support@lodeeka.com or client@example.org at 902-555-0194 (B3H 4R2).",
    "Order #4532-0151-1283-0367 confirmed; card 4532-0151-1283-0366 charged.",
]
results, summary = redact_batch(docs, config=cfg)
for r in results:
    print(r.redacted_text)
print(format_audit_markdown(summary))
```

---

## 5. Logical Pull Request (PR) Breakdown & Quality Gates

Every component was delivered through **small, logically scoped, independently reviewable Pull Requests**:

| PR | Branch | Scope | Why Scoped Separately | Link |
| --- | --- | --- | --- | --- |
| **PR #1** | `feat/core-schemas` | PII category enums, redaction config validation & zero-leak audit schemas + unit tests | Locks the zero-leak audit contract first so reviewers verify raw PII can never enter logs. | [View PR #1](https://github.com/lois4801/pii-redaction-kit/pull/1) |
| **PR #2** | `feat/core-engine` | Compiled detectors, Luhn checksum guard, overlap resolver & 3 mask modes + edge-case tests | Isolates regex boundaries and false-positive prevention for focused security review. | [View PR #2](https://github.com/lois4801/pii-redaction-kit/pull/2) |
| **PR #3** | `feat/cli-and-reporting` | Batch redactor, risk-tier audit classifier, JSON/Markdown formatters & CLI + integration tests | Keeps stateless detection decoupled from batch orchestration and CLI I/O. | [View PR #3](https://github.com/lois4801/pii-redaction-kit/pull/3) |
| **PR #4** | `docs/animated-readme-and-architecture` | Studio-grade animated workflow, decision-tree, and architecture GIFs + executive walkthrough | Keeps visual documentation assets separate from runtime code changes. | [View PR #4](https://github.com/lois4801/pii-redaction-kit/pull/4) |

---

Built by **Jay Lois** · [Portfolio Hub](https://engrjaylois.lodeeka.com) · MIT License
