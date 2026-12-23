# ADR-0001: Simulate source-system exports as files, not direct table writes

- **Status:** accepted
- **Date:** 2026-12-19
- **Deciders:** owner, Claude

## Context
We need mock operational data. A real Swedish restaurant does not "have tables": data lives in a certified
POS (receipts, Z-report), a booking system, the owner's Excel, PDFs from suppliers and online reviews.
The learning goals (ingestion, schema evolution, data quality, contracts, unstructured data) depend on
having that realistic landing step.

## Options considered
1. Generators write directly into Delta tables (fast, but skips ingestion learning).
2. Generators emit files shaped like each source system's export, landed in a UC Volume.

## Decision
Option 2. Each simulated system emits its own export format (POS → JSON receipts + CSV Z-report;
booking → CSV; owner → hand-kept CSV/XLSX; later PDFs, emails, reviews) into `landing` volumes.

## Consequences
- Ingestion from landing into `sources` (Auto Loader / pipelines) becomes a deliberate learning step in Phase 1.
- File names must be deterministic per simulated service for idempotency.
- A "CRM-like" unified guest view is built later (Phase 5) from these sources rather than simulated directly.
