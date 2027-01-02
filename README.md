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
---

## Multi-Language Proof Suite

This repository is part of a **37-repository polyglot open-source engineering suite** spanning 7 production languages and infrastructure stacks. Explore the full [AI Engineering Proof Hub](https://github.com/lois4801/ai-engineering-proof-hub) or jump directly to native flagship repositories:

| Language / Stack | Flagship Repository | Focus Area |
| :--- | :--- | :--- |
| **Python** | [ai-systems-engineering-capstone-kit](https://github.com/lois4801/ai-systems-engineering-capstone-kit) | Unified 6-role AI, ML, Gen AI, Agentic, SWE & FDE primitives |
| **TypeScript** | [ts-agentic-streaming-sdk-kit](https://github.com/lois4801/ts-agentic-streaming-sdk-kit) | SSE/NDJSON streaming, incremental PII redaction & HITL tool sandbox |
| **Go** | [go-ai-gateway-rate-limiter](https://github.com/lois4801/go-ai-gateway-rate-limiter) | Race-free sharded rate limiter, failover router & idempotency middleware |
| **Java 21** | [java-enterprise-ai-workflow-engine](https://github.com/lois4801/java-enterprise-ai-workflow-engine) | Immutable DAG Saga orchestrator, tenant RBAC & SHA-256 audit ledger |
| **C# / .NET 8** | [dotnet-ai-adapter-kit](https://github.com/lois4801/dotnet-ai-adapter-kit) | Enterprise .NET AI provider adapter, circuit breaker & escalation hooks |
| **SQL / dbt** | [sql-dbt-data-quality-kit](https://github.com/lois4801/sql-dbt-data-quality-kit) | ELT runner, data quality gates & dbt staging/mart schema tests |
| **Terraform HCL** | [multicloud-ai-terraform-iac](https://github.com/lois4801/multicloud-ai-terraform-iac) | Multi-cloud AI infrastructure, budget guardrails & policy-as-code |
