# ADR-0003: Run the living simulation as a Databricks Job deployed via a bundle

- **Status:** accepted
- **Date:** 2026-12-19
- **Deciders:** owner, Claude

## Context
The simulation runs 4×/day (06/12/18/00 Europe/Stockholm); 1 real day = 2 restaurant days; Monday closed.
Options were a Databricks Job (Free Edition) or GitHub Actions pushing files via token.

## Decision
Databricks Job, serverless, defined in a Declarative Automation Bundle (`bundle/`), cron
`0 0 0,6,12,18 * * ?` with `timezone_id: Europe/Stockholm`, deployed **paused**. Simulated calendar
kept in `state.json` in a UC Volume.

| Real time | Simulated |
|---|---|
| 06:00 | Day A lunch |
| 12:00 | Day A dinner |
| 18:00 | Day B lunch |
| 00:00 | Day B dinner |

See ADR-0007 for the start date (2019-01-12), the speed setting and the two clocks.

## Consequences
- Teaches Jobs + bundles from Phase 0; no secrets in GitHub.
- Generators must be plain Python packages runnable locally and on Databricks.
- Need to verify Free Edition job quotas; GitHub Actions remains a fallback.
- Calendar/state logic must be unit-tested (Monday skip, idempotent retries).
