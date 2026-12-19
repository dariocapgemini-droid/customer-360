# bundle/

Declarative Automation Bundle (formerly Databricks Asset Bundle), see ADR-0003.

- `databricks.yml`: bundle name and the `dev` target. No host or secrets in the file (the repo is public).
- `resources/simulation_job.yml`: serverless job, 4 runs per real day, Europe/Stockholm, **paused**.
- `src/tick.py`: placeholder task (calendar logic comes next).

Deployment happens in GitHub Actions (`.github/workflows/`): validate on every PR, deploy after merge to
`main` once the owner approves the `dev` environment. Claude never deploys.

Local check on your own machine (after `databricks auth login --profile trattoria-dev`):
```bash
cd bundle && databricks bundle validate -t dev -p trattoria-dev
```
