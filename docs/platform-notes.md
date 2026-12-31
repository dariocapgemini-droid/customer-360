# Platform notes — feature availability

**Rule:** verify against current Databricks docs before relying on a feature, then update this table
with the date and source. Features and names change often.

| Feature | Free Edition | Azure Databricks | Last verified | Notes / source |
|---|---|---|---|---|
| Unity Catalog, Volumes, serverless SQL/compute | yes | yes | owner note 2026-12 | Catalog creation rights on Free Edition: **to verify** (fallback in ADR-0006); number of catalogs allowed: **to verify** |
| Jobs (scheduled, serverless) | yes (limits on concurrency) | yes | owner note 2026-12 | Verify quotas before Phase 0 |
| Bundle resources `schemas`, `volumes` | yes (first deploy 2026-12-23: catalog API refused) | yes | 2026-12-23 | Resource types confirmed in the CLI's bundle JSON schema. **Catalog creation via API fails on Free Edition** (`Metastore storage root URL does not exist`, Default Storage): create catalogs in the UI (ADR-0005) |
| Serverless environment version (jobs) | `environment_version` 6 (not yet seen running) | same | 2026-12-31 | Versions 5 and 6 appear in the CLI changelog (raw.githubusercontent.com/databricks/cli); nothing newer found; `client` field is deprecated in the bundle schema. docs.databricks.com is blocked in the container, so the official version list was not read. Free Edition support for version 6: **to verify on the first run** |
| Bundle `lifecycle.prevent_destroy` on volumes | yes (field in CLI schema) | yes | 2026-12-24 | Verified in the CLI's bundle JSON schema (main). Not yet seen working on a deploy: `bundle validate` in the PR check will show if the CLI version in CI knows the field |
| Declarative Automation Bundles | yes (CLI from local machine) | yes | owner note 2026-12 | Formerly Asset Bundles |
| Agent Bricks — Knowledge Assistant | **no** | yes | owner note 2026-12 | Plan Phase 4 around this |
| Unity Gateway (`ug claude`) | unclear | to verify | owner note 2026-12 | |
| Unity Ontology (ex Genie Ontology) | to verify | to verify | — | |
| Outbound internet from compute | limited | yes (network config) | owner note 2026-12 | Affects external APIs, pip installs |
| Customer 360 | to verify | to verify | — | |
| Neo4j integration | n/a | via Spark connector / partner | — | Budget ≈500 SEK/month |

"owner note 2026-12" = reported by the owner, not yet checked by us against docs.

## Notes on this dev container
The Claude Code cloud container cannot reach `*.cloud.databricks.com`, so `databricks bundle validate/deploy`
is run by the owner locally (VS Code / terminal).
