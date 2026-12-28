"""Roster, staff.csv and the staffing table must agree, and labour cost must be plausible."""

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "business" / "staff" / "staff-roster.md"
CSV_FILE = ROOT / "data" / "manual" / "staff.csv"

LUNCH_H, DINNER_H = 6, 7
# (services per week, kitchen, floor, dish, shift hours): mirrors the staffing table in the roster
SERVICES = [
    (4, 2, 2, 1, LUNCH_H),  # Tue-Fri lunch
    (4, 3, 3, 1, DINNER_H),  # Tue-Thu and Sun dinner
    (2, 4, 4, 2, DINNER_H),  # Fri and Sat dinner
    (2, 2, 2, 1, LUNCH_H),  # Sat and Sun lunch
]
SOCIAL, HOLIDAY_PAY = 0.3142, 0.12


def _staff() -> list[dict]:
    with open(CSV_FILE, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _needed(index: int) -> int:
    return sum(s[0] * s[index] * s[4] for s in SERVICES)


def test_csv_and_roster_list_the_same_people() -> None:
    text = ROSTER.read_text(encoding="utf-8")
    rows = {m.group(1): m.group(2) for m in re.finditer(r"^\| (ST\d\d) \| (.*?) \|", text, re.M)}
    people = {r["staff_id"]: r["name"] for r in _staff()}
    assert rows == people
    assert len(people) == 16, "12 baseline staff (owner included) + 4 on-call"


def test_hours_cover_the_staffing_table() -> None:
    planned = {"kitchen": 0, "floor": 0, "dish": 0}
    for r in _staff():
        if r["department"] in planned:
            planned[r["department"]] += int(r["hours_per_week"])
    for dept, index in (("kitchen", 1), ("floor", 2), ("dish", 3)):
        share = planned[dept] / _needed(index)
        assert 0.85 <= share <= 1.10, (
            f"{dept}: planned {planned[dept]} h vs needed {_needed(index)} h"
        )


def test_labour_cost_is_a_plausible_share_of_net_revenue() -> None:
    weekly = 0.0
    for r in _staff():
        if r["pay_type"] == "monthly":
            weekly += int(r["rate_sek"]) * 12 / 52 * (1 + SOCIAL)
        elif r["pay_type"] == "hourly":
            weekly += (
                int(r["hours_per_week"]) * int(r["rate_sek"]) * (1 + HOLIDAY_PAY) * (1 + SOCIAL)
            )
    # ~900 covers/week: 585 dinner x 450 SEK; 315 lunch (half weekday at 180, half weekend ~300)
    net_revenue = (585 * 450 + 315 * (0.5 * 180 + 0.5 * 300)) / 1.12
    share = weekly / net_revenue
    assert 0.28 <= share <= 0.38, f"labour {weekly:.0f} SEK/week = {share:.0%} of net revenue"


def test_pay_levels_are_2019_not_today() -> None:
    for r in _staff():
        if r["pay_type"] == "hourly":
            assert 120 <= int(r["rate_sek"]) <= 155, r["staff_id"]
        if r["pay_type"] == "monthly":
            assert 25_000 <= int(r["rate_sek"]) <= 36_000, r["staff_id"]
