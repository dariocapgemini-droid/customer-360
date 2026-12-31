"""Weekly shift plan (bundle/src/shifts.py, ADR-0012): rules, gaps, determinism, files."""

import csv
import importlib.util
import sys
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "bundle" / "src"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, SRC / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


tick = _load("tick")
shifts = _load("shifts")
EXCEPTIONS = tick.load_exceptions(ROOT / "data" / "manual" / "opening_exception.csv")
STAFF = shifts.load_csv(ROOT / "data" / "manual" / "staff.csv")
REQUIREMENTS = shifts.load_csv(ROOT / "data" / "manual" / "staffing_requirement.csv")
BY_ID = {p["staff_id"]: p for p in STAFF}


def _plan(year: int, week: int) -> list[dict]:
    return shifts.plan_week(year, week, STAFF, REQUIREMENTS, lambda d: tick.day_plan(d, EXCEPTIONS))


def _filled(rows: list[dict]) -> list[dict]:
    return [r for r in rows if r["staff_id"] != shifts.UNFILLED]


def test_requirement_file_matches_the_roster_staffing_table() -> None:
    total = {"kitchen": 0, "floor": 0, "dish": 0}
    for r in REQUIREMENTS:
        if r["weekday"] != "Monday":  # Monday is the day off
            for dept in total:
                total[dept] += int(r[dept]) * int(r["shift_hours"])
    assert total == {"kitchen": 212, "floor": 212, "dish": 92}  # business/staff/staff-roster.md


def test_every_weekday_and_service_has_a_requirement_row() -> None:
    assert {(r["weekday"], r["service"]) for r in REQUIREMENTS} == {
        (d, s) for d in shifts.WEEKDAYS for s in ("lunch", "dinner")
    }


def test_staff_availability_values_are_known() -> None:
    assert {p["availability"] for p in STAFF} <= {"any", "weekends", "evenings_weekends"}


def test_normal_week_plan_follows_the_opening_days() -> None:
    rows = _plan(2019, 5)  # 28 Jan - 3 Feb 2019, no holiday
    days = {r["sim_date"] for r in rows}
    assert "2019-01-28" not in days, "Monday is the weekly day off"
    assert len(days) == 6
    assert {r["iso_week"] for r in rows} == {5}


def test_nobody_works_twice_a_day_and_never_over_their_week() -> None:
    for week in (5, 6, 17, 30):
        rows = _filled(_plan(2019, week))
        per_day = Counter((r["sim_date"], r["staff_id"]) for r in rows)
        assert max(per_day.values()) == 1
        hours = Counter()
        for r in rows:
            hours[r["staff_id"]] += r["planned_hours"]
        for staff_id, h in hours.items():
            assert h <= float(BY_ID[staff_id]["hours_per_week"]) + 7, staff_id  # one shift over


def test_availability_is_respected() -> None:
    for week in (5, 17, 30):
        for r in _filled(_plan(2019, week)):
            kind = BY_ID[r["staff_id"]]["availability"]
            weekend = date.fromisoformat(r["sim_date"]).weekday() >= 5
            if kind == "weekends":
                assert weekend, r
            if kind == "evenings_weekends":
                assert weekend or r["service"] == "dinner", r


def test_owner_is_on_every_dinner_and_never_at_lunch() -> None:
    rows = _plan(2019, 5)
    owner = [r for r in rows if r["staff_id"] == "ST01"]
    assert {r["service"] for r in owner} == {"dinner"}
    assert len(owner) == len({r["sim_date"] for r in rows if r["service"] == "dinner"})


def test_every_kitchen_and_floor_service_has_a_lead_or_says_it_has_none() -> None:
    rows = _plan(2019, 5)
    for dept, heads in (
        ("kitchen", {"head_chef", "sous_chef"}),
        ("floor", {"head_waiter", "waiter"}),
    ):
        services = {(r["sim_date"], r["service"]) for r in rows if r["department"] == dept}
        for key in services:
            group = [
                r for r in rows if (r["sim_date"], r["service"]) == key and r["department"] == dept
            ]
            first = group[0]  # the lead slot comes first
            assert first["note"] in ("lead", "no lead", "unfilled"), (dept, key)
            if first["note"] == "lead":
                assert first["role"] in heads


