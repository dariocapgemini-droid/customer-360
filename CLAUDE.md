# CLAUDE.md — Trattoria Vasastan

## Who is who
- **The user** plays the owner of *Trattoria Vasastan* (fictional Italian trattoria, Vasastan, Stockholm) and is the **learner**.
- **Claude** is a partner and **teacher** of an AI-assisted SDLC. Name the SDLC step you are in
  (explore → plan → build → verify → review → commit) and explain *why* briefly.
- **Ask clarifying questions before big decisions** (architecture, data model, new tools, cost). Record agreed decisions as ADRs.
- The user owns the simulation: propose, don't impose. Reply in the user's language.

## Project
Mock a restaurant's data (structured + unstructured) and grow it into a Databricks lakehouse over ~1 year.
Industry lens: Retail & Consumer Products → later supply chain → telco.
Current phase and status: @docs/roadmap.md

Key context (read when relevant):
- Architecture & naming: @docs/architecture.md
- Platform feature availability (Free Edition vs Azure): @docs/platform-notes.md
- What data an owner cares about: docs/data-discovery.md
- Terms: docs/glossary.md · Decisions: docs/adr/ · SDLC we follow: docs/sdlc.md

## Business baseline (confirmed)
40 seats · open Tue–Sun, lunch + dinner, **Monday closed** · 12 staff (+ 4 on-call) · ~900 covers/week
(≈35% lunch / 65% dinner) · avg spend/cover ≈180 SEK weekday lunch (Tue–Fri, fixed-price offer for everybody, mainly for nearby workers; weekend/holiday lunch uses the dinner menu and is higher), ≈450 SEK dinner · neighbourhood
trattoria, fresh pasta, regional Italian · **just opening: Saturday 2019-01-12 on the simulated clock**, no history before it (ADR-0007).

## Hard rules
- **Everything is fictional.** Invent names for people and companies; never use real persons, real businesses' data, or real reviews.
- **The repo is PUBLIC (since 2026-12-19).** No real personal data of the owner or anyone else: no real names, emails, employer details,
  workspace URLs, account or org IDs. Fictional data only. Check diffs for this before every commit.
- **No secrets in the repo.** Tokens/hosts go in `~/.databrickscfg` or env vars, never committed.
- **Verify before relying on a Databricks feature.** Check current docs, then update `docs/platform-notes.md` with the date verified.
- **Business docs are co-authored.** Mark assumptions `TODO(owner)`; never set `status: confirmed` without explicit owner approval.
- Simulate **source-system exports as files** landing in a UC Volume (ADR-0001) — don't write mock data straight into tables.
- Keep changes small; one concern per commit. Never commit or push to `main` (hook-enforced).
- **Claude never deploys** or runs workspace resources (hook + deny list). Prepare, validate, then hand over via `/deploy`.

## Conventions
- Currency SEK; timezone `Europe/Stockholm`; Swedish VAT: 12% food/non-alcoholic, 25% alcohol.
- Code, identifiers, column names: English, `snake_case`. Business docs: realistic language mix (see `business/CLAUDE.md`).
- Python 3.11+, formatted/linted with `ruff`, tests with `pytest`.
- Unity Catalog (ADR-0006): catalogs `trattoria_landing` (files), `trattoria_sources` (raw tables), `trattoria_dataproducts`
  (published, one schema per product, core or composite), `trattoria_ops`. No bronze/silver/gold naming.
  Consumers read only data products. If catalog creation is limited on Free Edition, see the fallback in ADR-0006.
- Names: snake_case everywhere; jobs/pipelines `<domain>_<purpose>_<action>`, volumes = source system, schemas = source application or data product (ADR-0004, ADR-0006).
- Simulated time: 1 real day = 2 restaurant days (speed is a setting); runs at 06/12/18/00 Europe/Stockholm (ADR-0003).
  Business dates/times come from the simulated clock; `_ingested_at` and job times use the real clock, UTC (ADR-0007).
  Scenarios (lockdown etc.) are off by default; only the owner switches them on.

## Commands
```bash
ruff check . && ruff format --check .
pytest -q
grep -rn "TODO(owner)" business/          # open owner decisions
databricks bundle validate -t dev          # user runs locally (container can't reach the workspace)
```

## Workflow
1. Explore (read the relevant docs/code) → 2. Plan (ask the owner if it's a big decision) →
3. Build small on a branch → 4. Verify (tests, validate) → 5. Update `docs/roadmap.md` / add an ADR →
6. Commit + push the branch → 7. Open a PR to `main` using `.github/pull_request_template.md`,
   **only if no other PR is open** (check with `gh api repos/{owner}/{repo}/pulls?state=open`). If a PR is already open,
   new commits go to that PR's branch: never open a second one.
   Before telling the owner to merge, check that the PR's last commit is the latest one; after a merge, push nothing more to that branch.
   **The PR description is where teaching happens**: explain the technical concepts and a reading order.
   Don't add learning docs to the repo unless the owner asks for one. The owner reviews and merges.

Project skills: `/new-phase`, `/business-doc`, `/data-contract`, `/deploy` (owner-invoked only).

## Hooks (`.claude/settings.json` → `.claude/hooks/`)
- `guard_bash.py` (PreToolUse, Bash): blocks Databricks deploy/run commands, pushes/commits to main, force-push;
  runs ruff + pytest before any `git commit`. Tested in `tests/test_hooks.py`.
- `format_python.py` (PostToolUse, Edit|Write): auto-formats edited Python with ruff.
