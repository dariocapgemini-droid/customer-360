# data/manual/

Files the owner maintains **by hand** — the "Excel" reality of a small restaurant:
- `staff.csv` (same people as `business/staff/staff-roster.md`: 12 baseline + 4 on-call staff, 2019 pay level)
- `ingredient.csv` (81 articles: supplier, pack, 2019 price, yield, allergens), `recipe_line.csv` (ingredients per portion for all 34 dishes)
- `menu_item_cost.csv` (cost per portion and food cost %, **computed from the two files above**, ADR-0011)
- `waste_log.csv` (daily waste log; header only until the simulation writes entries), monthly `stocktake_<YYYY-MM>.csv` (later)
- `shifts_<iso-week>.xlsx` — weekly shift plan — *coming in Phase 0*

These are uploaded to `/Volumes/trattoria_landing/manual/files/` by the deploy job after approval (ADR-0008). Keep them fictional.
