---
name: new-phase
description: Start or close a roadmap phase of the Trattoria Vasastan project. Use when the owner says "let's start phase N", "phase N is done", or asks what's next on the roadmap.
---

# Start / close a roadmap phase

## Start a phase
1. **Explore.** Read `docs/roadmap.md`, `docs/platform-notes.md`, and the ADRs touching this phase.
2. **Verify the platform.** For every Databricks feature the phase needs, check current docs
   and update `docs/platform-notes.md` (feature, availability on Free Edition / Azure, date verified, source URL).
3. **Ask the owner** (AskUserQuestion) about scope, business story beat (what changes in the restaurant?), and any cost (Azure budget ≈500 SEK/month).
4. **Plan.** Write the phase's goals, deliverables, learning objectives and "definition of done" into its section of `docs/roadmap.md`; set status to `in progress`.
5. **Decide.** For each big decision create an ADR from `docs/adr/0000-template.md` (next free number).
6. Add a "Phase N" section to `docs/sdlc.md` with the SDLC practices we'll emphasise.

## Close a phase
1. Check the definition of done item by item; run `ruff check .` and `pytest -q`.
2. Set status `done` with the date; add lessons learned to `docs/sdlc.md`.
3. Summarise for the owner what was learned and propose the next phase (don't start it without asking).
