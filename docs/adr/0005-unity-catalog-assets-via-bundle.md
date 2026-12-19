# ADR-0005: Create Unity Catalog assets with the bundle

- **Status:** accepted (to be confirmed by the first deploy)
- **Date:** 2026-12-19
- **Deciders:** owner, Claude

## Context
We need the catalog, schemas and volumes before any data lands. Options: click them together in the UI, run SQL
by hand, or declare them in the bundle. Free Edition's rules for creating catalogs are not verified.

## Decision
Declare `catalogs`, `schemas` and `volumes` in `bundle/resources/unity_catalog.yml` (resource types verified in the
Databricks CLI's bundle schema, 2026-12-19). The service principal that deploys becomes the owner. The workspace is shared with other
people, so one owner group (bundle variable `owner_group`, supplied by the GitHub secret `OWNER_GROUP`, never
stored in git) gets `ALL_PRIVILEGES` and `MANAGE` on the catalog; schemas and volumes inherit it.
The group must be usable in Unity Catalog (an account-level group; legacy workspace-local groups cannot be granted).
We dropped `mode: development` so names are not prefixed.

## Fallback
If Free Edition refuses `CREATE CATALOG` (permission, storage root or a limit on the number of catalogs): remove the
catalog resources, put the schemas in catalog `workspace` and prefix them (`landing_pos`, `sources_pos`, ...).

## Consequences
- Assets are reproducible and reviewed like code. Removing a resource from the bundle and deploying drops it,
  so volumes holding data must be handled with care later (use `lifecycle: prevent_destroy` once data exists).
- `bundle validate` cannot check permissions; the first deploy is the real test.
