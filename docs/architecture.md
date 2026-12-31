# Architecture (target picture, evolves per phase)

```
 Source applications (simulated)        Unity Catalog (ADR-0006)
 ──────────────────────────────         ─────────────────────────────────────────────────
 POS / till (kassaregister)  ─┐
   receipts JSON, Z-report CSV │        trattoria_landing        files as delivered (volumes)
 Booking system               ├──▶        schemas: pos, booking, manual
   reservations CSV            │                 │
 Owner's files (manual)       │                 ▼
   staff, shifts, menus, PDFs  │        trattoria_sources        raw tables, append-only
 Reviews, emails (later)     ─┘          schemas: pos, booking, manual   (+ _ingested_at, _source_file)
                                                 │
                                                 ▼
                                        trattoria_dataproducts  published, one schema per product
                                          core:      close to ONE source table, lightly enriched
                                          composite: built only from other data products (max 2 levels)
                                                 │
                         Genie / Ontology · Agents · Dashboards · Neo4j (Azure)

                                        trattoria_ops            simulator state, logs (operators only)
```

## Unity Catalog naming (ADR-0006)
- Four catalogs: `trattoria_landing`, `trattoria_sources`, `trattoria_dataproducts`, `trattoria_ops`.
- Schemas: source application in landing/sources (`pos`, `booking`, `manual`); one data product per schema in
  `dataproducts` (`daily_sales`, `guest_360`), with property `product_type = core | composite`.
- Volumes are named `files`: `trattoria_landing.pos.files`, `trattoria_landing.manual.files` (documents under `documents/`).
  Simulation state: `trattoria_ops.simulator.state` (`state.json`). Catalogs are created by hand (ADR-0005); schemas and volumes by `bundle/resources/unity_catalog/` (`schemas.yml`, `volumes.yml`).
- Tables: singular `snake_case` entity names, e.g. `trattoria_sources.pos.receipt_line`. Tables in `sources`
  carry `_ingested_at`, `_source_file`.
- Fallback on Free Edition (catalog limits): one catalog (`workspace`) with prefixed schemas `landing_pos`, `sources_pos`, ...
- Consumers read only `dataproducts`.

## Simulation (Phase 0)
- A Databricks Job (serverless, deployed via a Declarative Automation Bundle) runs 4×/day.
- Each run: read `state.json` → generate one service's exports → write files to `trattoria_landing` → (later) ingest → advance state.
- The calendar starts on 2019-01-12 (ADR-0007). Business timestamps use the simulated clock; `_ingested_at` uses the real clock (UTC).
- `state.json` (volume `trattoria_ops.simulator.state`): `next` (date + service), `speed`, `credit` (carried-over fraction of a service),
  `services_done`, `last_service`. First service: Saturday 2019-01-12 lunch; Mondays are skipped. One run covers `speed × 2 / 4` services.
- The tick **never simulates the future**: a service runs only after its closing time has passed on the real clock, so the simulation stops by itself when it catches up.
- Per service the tick writes `service_markers/<date>_<service>.json` (so progress is visible), then (later) the generators, and the state **last**.
- Opening days: Monday is the weekly day off; holidays come from `opening_exception.csv` (landing manual volume): `closed`, `open` or `special` (e.g. dinner only), and a Monday holiday that is open moves the day off. A missing file stops the run on purpose (no guessing).
- Per tick the opening days of the service's ISO week and of the next week are written to `weekly_opening/<year>-W<ww>.csv` (Swedish week numbers = ISO 8601), so the roster can plan shifts ahead.
- Shifts (ADR-0012): per tick the generator rewrites `shift_plan/shift_plan_<year>-W<ww>.csv` for this and the next two ISO weeks and writes `shift_actual/<date>_<service>_shift_actual.csv` (both in `trattoria_landing.manual.files`). Inputs read from the same volume: `staff.csv`, `staffing_requirement.csv`, `opening_exception.csv`.
- Runs are **idempotent per simulated service** (file names include `sim_date` + `service`), so a retry never double-counts.

## Environments
| Env | Platform | Purpose |
|---|---|---|
| `dev` | Databricks Free Edition | Phases 0–6 |
| `azure` | Company Azure Databricks | Phases 7–8, Neo4j; budget ≈500 SEK/month |

## Testing and CI (ADR-0009)
- PR check = workflow `PR validate`: jobs `lint_test` (ruff, pytest on a GitHub runner) and `bundle_validate` run in parallel;
  job `validate` waits for both and is the required check. Deploy runs only after merge and owner approval.
- Spark tests (when the first PySpark function exists): pytest on the runner, Spark work on serverless compute through
  Databricks Connect, in a separate approved job that writes only to a test schema.

