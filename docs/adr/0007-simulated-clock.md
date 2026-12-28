# ADR-0007: Simulated clock: opening in 2019, business time vs load time

- **Status:** accepted
- **Date:** 2026-12-23
- **Deciders:** owner, Claude

## Context
The simulation plays two restaurant days per real day (ADR-0003). Starting at today's date would overtake the real
calendar immediately and produce receipts dated in the future. The simulated restaurant should also exist in a
period where the rules we want to practise (GDPR, Swedish certified cash registers, card rules) already apply.

## Decision
- **Opening date: Saturday 12 January 2019** on the simulated clock. No history before it and no backfill: the
  simulation starts "in 2019" and runs forward.
- **Speed:** 2 simulated days per real day at first (4 services per day: lunch/dinner, Monday closed). The owner may
  raise it to 3 or 4 later; the speed is a setting in the state file, not a constant in code.
- **Two clocks, never mixed:**
  - *Business time* (simulated): `service_date`, receipt opened/closed times, reservation and shift times, review dates.
  - *Load time* (real, UTC): `_ingested_at`, job run times, file landing times. These tell when a job really ran.
- **Headroom:** the simulation gains `speed - 1` days on the real calendar per real day. At speed 2 and a start gap of
  about 2,900 days (Jan 2019 to Dec 2026) it meets the present after roughly 8 real years; at speed 4, under 3 years.
- **Scenarios (e.g. lockdown, supplier crisis, stock-market shock)** are configuration with a start and end on the
  simulated clock and effects (demand multiplier, reduced hours, takeaway only, closure). They are **off by default**
  and only the owner switches them on. Not built yet; the state and generator design must leave room for them.

## Open topic: holidays and the weekly day off (decide later, noted 2026-12-24)
Default is Monday closed. For each public holiday or special day the **owner decides** what happens: closed, open,
special hours, or a demand change (e.g. Christmas buffet). If the weekly day off falls on a holiday the restaurant wants
to open (e.g. Easter Monday), the day off moves to another day that week. The calendar of holidays is computed from rules
(deterministic, no copying of real data), and the owner's decisions are configuration on the simulated clock, the same
mechanism as scenarios. Menu rule: on a bank holiday the lunch service uses the dinner menu, like Saturday and Sunday. Built (calendar reads `opening_exception.csv`, week plans by ISO week), see `docs/architecture.md`.

## Open topic: owner reminders on the simulated clock (noted 2026-12-24)
A reminder is an event on the simulated calendar that tells the owner to decide something. First one: **1 April 2019, terrace
permit.** The terrace (16 seats) exists but is closed at opening; applying for the municipal outdoor-seating permit takes time,
so the owner decides in April whether to open it for the season (about May to September). If yes, the terrace adds seats and
summer demand, and probably one extra waiter. At speed 2, 1 April 2019 is reached about 40 real days after the first run.
Not built yet: same mechanism as holidays and scenarios (configuration on the simulated clock).

## Consequences
- The simulated seven-year bookkeeping retention matters from simulated 2026, a later test of deletion rules.
- Prices and wages in the business documents are indicative; `TODO(owner)` where 2019 levels matter.
- Generators take `sim_date` from the state file, never from `datetime.now()`, except for load-time columns.
- Tests must cover: Monday skipped, a retry does not advance the calendar twice, business vs load timestamps.
