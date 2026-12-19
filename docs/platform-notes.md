# Platform notes — feature availability

**Rule:** verify against current Databricks docs before relying on a feature, then update this table
with the date and source. Features and names change often.

| Feature | Free Edition | Azure Databricks | Last verified | Notes / source |
|---|---|---|---|---|
| Unity Catalog, Volumes, serverless SQL/compute | yes | yes | owner note 2026-12 | Catalog creation rights on Free Edition: **to verify** (fallback in ADR-0006); number of catalogs allowed: **to verify** |
| Jobs (scheduled, serverless) | yes (limits on concurrency) | yes | owner note 2026-12 | Verify quotas before Phase 0 |
| Bundle resources `catalogs`, `schemas`, `volumes` | to verify (deploy permission) | yes | 2026-12-19 | Resource types and fields confirmed in the CLI's bundle JSON schema (github.com/databricks/cli); Free Edition's CREATE CATALOG permission is untested |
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
