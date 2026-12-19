# AI-assisted SDLC — how we work

This project teaches a software lifecycle where an AI coding agent (Claude Code) is a team member.
The human (owner/learner) stays accountable for **decisions**; the agent accelerates **exploration, drafting, building and checking**.

## The loop
| Step | What happens | Human role | Claude role | Artifacts |
|---|---|---|---|---|
| 1. Explore | Read code/docs, check platform docs | Point at goals | Read, summarise, verify facts | notes, `platform-notes.md` |
| 2. Plan | Options → recommendation | **Decide** | Ask questions, propose a plan | plan, ADR |
| 3. Build | Small increments | Review direction | Write code/docs/tests | commits |
| 4. Verify | Tests, lint, `bundle validate`, run job | Check business sense | Run checks, fix failures | green checks |
| 5. Review | Diff review, `/code-review`, security | Approve | Self-review, explain trade-offs | PR / review notes |
| 6. Ship & learn | Merge, deploy, update roadmap | Reflect | Record lessons | `roadmap.md`, this file |

## Context engineering (how the agent stays useful over months)
- **`CLAUDE.md`** (root) — short, durable rules and conventions; links to deeper docs instead of copying them.
- **Nested `CLAUDE.md`** in `business/`, `contracts/`, `generators/` — local rules loaded only when working there.
- **Skills** in `.claude/skills/` — repeatable workflows (`/new-phase`, `/business-doc`, `/data-contract`).
- **`.claude/settings.json`** — shared permission allow/ask/deny lists (safe commands allowed, deploys ask, secrets denied).
- **ADRs** — *why* we decided something, so later sessions don't re-litigate it.
- **Living docs** — roadmap and platform notes are updated as part of the work, not afterwards.

## Guardrails
- Verify vendor features against current documentation before building on them (features move fast).
- No secrets in git; deploys and pushes require a human "yes".
- Tests for logic that is easy to get subtly wrong (calendar/state, money, VAT).
- Mock data is clearly fictional.

## Lessons per phase
### Setup (2026-12)
- Started in **plan mode**: questions first, decisions recorded, then scaffolding.
- Separated *business context* (owner-owned) from *engineering context* (repo-owned).
