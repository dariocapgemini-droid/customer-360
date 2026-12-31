"""Simulation tick: advances the simulated restaurant calendar by whole services (ADR-0007).

One run = a few services. The calendar lives in `state.json` (volume `trattoria_ops...state`):
- starts on Saturday 2019-01-12, lunch (the first open service);
- services are lunch, then dinner. Monday is the weekly day off; holidays come from
  `opening_exception.csv` (closed / open / dinner only, and a moved day off, ADR-0007);
- the speed is a setting (`speed` = simulated days per real day); with 4 runs per real day one
  run covers `speed * 2 / 4` services, the remainder is carried over (speed 3 alternates 1 and 2);
- the simulation never runs into the future: a service is simulated only once its end time has
  passed on the real clock (Europe/Stockholm), so it stops by itself when it catches up;
- per service: the generators run first (receipts, bookings, ... later), then a marker file
  `service_markers/<date>_<service>.json` and the opening-days plan of the service's ISO week and
  of the next week (`weekly_opening/<year>-W<week>.csv`, Swedish week numbers) are written, and the
  state is written LAST. File names contain the simulated date, service or week, so a retry only
  rewrites the same files.
Business dates come from this calendar; only load timestamps (`written_at_utc`) use the real clock.
"""

from __future__ import annotations

import csv
import json
import os
from collections.abc import Callable
from datetime import UTC, date, datetime, time, timedelta
from fractions import Fraction
from pathlib import Path
from typing import NamedTuple
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Stockholm")
OPENING_DATE = date(2019, 1, 12)  # Saturday
SERVICES = ("lunch", "dinner")
WEEKDAY_NAMES = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
WEEKLY_DAY_OFF = 0  # Monday (date.weekday(): Monday = 0)
SERVICE_END = {"lunch": time(15, 0), "dinner": time(23, 0)}  # latest closing, see the opening hours
RUNS_PER_REAL_DAY = 4
SERVICES_PER_SIM_DAY = 2
DEFAULT_SPEED = 2
DEFAULT_STATE_PATH = "/Volumes/trattoria_ops/simulator/state/state.json"
DEFAULT_LANDING_MANUAL = "/Volumes/trattoria_landing/manual/files"
MAX_CLOSED_RUN = 14  # days; more closed days in a row means broken configuration

Service = tuple[date, str]
Generator = Callable[[date, str], None]
GENERATORS: list[Generator] = []  # filled in by later changes (POS, bookings, shifts, ...)


class DayPlan(NamedTuple):
    day: date
    open_lunch: bool
    open_dinner: bool
    demand_factor: float
    reason: str  # why it differs from a normal day ("" for a normal open day)

    @property
    def services(self) -> list[str]:
        return [
            s
            for s, is_open in (("lunch", self.open_lunch), ("dinner", self.open_dinner))
            if is_open
        ]


def initial_state() -> dict:
    return {
        "version": 1,
        "speed": DEFAULT_SPEED,
        "next": {"date": OPENING_DATE.isoformat(), "service": SERVICES[0]},
        "credit": "0",  # fraction of a service carried over to the next run
        "services_done": 0,
        "last_service": None,
    }


def load_exceptions(path: Path) -> dict[date, dict]:
    """Rows of opening_exception.csv by date. A missing file is an error (no guessing)."""
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing: deploy first so the upload step has copied it")
    with open(path, encoding="utf-8") as f:
        return {date.fromisoformat(r["date"]): r for r in csv.DictReader(f)}


def _moved_day_offs(exceptions: dict[date, dict]) -> dict[date, str]:
    return {
        date.fromisoformat(r["weekly_day_off_moved_to"]): r["holiday_en"]
        for r in exceptions.values()
        if r.get("weekly_day_off_moved_to")
    }


def day_plan(day: date, exceptions: dict[date, dict] | None = None) -> DayPlan:
    """Opening of one day: holiday row first, then a moved day off, then the Monday rule."""
    exceptions = exceptions or {}
    if day < OPENING_DATE:
        return DayPlan(day, False, False, 0.0, "before opening")
    row = exceptions.get(day)
    if row:
        return DayPlan(
            day,
            row["open_lunch"] == "true",
            row["open_dinner"] == "true",
            float(row["demand_factor"]),
            row["holiday_en"] + ("" if row["decision"] == "open" else f" ({row['decision']})"),
        )
    moved = _moved_day_offs(exceptions)
    if day in moved:
        return DayPlan(day, False, False, 0.0, f"weekly day off moved here from {moved[day]}")
    if day.weekday() == WEEKLY_DAY_OFF:
        return DayPlan(day, False, False, 0.0, "weekly day off")
    return DayPlan(day, True, True, 1.0, "")


def following(day: date, service: str, exceptions: dict[date, dict] | None = None) -> Service:
    """The next open service after (day, service), skipping closed days and closed services."""
    slots = day_plan(day, exceptions).services
    later = [s for s in slots if SERVICES.index(s) > SERVICES.index(service)]
    if later:
        return day, later[0]
    nxt = day
    for _ in range(MAX_CLOSED_RUN):
        nxt += timedelta(days=1)
        slots = day_plan(nxt, exceptions).services
        if slots:
            return nxt, slots[0]
    raise ValueError(f"no open service within {MAX_CLOSED_RUN} days after {day}")


def service_end(day: date, service: str) -> datetime:
    return datetime.combine(day, SERVICE_END[service], tzinfo=TZ)