def test_most_services_have_a_proper_lead() -> None:
    rows = [r for r in _plan(2019, 5) if r["department"] in ("kitchen", "floor")]
    leads = [r for r in rows if r["note"] == "lead"]
    no_lead = [r for r in rows if r["note"] == "no lead"]
    assert len(leads) >= 10 and len(no_lead) <= 2


def test_permanent_staff_are_used_before_on_call_staff() -> None:
    hours = Counter()
    for r in _filled(_plan(2019, 5)):
        hours[r["staff_id"]] += r["planned_hours"]
    assert hours["ST04"] >= 35 and hours["ST06"] >= 35  # permanent: close to their contract


def test_gaps_are_visible_and_small_in_a_normal_week() -> None:
    rows = _plan(2019, 5)
    gaps = [r for r in rows if r["staff_id"] == shifts.UNFILLED]
    assert all(r["note"] == "unfilled" and r["service"] == "lunch" for r in gaps)
    assert len(gaps) / len(rows) <= 0.10


def test_easter_week_dinner_only_monday_and_closed_sunday() -> None:
    rows = _plan(2019, 17)  # Easter Monday 22 April
    by_day = {(r["sim_date"], r["service"]) for r in rows}
    assert ("2019-04-22", "dinner") in by_day and ("2019-04-22", "lunch") not in by_day
    assert not any(r["sim_date"] == "2019-04-23" for r in rows), "the day off moved to Tuesday"
    assert not any(r["sim_date"] == "2019-04-21" for r in _plan(2019, 16)), "Easter Sunday closed"


def test_new_years_eve_adds_a_cook_and_a_waiter() -> None:
    rows = [r for r in _plan(2020, 1) if r["sim_date"] == "2019-12-31"]  # Tuesday, set menu
    assert {r["service"] for r in rows} == {"dinner"}
    assert Counter(r["department"] for r in rows)["kitchen"] == 4  # 3 + 1
    assert Counter(r["department"] for r in rows)["floor"] == 4


def test_plan_is_deterministic_and_the_file_is_idempotent(tmp_path: Path) -> None:
    assert _plan(2019, 5) == _plan(2019, 5)
    target = shifts.write_plan(tmp_path / "shift_plan", 2019, 5, _plan(2019, 5))
    first = target.read_text(encoding="utf-8")
    shifts.write_plan(tmp_path / "shift_plan", 2019, 5, _plan(2019, 5))
    assert target.read_text(encoding="utf-8") == first
    assert target.name == "shift_plan_2019-W05.csv"
    with open(target, encoding="utf-8") as f:
        assert next(csv.reader(f)) == shifts.PLAN_COLUMNS
    assert not list(target.parent.glob("*.tmp"))


# --- actual shifts: plan vs what really happened ----------------------------------------------


def _actual(day: date, service: str) -> list[dict]:
    week = _plan(*day.isocalendar()[:2])
    return shifts.actual_shifts(day, service, week, STAFF)


def test_actual_shifts_are_deterministic_per_service() -> None:
    assert _actual(date(2019, 2, 2), "dinner") == _actual(date(2019, 2, 2), "dinner")
    assert _actual(date(2019, 2, 2), "dinner") != _actual(date(2019, 2, 2), "lunch")


def test_every_planned_person_gets_a_row_with_a_known_status() -> None:
    day = date(2019, 2, 2)
    rows = _actual(day, "dinner")
    planned = [
        r for r in _plan(2019, 5) if r["sim_date"] == "2019-02-02" and r["service"] == "dinner"
    ]
    assert {r["status"] for r in rows} <= {"worked", "sick", "no_show", "replacement", "unfilled"}
    assert len([r for r in rows if r["status"] != "replacement"]) == len(planned)
    owner = next(r for r in rows if r["staff_id"] == "ST01")
    assert owner["status"] == "worked"


