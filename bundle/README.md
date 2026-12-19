# bundle/

Declarative Automation Bundle (formerly Databricks Asset Bundle) for jobs and pipelines — **coming in Phase 0** (ADR-0003).

Planned contents:
- `databricks.yml` — bundle + `dev` target (Free Edition host via variable/profile, never committed secrets)
- `resources/simulation_job.yml` — serverless job, cron `0 0 0,6,12,18 * * ?`, `Europe/Stockholm`, paused by default
- `src/` — job entry points calling `generators/`

You will run `databricks bundle validate -t dev` and `deploy` from your own terminal / VS Code.
