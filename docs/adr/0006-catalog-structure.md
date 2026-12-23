# ADR-0006: Catalog structure: landing, sources, data products, ops

- **Status:** accepted
- **Date:** 2026-12-19
- **Deciders:** owner, Claude
- **Supersedes:** the Unity Catalog part of ADR-0004 and the catalog names in ADR-0005

## Context
The first design used one catalog with medallion schemas (`bronze`, `silver`, `gold`). The owner prefers a
data-mesh style: organise by source application and by data product, and avoid quality-level names.
The workspace is shared, so catalog names carry the project prefix to avoid clashes.

## Decision
Four catalogs, each with one job:

| Catalog | Holds | Schema = | Objects |
|---|---|---|---|
| `trattoria_landing` | files exactly as delivered (CSV, JSON, Excel, PDF) | source application (`pos`, `booking`, `manual`) | volumes (`files`) |
| `trattoria_sources` | raw tables loaded from landing, append-only, with `_ingested_at` and `_source_file` | source application (same names as landing) | tables |
| `trattoria_dataproducts` | everything published to consumers | **one data product** | tables |
| `trattoria_ops` | platform and simulator operations: state, logs | component (`simulator`) | volumes, tables |

Two kinds of data product, shown by the schema property `product_type = core | composite` and in the schema comment:
- **Core data product:** built from **one source application**. It stays close to the source table and may be
  lightly changed: typing, column fixes, de-duplication, and enrichment with reference data (e.g. country codes).
- **Composite data product:** built **only from other data products** (core or composite) in `dataproducts`.
  Maximum two levels of composite (composite on composite), no cycles; lineage flows one way. The owner is
  responsible for checking this in governance reviews.

Rules:
1. Consumers (people, Genie, agents, dashboards) read **only** `dataproducts`. `landing` and `sources` are
   producer-internal, `ops` is for operators.
2. One schema per data product; schema names are business names (`daily_sales`, `guest_360`), singular entity
   tables inside. Each data product has an owner and a data contract in `contracts/<product>/`.
3. A source application keeps the same schema name in `landing` and `sources`. Many source applications can feed
   one composite product; one source application can feed several core products.
4. The words bronze, silver and gold are not used in code or docs (the glossary maps them for learning).
5. Volumes are named `files`; subfolders inside carry the content (`documents/menu/`, `receipts/2019/01/`).

Owner choice: the catalog is spelled `trattoria_dataproducts` (one word), the only name that is not
strict snake_case word-by-word; keep it exactly like this everywhere.

## Consequences
- The four catalogs are created by hand and owned by the owner group (ADR-0005); consumers later get only
  `SELECT` on `dataproducts`.
- Free Edition may limit the number of catalogs. The deploy is the real test. Fallback: one catalog and prefixed
  schemas (`landing_pos`, `sources_pos`, ...).
- The bundle cannot set Unity Catalog *governed tags*; `product_type` is a schema property now, a governed tag
  can be added with SQL later.
- Business documents land in `trattoria_landing.manual` under `documents/`.
