"""Weekly shift plan: the owner's plan for who works which service (ADR-0012).

Pure and deterministic: the same inputs always give the same plan, so a rerun rewrites identical
files. The plan follows the opening days (holidays, moved day off) and the staffing rule in
`staffing_requirement.csv`; people come from `staff.csv`.
Greedy rule, one service at a time in calendar order:
- one shift per person per day, and a person gets new shifts only while their weekly contract
  hours are not used up (so the last shift may go a little over);
- every kitchen service needs a lead (head chef or sous chef), every floor service a floor lead
  (head waiter, else a waiter), and dinner always has the owner on the floor (extra to the table);
- permanent staff first, spread evenly; on-call staff fill the rest when they are available;
- a busy holiday (demand factor 1.3 or more) adds one cook and one waiter;
- a slot nobody can fill stays in the plan as `UNFILLED`, so the gap is visible.
"""

from __future__ import annotations

import csv
import os
from collections.abc import Callable
from datetime import date, timedelta
from pathlib import Path
from typing import Protocol

WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
DEPARTMENTS = ("kitchen", "floor", "dish")
LEADS = {"kitchen": ("head_chef", "sous_chef"), "floor": ("head_waiter", "waiter")}
HEAD_ROLES = {"head_chef", "sous_chef", "head_waiter"}  # kept free for lead slots
OWNER_ROLE = "owner"
BUSY_FACTOR = 1.3
PLAN_COLUMNS = [
    "iso_year", "iso_week", "sim_date", "weekday", "service", "staff_id", "role", "department",
    "shift_start", "shift_end", "planned_hours", "note",
]  # fmt: skip
UNFILLED = "UNFILLED"
SERVICE_ORDER = {"lunch": 0, "dinner": 1}


class DayLike(Protocol):
    services: list[str]
    demand_factor: float


def load_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def weekday_name(day: date) -> str:
    """English weekday, independent of the machine's locale."""
    return WEEKDAYS[day.weekday()]


def week_days(year: int, week: int) -> list[date]:
    monday = date.fromisocalendar(year, week, 1)
    return [monday + timedelta(days=i) for i in range(7)]


def requirements_by_slot(rows: list[dict]) -> dict[tuple[str, str], dict]:
    return {(r["weekday"], r["service"]): r for r in rows}


def _available(person: dict, day: date, service: str) -> bool:
    kind = person.get("availability", "any")
    weekend = day.weekday() >= 5
    if kind == "weekends":
        return weekend
    if kind == "evenings_weekends":
        return weekend or service == "dinner"
    return True


def _pick(candidates: list[dict], used: dict[str, float]) -> dict | None:
    """Permanent staff first, leads last, then the smallest share of contract hours used."""
    if not candidates:
        return None
    return min(
        candidates,
        key=lambda p: (
            p["contract_type"] == "on_call",
            p["role"] in HEAD_ROLES,  # ordinary slots avoid the leads, who are needed as leads
            used[p["staff_id"]] / max(float(p["hours_per_week"]), 1.0),
            p["staff_id"],
        ),
    )


def _free(
    team: list[dict],
    department: str,
    day: date,
    service: str,
    working: set[str],
    used: dict[str, float],
    roles: tuple[str, ...] | None = None,
) -> list[dict]:
    """People of a department who may still get this shift."""
    return [
        p
        for p in team
        if p["department"] == department
        and p["staff_id"] not in working
        and used[p["staff_id"]] < float(p["hours_per_week"])
        and _available(p, day, service)
        and (roles is None or p["role"] in roles)
    ]


def _row(year: int, week: int, day: date, service: str, slot: dict, person: dict | None) -> dict:
    return {
        "iso_year": year,
        "iso_week": week,
        "sim_date": day.isoformat(),
        "weekday": weekday_name(day),
        "service": service,
        "staff_id": person["staff_id"] if person else UNFILLED,
        "role": person["role"] if person else "",
        "department": person["department"] if person else "",
        "shift_start": slot["shift_start"],
        "shift_end": slot["shift_end"],
        "planned_hours": float(slot["shift_hours"]),
        "note": "",
    }


def plan_week(
    year: int,
    week: int,
    staff: list[dict],
    requirements: list[dict],
    opening: Callable[[date], DayLike],
) -> list[dict]:
    """The plan of one ISO week; `opening(day)` says which services are open (see tick.day_plan)."""
    slots = requirements_by_slot(requirements)
    team = [p for p in staff if p["role"] != OWNER_ROLE]
    owner = next((p for p in staff if p["role"] == OWNER_ROLE), None)
    used = {p["staff_id"]: 0.0 for p in staff}
    rows: list[dict] = []
    for day in week_days(year, week):
        plan = opening(day)
        working: set[str] = set()
        busy = plan.demand_factor >= BUSY_FACTOR
        if "dinner" in plan.services and owner:
            slot = slots[(weekday_name(day), "dinner")]
            row = _row(year, week, day, "dinner", slot, owner)
            row["department"], row["note"] = "management", "owner on the floor at dinner"
            rows.append(row)
            working.add(owner["staff_id"])
            used[owner["staff_id"]] += float(slot["shift_hours"])
        for department in DEPARTMENTS:
            extra = 1 if busy and department != "dish" else 0
            count = {
                service: int(slots[(weekday_name(day), service)][department]) + extra
                for service in plan.services
            }
            spare = {
                service: (
                    len(_free(team, department, day, service, working, used)) - count[service],
                    -SERVICE_ORDER[service],
                )
                for service in plan.services
            }

            # the service with the fewest spare people first, so nobody scarce is used up elsewhere
            for service in sorted(plan.services, key=spare.__getitem__):
                slot = slots[(weekday_name(day), service)]
                for index in range(count[service]):
                    person, is_lead = None, index == 0 and department in LEADS
                    if is_lead:  # lead first: head role, else the next best
                        for role in LEADS[department]:
                            free = _free(team, department, day, service, working, used, (role,))
                            person = _pick(free, used)
                            if person:
                                break
                    if (
                        person is None
                    ):  # no lead (or not a lead slot): anyone free in the department
                        person = _pick(_free(team, department, day, service, working, used), used)
                    row = _row(year, week, day, service, slot, person)
                    row["department"] = department
                    if not person:
                        row["note"] = "unfilled"
                    elif is_lead:
                        row["note"] = (
                            "lead" if person["role"] in HEAD_ROLES | {"waiter"} else "no lead"
                        )
                    rows.append(row)
                    if person:
                        working.add(person["staff_id"])
                        used[person["staff_id"]] += float(slot["shift_hours"])
    order = {d: i for i, d in enumerate(("management",) + DEPARTMENTS)}
    rows.sort(key=lambda r: (r["sim_date"], SERVICE_ORDER[r["service"]], order[r["department"]]))
    return rows


def write_plan(folder: Path, year: int, week: int, rows: list[dict]) -> Path:
    """One CSV per ISO week, written atomically; the name is the week, so reruns overwrite."""
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"shift_plan_{year}-W{week:02d}.csv"
    tmp = target.with_suffix(".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=PLAN_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    os.replace(tmp, target)
    return target
