# ADR-0012: Shifts are modelled as a weekly plan published two weeks ahead, plus actual shifts per service

- **Status:** accepted
- **Date:** 2026-12-28
- **Deciders:** owner, Claude

## Context
The owner needs to know which days are open (ADR-0007, holidays) and who works when, planned by Swedish week number (ISO 8601).
Labour is about a third of revenue, so planned and worked hours both matter later (labour cost %, tip pool, Customer 360 of staff).
A single "shifts" file hides the difference between what was planned and what happened (sickness, replacements, overtime).

## Options considered
1. One fixed weekly pattern: simple, but ignores holidays, availability and the staffing rule.
2. A plan only: shows the plan, but never "what really happened".
3. Plan **and** actual shifts: two entities with a clear relation, one more thing to model and test.

## Decision
Option 3, as source files in the manual landing volume (the owner's own records, ADR-0001):
- `shift_plan/shift_plan_<year>-W<ww>.csv`: one row per person per planned shift, published **two weeks ahead** (each tick rewrites this week and the next two; identical content, so retries are harmless). Open slots nobody can fill stay as `UNFILLED` rows.
- `shift_actual/<date>_<service>_shift_actual.csv`: one row per planned person and per replacement, with `status` (`worked`, `sick`, `no_show`, `replacement`, `unfilled`), actual start/end and worked hours.
- Inputs are owner files: `staff.csv` (with `availability`), `staffing_requirement.csv` (people and shift times per weekday and service) and the opening days (`opening_exception.csv`).
- The planner is a **deterministic greedy rule**, not an optimiser (leads, owner at dinner, permanent staff first, on-call fill, busy holidays add a cook and a waiter). The actual shifts use a random generator **seeded by date and service**, so a retry gives the same file.
- The code lives in `bundle/src/shifts.py` next to `tick.py`, because the bundle only deploys what is under `bundle/`.

## Consequences
- The planner makes the staffing gap visible: with the baseline team the Friday and Saturday lunches cannot be fully staffed (about 5 of 84 slots a week). That is a business question for the owner, not a bug (`TODO(owner)`: hire, allow split shifts or accept).
- Later: payroll and the tip pool use actual hours; labour cost % compares plan and actual.
- `tick.py` imports `shifts.py` by adding its own folder to `sys.path`; this works in tests and when run as a script, and is verified for the job on its first run in the workspace.
- Not modelled yet: breaks, overtime pay (OB), holiday swaps between people, planning rules from the collective agreement.
