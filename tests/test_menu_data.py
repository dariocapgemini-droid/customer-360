"""Menus, cost sheet and the business baseline (avg spend per cover) must agree with each other."""

import csv
import re
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MENU = ROOT / "business" / "menu"
ITEM = re.compile(r"^\| ([A-Z]\d\d) \| (.*?) \| .*? \| .*? \| (\d+) \| (.*?) \| (.*?) \|$", re.M)


def _items(name: str) -> dict[str, dict]:
    text = (MENU / name).read_text(encoding="utf-8")
    return {
        m.group(1): {
            "name": m.group(2),
            "price": int(m.group(3)),
            "allergens": {a.strip() for a in m.group(4).split(",")},
            "diet": m.group(5).split(),
        }
        for m in ITEM.finditer(text)
    }


def _drink_prices(id_pattern: str, column: int) -> list[int]:
    """Prices of drink rows whose ID matches the pattern; `column` counts cells after the ID."""
    text = (MENU / "drinks-wine-list.md").read_text(encoding="utf-8")
    rows = re.findall(rf"^\| {id_pattern} \|(.*)\|$", text, re.M)
    return [int(r.split("|")[column].strip().replace(" ", "")) for r in rows]


DINNER, LUNCH = _items("dinner-menu.md"), _items("lunch-menu.md")


def test_item_ids_are_unique_across_menus() -> None:
    assert not set(DINNER) & set(LUNCH)
    assert len(DINNER) >= 25, "dinner is the menu with more selection"
    assert 4 <= len(LUNCH) <= 8, "lunch is a short standard menu"


def test_diet_flags_are_consistent_with_allergens() -> None:
    for items in (DINNER, LUNCH):
        for item_id, it in items.items():
            assert ("LF" in it["diet"]) == ("7" not in it["allergens"]), item_id  # 7 = milk
            if "VG" in it["diet"]:
                assert not it["allergens"] & {"3", "4", "7"}, (
                    f"{item_id} vegan but has egg/fish/milk"
                )
    assert sum("VG" in it["diet"] for it in DINNER.values()) >= 3
    assert any("VG" in it["diet"] for it in LUNCH.values())


def test_cost_sheet_matches_menus() -> None:
    with open(ROOT / "data" / "manual" / "menu_item_cost.csv", encoding="utf-8") as f:
        rows = {r["item_id"]: r for r in csv.DictReader(f)}
    assert set(rows) == set(DINNER) | set(LUNCH)
    for item_id, row in rows.items():
        price = {**DINNER, **LUNCH}[item_id]["price"]
        assert int(row["price_incl_vat_sek"]) == price, item_id
        assert abs(float(row["net_price_sek"]) - price / 1.12) < 0.01, item_id
        assert 10 <= float(row["food_cost_pct"]) <= 45, item_id  # simple pasta is cheap


def test_dinner_average_spend_is_near_450_sek() -> None:
    """Basket model: courses per guest, 1.2 glasses of wine, some other drinks and coffee."""
    avg = {c: st.mean(v["price"] for k, v in DINNER.items() if k[0] == c) for c in "APSCD"}
    food = 0.5 * avg["A"] + 0.65 * avg["P"] + 0.40 * avg["S"] + 0.12 * avg["C"] + 0.45 * avg["D"]
    glass = st.mean(_drink_prices(r"W0\d", 3))
    other = st.mean(_drink_prices(r"B\d\d", 1))
    spend = food + 1.2 * glass + 0.35 * other + 0.30 * 35
    assert 400 <= spend <= 500, round(spend)


def test_lunch_average_spend_is_near_180_sek() -> None:
    """75% standard dish, 25% weekly special (145); 70% add a 40 SEK drink, 30% a 70 SEK extra."""
    dish = 0.75 * st.mean(v["price"] for v in LUNCH.values()) + 0.25 * 145
    spend = dish + 0.70 * 40 + 0.30 * 70
    assert 165 <= spend <= 195, round(spend)
