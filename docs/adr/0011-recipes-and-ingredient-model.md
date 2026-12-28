# ADR-0011: Food cost is computed from recipe lines and ingredient prices

- **Status:** accepted
- **Date:** 2026-12-28
- **Deciders:** owner, Claude

## Context
The first cost sheet (`menu_item_cost.csv`) held invented cost percentages per dish. The owner wants food cost computed
from real ingredients so that menu, suppliers, allergens, waste and invoices connect.

## Decision
- **Recipe cards for all 34 dishes** (28 dinner, 6 lunch): `data/manual/recipe_line.csv` (`item_id`, `ingredient_id`, `qty_per_portion` in the ingredient's unit).
- **Ingredient master** `data/manual/ingredient.csv`: supplier, pack size and price (2019 level, excl. VAT), `unit_price_sek`,
  `edible_yield` (trim loss), VAT rate and EU allergen codes.
- **Cost per portion** = sum of `qty_per_portion × unit_price_sek / edible_yield`; `menu_item_cost.csv` is derived from it (same columns as before).
  A *kitchen allowance* line covers oil, butter, herbs, salt and garnish (1 unit = 1 SEK).
- **One source for allergens and diet:** a dish's allergens must equal the union of its ingredients' allergens; vegan dishes contain no meat, fish, dairy or egg.
- **Buying process (documents for Phase 2):** order (email/phone/web) → delivery note → invoice, with seasonal prices, ~5% short deliveries and ~3% wrong invoice prices.
- **Waste and stock:** daily `waste_log.csv` and a monthly stocktake from day one; they enable waste % and actual-vs-theoretical food cost.

## Consequences
- The old invented percentages are replaced: dinner food cost is about 26% of net food revenue, lunch about 22%.
- Price changes (seasonal, annual) update `unit_price_sek` over time; the cost sheet must be recomputed (a test checks it matches).
- Drinks have no recipes yet (cost from the purchase price per bottle or keg, later).
- Supplier invoices and delivery notes (PDF, Phase 2) must use these ingredients, units and prices.
