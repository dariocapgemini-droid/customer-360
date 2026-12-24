# ADR-0008: Upload business documents and owner files to the volumes in the deploy job

- **Status:** accepted
- **Date:** 2026-12-24
- **Deciders:** owner, Claude

## Context
The bundle creates the volumes (ADR-0005) but not their content. The business documents (menus, policies) are the
future unstructured data, and the owner's hand-kept files (cost sheet, later staff and shifts) are the "Excel" source
files. Until something copies them, the volumes are empty and the documents exist only in git.

## Options considered
1. Upload by hand from the owner's laptop. Simple, but easy to forget and not repeatable.
2. A step in the approved deploy job. Same approval gate, repeatable, visible in the run log.
3. A separate workflow just for files. More moving parts for the same result.

## Decision
Option 2: after `bundle deploy`, the deploy job uploads files with `databricks fs cp --overwrite`.
- Plan: `.github/scripts/plan_volume_uploads.py` (standard library, tested). Markdown in `business/` goes to the
  `lakehouse_target` folder of its front-matter; `data/manual/*.csv|xlsx` go to the root of `trattoria_landing.manual.files`.
- Overwrite, no versioned paths yet: the volume holds the latest version, git keeps the history.
- Only the manual landing volume is a target; the plan fails if a path leaves it.

## Consequences
- The first deployment after this change fills the volumes; every deployment refreshes them.
- The deploying service principal needs write access to the volume (it owns volumes the bundle created).
- Versioned paths (`.../<doc>/<version>/`) and rendered PDFs (ADR-0002) come later.
- `business/CLAUDE.md` and `README.md` are not uploaded (they are instructions, not data).