def services_this_run(state: dict) -> tuple[int, Fraction]:
    """How many services this run covers, and the credit left over afterwards."""
    per_run = Fraction(state["speed"] * SERVICES_PER_SIM_DAY, RUNS_PER_REAL_DAY)
    credit = Fraction(state["credit"]) + per_run
    count = credit.numerator // credit.denominator
    return count, credit - count


def advance(
    state: dict, now: datetime, exceptions: dict[date, dict] | None = None
) -> tuple[dict, list[Service]]:
    """Pure function: the new state and the services of this run (stops at the real clock)."""
    count, credit = services_this_run(state)
    day, service = date.fromisoformat(state["next"]["date"]), state["next"]["service"]
    done: list[Service] = []
    for _ in range(count):
        if service_end(day, service) > now:  # would be in the future: caught up with the real date
            credit = Fraction(0)
            break
        done.append((day, service))
        day, service = following(day, service, exceptions)
    new = dict(state)
    new["next"] = {"date": day.isoformat(), "service": service}
    new["credit"] = f"{credit.numerator}/{credit.denominator}"
    new["services_done"] = state["services_done"] + len(done)
    if done:
        new["last_service"] = {"date": done[-1][0].isoformat(), "service": done[-1][1]}
    return new, done


def iso_week(day: date) -> tuple[int, int]:
    """Swedish week number = ISO 8601 (Monday first, week 1 holds the first Thursday)."""
    year, week, _ = day.isocalendar()
    return year, week


def week_days(year: int, week: int) -> list[date]:
    monday = date.fromisocalendar(year, week, 1)
    return [monday + timedelta(days=i) for i in range(7)]


def write_week_plan(
    folder: Path, year: int, week: int, exceptions: dict[date, dict] | None = None
) -> Path:
    """The opening days of one ISO week as a small CSV (for shift planning), idempotent name."""
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"{year}-W{week:02d}.csv"
    tmp = target.with_suffix(".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "iso_year",
                "iso_week",
                "date",
                "weekday",
                "open_lunch",
                "open_dinner",
                "demand_factor",
                "note",
            ]
        )
        for day in week_days(year, week):
            plan = day_plan(day, exceptions)
            weekday = WEEKDAY_NAMES[day.weekday()]
            lunch, dinner = str(plan.open_lunch).lower(), str(plan.open_dinner).lower()
            writer.writerow(
                [
                    year,
                    week,
                    day.isoformat(),
                    weekday,
                    lunch,
                    dinner,
                    plan.demand_factor,
                    plan.reason,
                ]
            )
    os.replace(tmp, target)
    return target


def read_state(path: Path) -> dict:
    if not path.exists():
        return initial_state()
    return json.loads(path.read_text(encoding="utf-8"))


def write_state(path: Path, state: dict) -> None:
    """Atomic write: a crash never leaves a half-written state file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def write_marker(folder: Path, day: date, service: str, now: datetime) -> None:
    """A small file per simulated service, so you can see the simulation move (idempotent name)."""
    marker = {
        "sim_date": day.isoformat(),
        "service": service,
        "weekday": WEEKDAY_NAMES[day.weekday()],
        "written_at_utc": now.astimezone(UTC).isoformat(timespec="seconds"),
    }
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"{day.isoformat()}_{service}.json"
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(marker, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, target)


def tick(
    path: Path,
    now: datetime,
    generators: list[Generator] | None = None,
    exceptions: dict[date, dict] | None = None,
) -> tuple[dict, list[Service]]:
    """Run the due services (generators, markers, week plans), then write the state last."""
    state = read_state(path)
    new_state, services = advance(state, now, exceptions)
    for day, service in services:
        for generate in GENERATORS if generators is None else generators:
            generate(day, service)
        write_marker(path.parent / "service_markers", day, service, now)
        for plan_day in (day + timedelta(days=7 * n) for n in range(3)):  # this week and two ahead
            plan_year, plan_week = iso_week(plan_day)
            write_week_plan(path.parent / "weekly_opening", plan_year, plan_week, exceptions)
    write_state(path, new_state)
    return new_state, services


def _script_dir() -> Path:
    """Folder of this file. Databricks serverless runs it with exec(compile(...)), so `__file__`
    does not exist there; the code object still carries the real file name."""
    return Path(globals().get("__file__") or _script_dir.__code__.co_filename).resolve().parent


def main() -> None:
    import sys

    sys.path.insert(0, str(_script_dir()))  # shifts.py is deployed next to this file
    import shifts

    path = Path(os.environ.get("SIM_STATE_PATH", DEFAULT_STATE_PATH))
    landing = Path(os.environ.get("SIM_LANDING_MANUAL", DEFAULT_LANDING_MANUAL))
    exceptions = load_exceptions(landing / "opening_exception.csv")
    staff = shifts.load_csv(landing / "staff.csv")
    requirements = shifts.load_csv(landing / "staffing_requirement.csv")
    generators = [
        shifts.make_generator(landing, staff, requirements, lambda d: day_plan(d, exceptions))
    ]
    now = datetime.now(TZ)
    state, services = tick(path, now, generators, exceptions)
    caught_up = not services and services_this_run(state)[0] > 0
    print(
        json.dumps(
            {
                "event": "sim_tick",
                "real_time": now.isoformat(timespec="minutes"),
                "services": [f"{d.isoformat()} {s}" for d, s in services],
                "next": state["next"],
                "services_done": state["services_done"],
                "caught_up_with_real_date": caught_up,
            }
        )
    )


if __name__ == "__main__":
    main()
