"""Swedish public holidays (and de-facto holiday eves) as an opening-days suggestion, 2019-2028.

Dates are computed from rules (Easter by the Gregorian algorithm), never copied from a real
calendar, so the simulation stays deterministic. The restaurant's decision per holiday is the
`DECISIONS` table below: the part the owner reviews (mirrored in
`business/policies/opening-days-and-holidays.md`).
Run `python generators/swedish_holidays.py` to rewrite `data/manual/opening_exception.csv`.
Weekly day off = Monday (ADR-0007). If a Monday holiday is OPEN, the day off moves to the next
day that is open.
"""

from __future__ import annotations

import csv
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "manual" / "opening_exception.csv"
FIRST_YEAR, LAST_YEAR = 2019, 2028
COLUMNS = [
    "date", "weekday", "holiday_sv", "holiday_en", "kind", "decision", "open_lunch", "open_dinner",
    "demand_factor", "weekly_day_off_moved_to", "reason",
]  # fmt: skip

# key -> (decision, open_lunch, open_dinner, demand_factor, reason)
# decision: closed | open | special (special = changed hours or menu)
DECISIONS = {
    "nyarsdagen": ("closed", False, False, 0.0, "staff rest after New Year's Eve"),
    "trettondedag_jul": ("open", True, True, 0.9, "normal hours, a bit quieter"),
    "langfredagen": ("open", True, True, 0.9, "normal hours, many guests are off work"),
    "paskafton": ("open", True, True, 1.1, "busy weekend before Easter"),
    "paskdagen": ("closed", False, False, 0.0, "Easter Sunday: family day"),
    "annandag_pask": ("special", False, True, 0.8, "dinner only; weekly day off moves"),
    "forsta_maj": ("open", True, True, 1.0, "normal hours"),
    "kristi_himmelsfard": ("open", True, True, 1.0, "normal hours, long weekend"),
    "nationaldagen": ("open", True, True, 1.0, "normal hours"),
    "pingstdagen": ("open", True, True, 0.9, "normal hours, a bit quieter"),
    "midsommarafton": ("closed", False, False, 0.0, "city empties; staff off"),
    "midsommardagen": ("closed", False, False, 0.0, "city empties; staff off"),
    "alla_helgons_dag": ("open", True, True, 1.0, "normal hours"),
    "julafton": ("closed", False, False, 0.0, "family day"),
    "juldagen": ("closed", False, False, 0.0, "family day"),
    "annandag_jul": ("special", False, True, 1.1, "dinner only; guests want to eat out"),
    "nyarsafton": ("special", False, True, 1.5, "set menu, dinner only, booking required"),
}
NAMES = {  # key -> (Swedish, English, kind)
    "nyarsdagen": ("Nyårsdagen", "New Year's Day", "public_holiday"),
    "trettondedag_jul": ("Trettondedag jul", "Epiphany", "public_holiday"),
    "langfredagen": ("Långfredagen", "Good Friday", "public_holiday"),
    "paskafton": ("Påskafton", "Easter Eve", "holiday_eve"),
    "paskdagen": ("Påskdagen", "Easter Sunday", "public_holiday"),
    "annandag_pask": ("Annandag påsk", "Easter Monday", "public_holiday"),
    "forsta_maj": ("Första maj", "May Day", "public_holiday"),
    "kristi_himmelsfard": ("Kristi himmelsfärdsdag", "Ascension Day", "public_holiday"),
    "nationaldagen": ("Nationaldagen", "National Day", "public_holiday"),
    "pingstdagen": ("Pingstdagen", "Whit Sunday", "public_holiday"),
    "midsommarafton": ("Midsommarafton", "Midsummer Eve", "holiday_eve"),
    "midsommardagen": ("Midsommardagen", "Midsummer Day", "public_holiday"),
    "alla_helgons_dag": ("Alla helgons dag", "All Saints' Day", "public_holiday"),
    "julafton": ("Julafton", "Christmas Eve", "holiday_eve"),
    "juldagen": ("Juldagen", "Christmas Day", "public_holiday"),
    "annandag_jul": ("Annandag jul", "Boxing Day", "public_holiday"),
    "nyarsafton": ("Nyårsafton", "New Year's Eve", "holiday_eve"),
}


def easter(year: int) -> date:
    """Easter Sunday (anonymous Gregorian algorithm)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7  # noqa: E741
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)


def _saturday_from(start: date) -> date:
    return start + timedelta(days=(5 - start.weekday()) % 7)


def _friday_from(start: date) -> date:
    return start + timedelta(days=(4 - start.weekday()) % 7)


def holidays(year: int) -> dict[str, date]:
    e = easter(year)
    midsummer_eve = _friday_from(date(year, 6, 19))
    return {
        "nyarsdagen": date(year, 1, 1),
        "trettondedag_jul": date(year, 1, 6),
        "langfredagen": e - timedelta(days=2),
        "paskafton": e - timedelta(days=1),
        "paskdagen": e,
        "annandag_pask": e + timedelta(days=1),
        "forsta_maj": date(year, 5, 1),
        "kristi_himmelsfard": e + timedelta(days=39),
        "nationaldagen": date(year, 6, 6),
        "pingstdagen": e + timedelta(days=49),
        "midsommarafton": midsummer_eve,
        "midsommardagen": midsummer_eve + timedelta(days=1),
        "alla_helgons_dag": _saturday_from(date(year, 10, 31)),
        "julafton": date(year, 12, 24),
        "juldagen": date(year, 12, 25),
        "annandag_jul": date(year, 12, 26),
        "nyarsafton": date(year, 12, 31),
    }


def build_rows(first_year: int = FIRST_YEAR, last_year: int = LAST_YEAR) -> list[list]:
    entries = []
    for year in range(first_year, last_year + 1):
        for key, day in holidays(year).items():
            entries.append((day, key))
    entries.sort()
    closed = {day for day, key in entries if DECISIONS[key][0] == "closed"}
    rows = []
    for day, key in entries:
        decision, lunch, dinner, factor, reason = DECISIONS[key]
        moved_to = ""
        if day.weekday() == 0 and decision != "closed":  # Monday is the weekly day off but we open
            nxt = day + timedelta(days=1)
            while nxt in closed:
                nxt += timedelta(days=1)
            moved_to = nxt.isoformat()
        sv, en, kind = NAMES[key]
        rows.append(
            [day.isoformat(), day.strftime("%A"), sv, en, kind, decision,
             str(lunch).lower(), str(dinner).lower(), factor, moved_to, reason]
        )  # fmt: skip
    return rows


def main() -> None:
    with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(build_rows())
    print(f"wrote {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
