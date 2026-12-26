# ADR-0009: Spark tests run on serverless compute through Databricks Connect

- **Status:** accepted (build later; not implemented yet)
- **Date:** 2026-12-26
- **Deciders:** owner, Claude

## Context
**Where tests run today.** In the PR check (workflow `PR validate`), job `lint_test` runs ruff and pytest on a GitHub-hosted
runner (a temporary virtual machine, not Databricks). The tests only read repo files and need no Spark. Job `bundle_validate`
runs `databricks bundle validate` against the workspace. A third job, `validate`, waits for both and is the one required check.
Terms: a *workflow* is one YAML file, it has *jobs* that run in parallel unless one `needs` another, and a job has *steps*.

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
- **Trigger to build it:** the first PySpark function that needs a test, not before. Until then nothing changes:
  adding Databricks Connect now would only add credentials, cost and slowness for tests that have no Spark in them.
- Build steps then: verify Free Edition support, add the `databricks-connect` dev dependency, the Spark fixture and the `spark` marker,
  and the separate approved CI job with a test schema.
