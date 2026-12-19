# Architecture (target picture, evolves per phase)

```
 Source systems (simulated)            Unity Catalog
 ───────────────────────────           ──────────────────────────────────────────────
 POS / till (kassaregister)  ─┐
   receipts JSON, Z-report CSV │      landing (Volume: files as delivered)
 Booking system               ├──▶     │
   reservations CSV            │       ▼
 Owner's Excel / CSV          │      bronze  (raw tables, append-only, + ingest metadata)
   staff, shifts, menu prices  │       │
 Business documents (PDF)     │       ▼
   menu, invoices, handbook    │      silver  (cleaned, conformed: receipt, receipt_line,
 Reviews, emails              ─┘               menu_item, reservation, shift, supplier…)
                                       │
                                       ▼
                                     gold    (KPIs: covers, avg spend, food/labour cost %,
                                               no-show rate; later Customer 360, data products)
                                       │
                         Genie / Ontology · Agents · Dashboards · Neo4j (Azure)
```

## Unity Catalog naming
- Preferred: catalog `trattoria`, schemas `landing`, `bronze`, `silver`, `gold`, `ops` (state, logs).
- Fallback on Free Edition (if catalog creation is restricted): catalog `workspace`, schemas `trattoria_landing`, `trattoria_bronze`, …
- Volumes: `landing.pos`, `landing.booking`, `landing.manual`, `landing.documents`; `ops.sim` for `state.json` (created by `bundle/resources/unity_catalog.yml`, ADR-0005).
- Tables: singular `snake_case` entity names, e.g. `silver.receipt_line`. Every bronze table carries `_ingested_at`, `_source_file`.

## Simulation (Phase 0)
- A Databricks Job (serverless, deployed via a Declarative Automation Bundle) runs 4×/day.
- Each run: read `state.json` → generate one service's exports → write files to landing → (later) ingest → advance state.
- Runs are **idempotent per simulated service** (file names include `sim_date` + `service`), so a retry never double-counts.

## Environments
| Env | Platform | Purpose |
|---|---|---|
| `dev` | Databricks Free Edition | Phases 0–6 |
| `azure` | Company Azure Databricks | Phases 7–8, Neo4j; budget ≈500 SEK/month |
