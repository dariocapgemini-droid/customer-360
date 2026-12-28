"""Swedish holidays: rule-based dates, owner decisions and the movable day off (ADR-0007)."""

import csv
import importlib.util
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "swedish_holidays", ROOT / "generators" / "swedish_holidays.py"
)
sh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sh)


def test_easter_dates_are_correct() -> None:
    assert sh.easter(2019) == date(2019, 4, 21)
    assert sh.easter(2024) == date(2024, 3, 31)
    assert sh.easter(2025) == date(2025, 4, 20)
    assert sh.easter(2027) == date(2027, 3, 28)


def test_2019_holidays_match_the_known_calendar() -> None:
    h = sh.holidays(2019)
    assert h["langfredagen"] == date(2019, 4, 19)
    assert h["annandag_pask"] == date(2019, 4, 22)
    assert h["kristi_himmelsfard"] == date(2019, 5, 30)
    assert h["pingstdagen"] == date(2019, 6, 9)
    assert h["midsommarafton"] == date(2019, 6, 21)
    assert h["alla_helgons_dag"] == date(2019, 11, 2)


def test_movable_holidays_fall_on_the_right_weekdays_every_year() -> None:
    for year in range(2019, 2029):
        h = sh.holidays(year)
        assert h["midsommarafton"].weekday() == 4 and 19 <= h["midsommarafton"].day <= 25
        assert h["midsommardagen"].weekday() == 5
        assert h["alla_helgons_dag"].weekday() == 5 and h["alla_helgons_dag"] >= date(year, 10, 31)
        assert h["langfredagen"].weekday() == 4 and h["paskdagen"].weekday() == 6
        assert h["annandag_pask"].weekday() == 0 and h["kristi_himmelsfard"].weekday() == 3


def test_every_holiday_has_a_decision_and_a_name() -> None:
    assert set(sh.holidays(2019)) == set(sh.DECISIONS) == set(sh.NAMES)


def test_open_monday_holidays_move_the_weekly_day_off() -> None:
    rows = {r[0]: r for r in sh.build_rows(2019, 2019)}
    easter_monday = rows["2019-04-22"]
    assert easter_monday[5] == "special" and easter_monday[9] == "2019-04-23"
    assert all(r[9] == "" for r in rows.values() if r[1] != "Monday")


def test_closed_holidays_have_no_service_and_open_ones_have_demand() -> None:
    for row in sh.build_rows():
        closed = row[5] == "closed"
        assert (row[6], row[7]) == (("false", "false") if closed else (row[6], "true"))
        assert (row[8] == 0.0) == closed


def test_csv_is_the_generator_output() -> None:
    with open(ROOT / "data" / "manual" / "opening_exception.csv", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert rows[0] == sh.COLUMNS
    expected = [[str(c) for c in r] for r in sh.build_rows()]
    assert rows[1:] == expected, "run: python generators/swedish_holidays.py"
