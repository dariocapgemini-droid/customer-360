# Trattoria Vasastan — a learning lakehouse 

A long-running (≈1 year) learning project: we run a **fictional** Italian neighbourhood trattoria in
Vasastan, Stockholm, and use its (mocked) data to learn the Databricks lakehouse end to end —
Unity Catalog, Declarative Automation Bundles, unstructured data, Genie / Unity Ontology, agents,
Customer 360, data products & contracts, and later Neo4j knowledge graphs on Azure.

It is also a hands-on course in an **AI-assisted software development lifecycle** with Claude Code
(see [docs/sdlc.md](docs/sdlc.md)).

> Everything here is fictional: people, suppliers, guests, reviews and numbers. No real data.

## The story so far
The restaurant is **just opening**. Like most new owners, it starts with a till system (POS), a
booking tool and an Excel file. As the simulation runs, the business grows — and so does the data
platform. See [docs/roadmap.md](docs/roadmap.md).

## Repo map
| Path | What lives there |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | Project memory for Claude Code (rules, conventions, commands) |
| [`.claude/`](.claude/) | Shared Claude Code settings and project skills (`/new-phase`, `/business-doc`, `/data-contract`, `/deploy`) |
| [`docs/`](docs/) | Engineering context: roadmap, architecture, SDLC, data discovery, glossary, platform notes, ADRs |
| [`business/`](business/) | Business context documents (menu, profile, suppliers, staff, policies). Markdown source of truth — later rendered to PDF and ingested as **unstructured data** |
| [`contracts/`](contracts/) | Data contracts (template now, real contracts from Phase 6) |
| [`generators/`](generators/) | Mock-data generators (source-system exports) — *coming next* |
| [`bundle/`](bundle/) | Declarative Automation Bundle (jobs, pipelines) — *coming next* |
| [`notebooks/`](notebooks/) | Exploration and teaching notebooks |
| [`data/manual/`](data/manual/) | Files the owner keeps by hand (e.g. staff list, shifts) |

## Quickstart (local)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
ruff check . && pytest
```
Deployment is always run by the owner: type `/deploy` in Claude Code for the guided steps
(one-time `databricks auth login --profile trattoria-dev` with SSO, then validate and deploy).

## Working with Claude Code here
- Start a session in the repo root; Claude reads `CLAUDE.md` automatically.
- Open decisions in business docs are marked `TODO(owner)`: `grep -rn "TODO(owner)" business/`.
- Decisions are recorded as ADRs in [`docs/adr/`](docs/adr/).
- Claude works on branches and opens PRs to `main`; the PR description explains what you can learn from it.
- Hooks in `.claude/hooks/` stop Claude from deploying or pushing to `main`.
