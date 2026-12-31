# ADR-0004: Naming convention for jobs and Unity Catalog objects

- **Status:** accepted
- **Date:** 2026-12-19
- **Deciders:** owner, Claude

## Context
Names of jobs, pipelines, schemas, volumes and tables spread everywhere (code, logs, permissions, dashboards)
and are painful to change later. Bundle `mode: development` also prefixes names, which hides what the real name is.

## Decision
- Everything is lowercase ASCII **snake_case**.
- **Jobs and pipelines:** `<domain>_<purpose>_<action>`, e.g. `sim_service_tick`, `ingest_pos_receipts`,
  `build_daily_sales`. Domains so far: `sim`, `ingest`, `build`, `quality`, `export`.
- The bundle resource key and the deployed `name` are identical. No environment, owner or version in the name.
- **Unity Catalog:** catalog, schema and volume structure is defined in ADR-0006 (supersedes the first version here).
  Tables are singular entities (`receipt`, `receipt_line`, `reservation`).
- Environments are separated by workspace or catalog, not by name prefixes (revisit when the Azure target exists).
- A test (`tests/test_bundle_config.py`) enforces the pattern.
- **Job tags (added 2026-12-31):** every job carries `project: trattoria_vasastan`, `domain` (= the name prefix), `phase` (roadmap phase that created it, e.g. `phase_0`) and `managed_by: bundle`, so the project's jobs are easy to find in a shared workspace (filter on tag `project`). Enforced by a test. Unity Catalog objects cannot be tagged from the bundle (ADR-0006).

## Consequences
- Names are predictable and easy to filter; renaming a job's resource key makes the bundle replace it.
- New domains need an entry in this ADR before use.