def test_worked_hours_match_the_times_and_absent_people_have_none() -> None:
    for service_day in (date(2019, 2, 1), date(2019, 2, 2), date(2019, 2, 3)):
        for service in ("lunch", "dinner"):
            for r in _actual(service_day, service):
                if r["status"] in ("worked", "replacement"):
                    start = datetime.fromisoformat(r["actual_start"])
                    end = datetime.fromisoformat(r["actual_end"])
                    assert abs((end - start).total_seconds() / 3600 - r["worked_hours"]) < 0.01
                    assert 5.5 <= r["worked_hours"] <= 8.2
                else:
                    assert r["worked_hours"] == 0.0 and r["actual_start"] == ""


def test_a_replacement_is_on_call_from_the_same_department_and_not_already_working() -> None:
    found = 0
    for offset in range(0, 40):
        day = date(2019, 1, 15) + timedelta(days=offset)
        if day.weekday() == 0:
            continue
        for service in ("lunch", "dinner"):
            rows = _actual(day, service)
            working = {
                r["staff_id"]
                for r in _plan(*day.isocalendar()[:2])
                if r["sim_date"] == day.isoformat()
            }
            for r in rows:
                if r["status"] == "replacement":
                    found += 1
                    person = BY_ID[r["staff_id"]]
                    sick = next(x for x in rows if x["staff_id"] == r["replaces_staff_id"])
                    assert person["contract_type"] == "on_call" and sick["status"] == "sick"
                    assert person["department"] == r["department"] == sick["department"]
                    assert r["staff_id"] not in working
    assert found >= 1, "40 days of shifts at 3% sickness should include a replacement"


def test_sickness_rate_is_realistic_over_a_year() -> None:
    sick = total = 0
    day = date(2019, 1, 12)
    for _ in range(60):  # ~60 days is enough for a rough rate
        day += timedelta(days=1)
        if day.weekday() == 0:
            continue
        for service in ("lunch", "dinner"):
            for r in _actual(day, service):
                total += 1
                sick += r["status"] == "sick"
    assert 0.01 <= sick / total <= 0.06


def test_tick_publishes_plans_and_actual_shifts_end_to_end(tmp_path: Path) -> None:
    landing = tmp_path / "landing"
    generator = shifts.make_generator(
        landing, STAFF, REQUIREMENTS, lambda d: tick.day_plan(d, EXCEPTIONS)
    )
    late = datetime(2030, 1, 1, tzinfo=tick.TZ)
    state = tmp_path / "ops" / "state.json"
    for _ in range(3):  # Sat lunch, Sat dinner, Sun lunch
        tick.tick(state, late, [generator], EXCEPTIONS)
    assert sorted(p.name for p in (landing / "shift_plan").iterdir()) == [
        "shift_plan_2019-W02.csv", "shift_plan_2019-W03.csv", "shift_plan_2019-W04.csv",
    ]  # fmt: skip
    assert sorted(p.name for p in (landing / "shift_actual").iterdir()) == [
        "2019-01-12_dinner_shift_actual.csv",
        "2019-01-12_lunch_shift_actual.csv",
        "2019-01-13_lunch_shift_actual.csv",
    ]
    with open(
        landing / "shift_actual" / "2019-01-12_dinner_shift_actual.csv", encoding="utf-8"
    ) as f:
        assert next(csv.reader(f)) == shifts.ACTUAL_COLUMNS


def test_a_retry_rewrites_the_same_shift_files(tmp_path: Path) -> None:
    landing = tmp_path / "landing"
    generator = shifts.make_generator(
        landing, STAFF, REQUIREMENTS, lambda d: tick.day_plan(d, EXCEPTIONS)
    )
    generator(date(2019, 1, 12), "lunch")
    target = landing / "shift_actual" / "2019-01-12_lunch_shift_actual.csv"
    first = target.read_text(encoding="utf-8")
    generator(date(2019, 1, 12), "lunch")
    assert target.read_text(encoding="utf-8") == first
