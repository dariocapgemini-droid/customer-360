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
  `build_gold_daily_kpis`. Domains so far: `sim`, `ingest`, `build`, `quality`, `export`.
- The bundle resource key and the deployed `name` are identical. No environment, owner or version in the name.
- **Unity Catalog:** catalog `trattoria`; schemas are the layer (`landing`, `bronze`, `silver`, `gold`, `ops`);
  volumes are the source system (`pos`, `booking`, `manual`, `documents`, `sim`); tables are singular entities
  (`receipt`, `receipt_line`, `reservation`).
- Environments are separated by workspace or catalog, not by name prefixes (revisit when the Azure target exists).
- A test (`tests/test_bundle_config.py`) enforces the pattern.

## Consequences
- Names are predictable and easy to filter; renaming a job's resource key makes the bundle replace it.
- New domains need an entry in this ADR before use.
