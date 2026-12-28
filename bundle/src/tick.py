"""Simulation tick: advances the simulated restaurant calendar by whole services (ADR-0007).

One run = a few services. The calendar lives in `state.json` (volume `trattoria_ops...state`):
- starts on Saturday 2019-01-12, lunch (the first open service);
- the restaurant is closed on Mondays; services are lunch, then dinner;
- the speed is a setting (`speed` = simulated days per real day); with 4 runs per real day one
  run covers `speed * 2 / 4` services, the remainder is carried over (speed 3 alternates 1 and 2);
- the simulation never runs into the future: a service is simulated only once its end time has
  passed on the real clock (Europe/Stockholm), so it stops by itself when it catches up;
- per service: the generators run first (receipts, bookings, ... later), then a small marker file
  `service_markers/<date>_<service>.json` is written, and the state is written LAST.
  File names contain the simulated date and service, so a retry only rewrites the same files.
Business dates come from this calendar; only load timestamps (`written_at_utc`) use the real clock.
"""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from datetime import UTC, date, datetime, time, timedelta
from fractions import Fraction
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Stockholm")
OPENING_DATE = date(2019, 1, 12)  # Saturday
SERVICES = ("lunch", "dinner")
CLOSED_WEEKDAYS = {0}  # Monday (date.weekday(): Monday = 0)
SERVICE_END = {"lunch": time(15, 0), "dinner": time(23, 0)}  # latest closing, see the opening hours
RUNS_PER_REAL_DAY = 4
SERVICES_PER_SIM_DAY = 2
DEFAULT_SPEED = 2
DEFAULT_STATE_PATH = "/Volumes/trattoria_ops/simulator/state/state.json"

Service = tuple[date, str]
Generator = Callable[[date, str], None]
GENERATORS: list[Generator] = []  # filled in by later changes (POS, bookings, shifts, ...)


def initial_state() -> dict:
    return {
        "version": 1,
        "speed": DEFAULT_SPEED,
        "next": {"date": OPENING_DATE.isoformat(), "service": SERVICES[0]},
        "credit": "0",  # fraction of a service carried over to the next run
        "services_done": 0,
        "last_service": None,
    }


def is_open(day: date) -> bool:
    return day.weekday() not in CLOSED_WEEKDAYS


def following(day: date, service: str) -> Service:
    """The service after (day, service): lunch -> dinner -> next open day's lunch."""
    if service == "lunch":
        return day, "dinner"
    nxt = day + timedelta(days=1)
    while not is_open(nxt):
        nxt += timedelta(days=1)
    return nxt, "lunch"


def service_end(day: date, service: str) -> datetime:
    return datetime.combine(day, SERVICE_END[service], tzinfo=TZ)


def services_this_run(state: dict) -> tuple[int, Fraction]:
    """How many services this run covers, and the credit left over afterwards."""
    credit = Fraction(state["credit"]) + Fraction(
        state["speed"] * SERVICES_PER_SIM_DAY, RUNS_PER_REAL_DAY
    )
    count = credit.numerator // credit.denominator
    return count, credit - count


def advance(state: dict, now: datetime) -> tuple[dict, list[Service]]:
    """Pure function: the new state and the services of this run (stops at the real clock)."""
    count, credit = services_this_run(state)
    day, service = date.fromisoformat(state["next"]["date"]), state["next"]["service"]
    done: list[Service] = []
    for _ in range(count):
        if service_end(day, service) > now:  # would be in the future: caught up with the real date
            credit = Fraction(0)
            break
        done.append((day, service))
        day, service = following(day, service)
    new = dict(state)
    new["next"] = {"date": day.isoformat(), "service": service}
    new["credit"] = f"{credit.numerator}/{credit.denominator}"
    new["services_done"] = state["services_done"] + len(done)
    if done:
        new["last_service"] = {"date": done[-1][0].isoformat(), "service": done[-1][1]}
    return new, done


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
        "weekday": day.strftime("%A"),
        "written_at_utc": now.astimezone(UTC).isoformat(timespec="seconds"),
    }
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"{day.isoformat()}_{service}.json"
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(marker, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, target)


def tick(
    path: Path, now: datetime, generators: list[Generator] | None = None
) -> tuple[dict, list[Service]]:
    """Run the due services (generators, marker), then advance and save the state (written last)."""
    state = read_state(path)
    new_state, services = advance(state, now)
    for day, service in services:
        for generate in GENERATORS if generators is None else generators:
            generate(day, service)
        write_marker(path.parent / "service_markers", day, service, now)
    write_state(path, new_state)
    return new_state, services


def main() -> None:
    path = Path(os.environ.get("SIM_STATE_PATH", DEFAULT_STATE_PATH))
    now = datetime.now(TZ)
    state, services = tick(path, now)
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
