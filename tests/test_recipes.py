"""Recipes, ingredients, menus and the cost sheet must agree with each other (ADR-0011)."""

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANUAL = ROOT / "data" / "manual"
MENU_DIR = ROOT / "business" / "menu"
ITEM = re.compile(r"^\| ([A-Z]\d\d) \| .*? \| .*? \| .*? \| (\d+) \| (.*?) \| (.*?) \|$", re.M)
ANIMAL = {"meat", "fish", "dairy", "egg"}


def _csv(name: str) -> list[dict]:
    with open(MANUAL / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _menu() -> dict[str, dict]:
    items = {}
    for name in ("dinner-menu.md", "lunch-menu.md"):
        for m in ITEM.finditer((MENU_DIR / name).read_text(encoding="utf-8")):
            allergens = {a.strip() for a in m.group(3).split(",") if a.strip().isdigit()}
            items[m.group(1)] = {
                "price": int(m.group(2)),
                "allergens": allergens,
                "diet": m.group(4).split(),
            }
    return items


INGREDIENTS = {r["ingredient_id"]: r for r in _csv("ingredient.csv")}
LINES: dict[str, list[dict]] = {}
for _line in _csv("recipe_line.csv"):
    LINES.setdefault(_line["item_id"], []).append(_line)
MENU = _menu()


def test_every_dish_has_a_recipe_and_every_recipe_a_dish() -> None:
    assert set(LINES) == set(MENU)
    for lines in LINES.values():
        for line in lines:
            assert line["ingredient_id"] in INGREDIENTS, line
            assert float(line["qty_per_portion"]) > 0


def test_ingredients_have_a_known_supplier_and_sane_prices() -> None:
    suppliers = set(
        re.findall(
            r"^\| (SUP\d\d) \|",
            (ROOT / "business/suppliers/supplier-register.md").read_text(),
            re.M,
        )
    )
    for ing in INGREDIENTS.values():
        assert ing["supplier_id"] in suppliers, ing["ingredient_id"]
        unit_price = float(ing["pack_price_sek"]) / float(ing["pack_qty"])
        assert abs(unit_price - float(ing["unit_price_sek"])) < 0.01, ing["ingredient_id"]
        assert 0.3 <= float(ing["edible_yield"]) <= 1.0


def test_dish_allergens_are_the_union_of_ingredient_allergens() -> None:
    for item_id, lines in LINES.items():
        union = set()
        for line in lines:
            union |= set(INGREDIENTS[line["ingredient_id"]]["allergens"].split())
        assert union == MENU[item_id]["allergens"], (
            f"{item_id}: {sorted(union)} vs {sorted(MENU[item_id]['allergens'])}"
        )


def test_diet_flags_agree_with_ingredient_categories() -> None:
    for item_id, lines in LINES.items():
        cats = {INGREDIENTS[line["ingredient_id"]]["category"] for line in lines}
        if "VG" in MENU[item_id]["diet"]:
            assert not cats & ANIMAL, f"{item_id} is vegan but has {cats & ANIMAL}"
        if "V" in MENU[item_id]["diet"]:
            assert not cats & {"meat", "fish"}, f"{item_id} is vegetarian but has meat or fish"


def test_cost_sheet_is_computed_from_the_recipes() -> None:
    costs = {r["item_id"]: r for r in _csv("menu_item_cost.csv")}
    assert set(costs) == set(MENU)
    for item_id, lines in LINES.items():
        expected = sum(
            float(line["qty_per_portion"])
            * float(INGREDIENTS[line["ingredient_id"]]["unit_price_sek"])
            / float(INGREDIENTS[line["ingredient_id"]]["edible_yield"])
            for line in lines
        )
        assert abs(float(costs[item_id]["cost_per_portion_sek"]) - expected) < 0.01, item_id


def test_food_cost_is_realistic_overall_and_per_dish() -> None:
    costs = _csv("menu_item_cost.csv")
    pct = [float(r["food_cost_pct"]) for r in costs]
    assert all(10 <= p <= 45 for p in pct)
    dinner = [float(r["food_cost_pct"]) for r in costs if r["item_id"][0] != "L"]
    assert 22 <= sum(dinner) / len(dinner) <= 32
