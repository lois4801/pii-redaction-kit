<div align="center">

<img src="assets/hero-banner.svg" alt="pii-redaction-kit — Nocturne Onyx & Cerulean Shield" width="1000">

<br/>

[![CI](https://github.com/lois4801/pii-redaction-kit/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/pii-redaction-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-0D1117?style=flat-square&labelColor=3B82F6)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-1E293B?style=flat-square)
![Tests](https://img.shields.io/badge/tests-23%20passing-10B981?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p><strong>PII Redaction Kit</strong> — Zero-dependency pre-LLM PII scrubbing for emails, phones, postal codes, government IDs, and Luhn-validated credit cards with TOKEN, MASK, and HASH modes.</p>

</div>

---

## 1. Architecture & Workflow Visuals

### Visual 1: Architecture Flow

<div align="center">
  <img src="assets/architecture-flow.gif" alt="pii-redaction-kit — Architecture Flow" width="940">
</div>

**What this visual shows and why it matters:** Shows untrusted user text passing through Pattern & Luhn Detectors, Domain Allowlist Filtering, and Reversible/Hash Redaction before reaching downstream AI models.

### Visual 2: Decision Tree

<div align="center">
  <img src="assets/decision-tree.gif" alt="pii-redaction-kit — Decision Tree" width="940">
</div>

**What this visual shows and why it matters:** Visualizes how each detected entity is classified, validated (e.g., Luhn check), checked against allowlists, and transformed by redaction mode.

### Visual 3: Workflow Process

<div align="center">
  <img src="assets/workflow-process.gif" alt="pii-redaction-kit — Workflow Process" width="940">
</div>

**What this visual shows and why it matters:** Walks through batch document scanning, redaction span tracking, and compliance report generation.

---

## 2. Why This Matters

Sending raw customer messages straight to third-party LLM APIs creates immediate privacy and regulatory exposure. This library intercepts and scrubs five PII categories before inference—with domain allowlists, Luhn card verification to eliminate false positives, and structured compliance audit summaries.

---

## 3. Module & Capability Matrix

| Module | Core Primitives | Guarantees & Failure Modes Handled |
| --- | --- | --- |
| `engine.py` | redact_text, luhn_check | Deterministic regex + Luhn detection supporting TOKEN, MASK_PARTIAL, and deterministic HASH modes |
| `reporting.py` | redact_batch, summarize_audit, format_audit_json, format_audit_markdown | Batch document scrubbing with executive JSON and Markdown compliance summaries |
| `schemas.py / cli.py` | RedactionConfig, PiiCategory, pii-redaction-kit CLI | Configurable category filters, domain allowlists, and runnable CLI |

---

## 4. Quickstart & Runnable Walkthrough

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
pii-redaction-kit --help
```

---

## Multi-Language Implementations (TypeScript, Go, Java, C, C# / .NET 8 & SQLite SQL)

Alongside the primary Python package in `src/`, this repository includes native, zero-dependency domain implementations of **PII Detection & Deterministic Redaction Engine** under `implementations/` so engineering teams can adopt or benchmark the same core logic across polyglot stacks:

| Language / Runtime | Directory | Run / Verification Command |
| :--- | :--- | :--- |
| **TypeScript (Node 24)** | `implementations/typescript/` | `node --test implementations/typescript/index.test.ts` |
| **Go (1.21+)** | `implementations/go/` | `cd implementations/go && go test -v ./...` |
| **Java (21 LTS)** | `implementations/java/` | `cd implementations/java && javac CoreEngine.java CoreEngineTest.java && java CoreEngineTest` |
| **C (C11 / GCC)** | `implementations/c/` | `gcc -std=c11 -Wall -Wextra -Werror implementations/c/core.c implementations/c/test_core.c -lm -o /tmp/test_core && /tmp/test_core` |
| **C# / .NET 8 (xUnit)** | `implementations/csharp/` | `dotnet test implementations/csharp/CoreEngine.csproj` |
| **SQLite SQL** | `implementations/sql/` | `python3 -c "import sqlite3; c=sqlite3.connect(':memory:'); c.executescript(open('implementations/sql/schema.sql').read()); print('SQLite schema & seed OK')"` |

---

## 5. Verification & Quality Summary

| Check | Status | Details |
| --- | --- | --- |
| Automated Test Suite | Passing (`23` tests) | Covers core paths, boundary conditions, failure/recovery, adversarial inputs, and CLI smoke tests |
| Visual Identity | Bespoke Luxury Theme | `Nocturne Onyx & Cerulean Shield` animated SVG hero (`assets/hero-banner.svg`) + animated workflow visual(s) |
| Runtime Footprint | `0 runtime` | Deterministic, local-first execution with reproducible seeds |
| Security & IP Hygiene | Verified (`0` leaks) | Zero secrets, zero private URLs, zero external credentials — see [`SECURITY.md`](SECURITY.md) |

---

## 6. Security & Scope Boundary

This repository is strictly a **standalone, synthetic open-source reference kit** designed for reproducible engineering verification, architecture evaluation, and CI testing. It contains **no production credentials, no private endpoints, and no proprietary application internals**. See [`SECURITY.md`](SECURITY.md) for responsible disclosure guidelines and [`LICENSE`](LICENSE) for MIT licensing terms.
