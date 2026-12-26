# ADR-0009: Spark tests run on serverless compute through Databricks Connect

- **Status:** accepted (build later; not implemented yet)
- **Date:** 2026-12-26
- **Deciders:** owner, Claude

## Context
Today pytest only reads repo files and runs on the GitHub runner (no Spark needed). From Phase 0 the simulator and
the pipelines will contain PySpark code. The owner wants Spark-dependent tests to run on **serverless compute**,
not on a local Spark and not on a cluster the owner manages.

## Options considered
1. **Databricks Connect (serverless):** pytest runs on the CI runner, the Spark work runs on serverless compute in the workspace.
2. **A test job in the bundle:** pytest runs inside Databricks as a job task; needs a deploy of the test job first.
3. **Local PySpark on the runner:** fast and free, but not the real platform (no Unity Catalog, volumes, serverless behaviour).

## Decision
Use **option 1, Databricks Connect against serverless compute**, for tests that need real Spark or Unity Catalog.
Keep pure logic in plain Python/PySpark functions that can also be tested locally (option 3) so only a few tests need the workspace.

## Consequences
- Needs to be verified before building (rule in CLAUDE.md): that Databricks Connect with serverless works on Free Edition,
  and which `databricks-connect` version matches the serverless environment. Record the result and date in `docs/platform-notes.md`.
- Public repo: these tests run PR code with workspace credentials. Run them in a **separate CI job behind an approval gate**
  (like the deploy), only for branches of this repo, and write only to a dedicated test schema, never to real data.
- Test sessions use a fixture that creates the Spark session once; tests marked `spark` are skipped when no credentials are present.
- The normal PR check (lint, pytest without Spark, bundle validate) stays fast and unchanged.
- Build in Phase 0, when the first Spark code exists.
