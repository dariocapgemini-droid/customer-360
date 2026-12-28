# Data discovery — what does a restaurant owner care about?

Workshop document for the owner. Goal: agree **which data we simulate, from which system, at what grain**,
before writing generators. Edit freely; decisions go into ADRs / business docs.

## 1. How the restaurant works (one service)
1. Before service: deliveries arrive (supplier invoice / delivery note), prep, staff clock in.
2. Guests arrive — booked (booking system) or walk-in. Table assigned; covers = number of guests.
3. Orders entered in the **POS** (kassaregister); kitchen tickets printed.
4. Bill paid (card/Swish/cash, maybe split, maybe tip). POS writes a **receipt** (kvitto).
5. After service: staff clock out; at day close the POS prints the **Z-report** (dagsrapport).
6. Later: reviews appear online; invoices are paid; the accountant books everything.

## 2. The numbers an owner watches
| KPI | Definition | Typical target (casual dining) | Needs data from |
|---|---|---|---|
| Covers | guests served per service/day/week | ~900/week (our baseline) | POS |
| Average spend per cover | net sales ÷ covers | ~180 SEK lunch, ~450 SEK dinner | POS |
| Table turns | covers ÷ seats per service | 1.2–2.5 | POS, floor plan |
| Food cost % | cost of food used ÷ food sales | 28–32% | invoices, stock, POS |
| Beverage cost % | cost of drinks ÷ drink sales | 20–30% | invoices, POS |
| Labour cost % | wages incl. social fees ÷ sales | 30–35% | shifts, wage rates, POS |
| Prime cost % | food + bev + labour cost ÷ sales | < 65% | all of the above |
| No-show rate | no-shows ÷ bookings | < 5–10% | booking system |
| Rating | avg stars, review sentiment | ≥ 4.3 | reviews |
| Waste | discarded food value | trend ↓ | owner's waste log |

## 3. Source-system inventory
| Source | Real-world examples | Owner | Format we simulate | Frequency | Key entities | Realistic quirks |
|---|---|---|---|---|---|---|
| POS (certified till) | Trivec, Caspeco, Onslip, Zettle (we use a fictional one) | system | receipts JSON per service; Z-report CSV per day | per service / daily | receipt, receipt_line, payment, menu_item | voids, refunds, split bills, tips, VAT 12/25%, late corrections |
| Booking system | Bokabord, Waiteraid, TheFork (fictional one) | system | reservations CSV export | per service | reservation, guest (contact) | no-shows, late cancels, walk-ins absent, duplicate guests |
| Owner's Excel/CSV | — | owner | `staff.csv`, `shifts.xlsx`, menu price sheet | weekly / ad hoc | staff, shift, menu price | typos, renamed columns, missing rows |
| Supplier invoices | e-invoice / PDF by email | suppliers → accountant | PDF (later) | per delivery / weekly | supplier, invoice, invoice_line, ingredient | units vary (kg/st/kartong), price changes |
| Reviews | Google, TripAdvisor (fictional) | public | JSON/text | a few per service | review | languages SV/EN/IT, sarcasm, mentions of dishes and staff |
| Business documents | menu, handbook, policies | owner | Markdown → PDF | when changed | — (unstructured) | versions, seasonal menus |
| Emails | guest questions, supplier issues | owner | .eml / text (later) | ad hoc | — | allergen questions, complaints |

## 4. Candidate entities
| Entity | Grain | Key fields (draft) | Now (Phase 0) / Later |
|---|---|---|---|
| menu_item | one dish/drink version | item_id, name_it, category, menu (lunch/dinner), price_sek, vat_rate, allergens, diet (VG/V/LF), cost_per_portion_sek (from recipes, ADR-0011), valid_from | Now |
| receipt | one bill | receipt_id, receipt_no (sequential), service_date, service (lunch/dinner), table_no, covers, opened_at, closed_at, total_gross, total_vat, staff_id | Now |
| receipt_payment | one payment of a bill (1-4 per receipt, ADR-0010) | receipt_id, payment_no, method (card/swish/cash), amount, tip_amount (card only), paid_at | Now |
| receipt_line | one item on a bill | receipt_id, line_no, item_id, qty, unit_price, discount, void_flag | Now |
| z_report | one business day | business_date, gross_sales, vat_12, vat_25, card, swish, cash, tips_card, cash_expected, cash_counted, cash_difference, receipts_count, covers | Now |
| reservation_fee | one charged no-show / late-cancel fee | reservation_id, charged_at, amount, reason | Now |
| tip_payout | one staff member's monthly share of the tip pool | month, staff_id, hours_worked, amount | Later (with payroll) |
| reservation | one booking | reservation_id, created_at, service_date, service, party_size, status (seated/no_show/cancelled), guest_name, phone/email (fake), channel | Now |
| staff | one employee | staff_id, name, role, contract_type, hourly_rate_sek, start_date | Now (manual file) |
| shift_plan | planned shift (published two weeks ahead) | iso_week, sim_date, service, staff_id, role, shift_start, shift_end, planned_hours | Now (manual file, ADR-0012) |
| shift_actual | worked shift, plan vs actual | sim_date, service, staff_id, status, actual_start, actual_end, worked_hours, replaces_staff_id | Now (manual file, ADR-0012) |
| review | one review | review_id, platform, posted_at, rating, language, text | Now (few) |
| ingredient | one purchasable article | ingredient_id, name, category, unit, supplier_id, pack, pack_price_sek, unit_price_sek, edible_yield, vat_rate, allergens, valid_from | Now (manual file) |
| recipe_line | one ingredient of a dish | item_id, ingredient_id, qty_per_portion | Now (manual file) |
| waste_log | one waste entry | logged_on, service, ingredient_id or item_id, quantity, unit, reason, staff_id | Now (manual file) |
| stocktake | monthly stock count | month, ingredient_id, counted_qty, unit | Later (monthly) |
| supplier | one supplier | supplier_id, name, category, payment_terms, delivery_days | Later (Phase 2) |
| invoice / invoice_line | one invoice / line | invoice_no, supplier_id, date, lines(qty, unit, price) | Later (Phase 2) |
| guest | one person across systems | guest_id (resolved) | Later (Phase 5) |

## 5. Open questions for the owner
1. POS flavour: do receipts export per service (JSON via "API") and a Z-report per day? **TODO(owner)**
2. Payment mix: decided 2026-12-28 (card 72% / Swish 20% / cash 8%, card tips shared by all staff, split bills 12%, no-show fee), see ADR-0010. Tax questions for tips stay `TODO(owner)`.
3. Booking share vs walk-ins (lunch vs dinner)? Channels (web, phone, third party)? **TODO(owner)**
4. Staff: which roles, full/part time, hourly rates? Do you plan shifts in Excel weekly? **TODO(owner)**
5. Seasonality and events: summer slowdown? July closure? Christmas (julbord)? **TODO(owner)**
6. How "messy" should the data be at the start (typos, late corrections)? **TODO(owner)**
7. Do guests' personal details (name, phone) appear in bookings? (fake, but treat as PII) **TODO(owner)**
