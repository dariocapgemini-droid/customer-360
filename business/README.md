# Business context — Trattoria Vasastan

Owner-owned documents describing the restaurant. Markdown here is the source of truth; later rendered to
PDF/DOCX and ingested as unstructured data (see `docs/adr/0002-…`).

| Document | Type | Language | Status | Feeds (later) |
|---|---|---|---|---|
| [profile/restaurant-profile.md](profile/restaurant-profile.md) | profile | en | draft | context for all generators; agent grounding |
| [menu/dinner-menu.md](menu/dinner-menu.md) | menu | it+sv+en | draft | `menu_item` dimension (dinner, 28 dishes), POS item list, allergen agent |
| [menu/lunch-menu.md](menu/lunch-menu.md) | menu | it+sv+en | draft | `menu_item` (lunch, 6 standard dishes) |
| [menu/lunch-weekly-special-template.md](menu/lunch-weekly-special-template.md) | template | sv+it | draft | weekly lunch specials (1-2 per week) |
| [menu/drinks-wine-list.md](menu/drinks-wine-list.md) | menu | it+sv | draft | `menu_item` (VAT 25%), beverage cost |
| [suppliers/supplier-register.md](suppliers/supplier-register.md) | supplier_register | sv | draft | `supplier`, invoice generator (Phase 2) |
| [staff/staff-roster.md](staff/staff-roster.md) | staff_roster | en | draft | `data/manual/staff.csv`, shifts, labour cost |
| [staff/personalhandbok.md](staff/personalhandbok.md) | handbook | sv | draft | HR/agent Q&A (unstructured) |
| [policies/booking-and-no-show-policy.md](policies/booking-and-no-show-policy.md) | policy | sv+en | draft | booking generator rules, guest emails |
| [policies/allergen-and-food-safety.md](policies/allergen-and-food-safety.md) | policy | sv | draft | allergen agent, compliance |
| [policies/payment-and-tips-policy.md](policies/payment-and-tips-policy.md) | policy | sv+en | draft | `receipt_payment`, tips, Z-report generator rules |
| [policies/opening-days-and-holidays.md](policies/opening-days-and-holidays.md) | policy | sv+en | draft | `opening_exception.csv`, shift planning, simulated calendar |

Open decisions: `grep -rn "TODO(owner)" business/`
