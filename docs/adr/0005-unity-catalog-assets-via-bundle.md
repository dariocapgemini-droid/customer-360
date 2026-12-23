# ADR-0005: Unity Catalog assets: catalogs by hand, the rest through the bundle

- **Status:** accepted (revised 2026-12-23 after the first deploy)
- **Date:** 2026-12-19
- **Deciders:** owner, Claude

## Context
We want Unity Catalog assets reproducible and reviewed like code. The first attempt declared the catalogs in the
bundle. The first deploy failed with `INVALID_STATE: Metastore storage root URL does not exist. Default Storage is
enabled in your account`: on Free Edition the API cannot create a catalog without a storage location, and an
external location is not available. The UI creates catalogs on Default Storage.

## Decision
- The four catalogs (ADR-0006) are created **once by hand in the UI** with Default Storage, owned by the owner group.
- The bundle (`bundle/resources/unity_catalog/` (`schemas.yml`, `volumes.yml`)) declares **schemas and volumes** inside them, and jobs.
- The service principal that deploys needs `USE CATALOG`, `CREATE SCHEMA` on each catalog (granted by the owner).
- Workspace permissions on jobs come from the bundle (`permissions:` with `${var.owner_group}`, secret `OWNER_GROUP`).

## Fallback
If catalog creation or the number of catalogs is limited: one catalog with prefixed schemas (see ADR-0006).

## Consequences
- Catalog creation and its ownership are a manual bootstrap step (documented in the pull request that introduced it).
  On Azure Databricks with a storage root the catalogs can move into the bundle again.
- Removing a schema or volume from the bundle and deploying drops it; use `lifecycle: prevent_destroy` once data exists.
- `bundle validate` cannot check permissions; the deploy is the real test.
