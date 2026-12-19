# ADR-0002: Business documents as Markdown source of truth, rendered later

- **Status:** accepted
- **Date:** 2026-12-19
- **Deciders:** owner, Claude

## Context
Business documents (menu, handbook, supplier register, policies) are both context for development and
future unstructured data for the lakehouse. They are co-authored with the owner and will change over time.

## Options considered
1. Write PDFs/DOCX directly (realistic but not diffable).
2. Markdown in git as source of truth; render to PDF/DOCX "as the owner would have them" and upload to a Volume.
3. Markdown only, ingested as-is.

## Decision
Option 2. Markdown with YAML front-matter in `business/`; a renderer (later) produces `business/_rendered/` (git-ignored) and uploads to `landing.documents`.

## Consequences
- Versions are reviewable in git; seasonal menus are new versions with `effective_from`.
- Front-matter becomes ingestion metadata.
- Realistic formatting quirks (scans, layouts) can be added at render time.
