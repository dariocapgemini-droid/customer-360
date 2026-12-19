---
name: deploy
description: Guide the owner through deploying the Trattoria Vasastan bundle to Databricks (profile setup, validate, deploy, run). Claude prepares and validates; the owner runs every command that changes the workspace.
disable-model-invocation: true
---

# /deploy — owner-run deployment

**Rule:** Claude never deploys or runs workspace resources. A hook (`.claude/hooks/guard_bash.py`) and the
deny list in `.claude/settings.json` block it. Claude's job is to prepare, validate and print the
exact commands; the owner runs them in their own terminal or VS Code.

## 0. One-time setup (owner's machine)
1. Install the Databricks CLI (check the current install docs first):
   - macOS: `brew tap databricks/tap && brew install databricks`
   - Windows: `winget install Databricks.DatabricksCLI`
   - Linux: the official install script from the docs
2. Log in with SSO (OAuth, browser) and save a named profile — no tokens in the repo:
   ```bash
   databricks auth login --host https://<your-workspace>.cloud.databricks.com --profile trattoria-dev
   ```
3. Check it: `databricks auth profiles` (shows `trattoria-dev` valid) and
   `databricks current-user me -p trattoria-dev`.
4. The bundle does not store the host or profile (public repo). Locally pass the profile: `-p trattoria-dev`.

## 1. Preconditions (Claude checks)
- The change is merged via a reviewed PR, or the owner explicitly wants to deploy a feature branch to `dev`.
- `ruff check .` and `pytest -q` pass.
- `docs/platform-notes.md` covers every feature the bundle uses (verified dates).

## 2. Validate (Claude may run, read-only)
```bash
cd bundle && databricks bundle validate -t dev -p trattoria-dev
```
In a cloud session the workspace is unreachable: then print the command for the owner instead.
Explain any warnings in plain words.

## 3. Hand over (owner runs)
Print, don't run, a short checklist like:
```bash
cd bundle
databricks bundle deploy -t dev -p trattoria-dev          # creates/updates job, volumes etc.
databricks bundle summary -t dev -p trattoria-dev         # what got deployed, with links
databricks bundle run -t dev -p trattoria-dev <job_key>   # optional manual test run
```
Say what each command will change in the workspace and how to undo it.
Scheduled jobs are deployed **paused**; unpausing is a separate, explicit owner decision.

## 4. After
Ask the owner for the result (or `bundle summary` output), then update `docs/roadmap.md` if a milestone was reached.
