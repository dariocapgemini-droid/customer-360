---
doc_type: staff_roster
title: Staff roster (owner's list)
language: en
version: 0.2
effective_from: 2019-01-12
owner: owner
status: draft
lakehouse_target: /Volumes/trattoria_landing/manual/files/documents/hr/
---

# Staff roster — Trattoria Vasastan

The owner keeps this list by hand; the same data is in `data/manual/staff.csv`. All persons are fictional.
**12 baseline staff** (ST01–ST12, owner included) **+ 4 on-call hourly staff** (ST13–ST16, timanställda).
Rates are at a **2019 level** (about 20% below the first draft) and indicative, roughly in line with a hospitality
collective agreement — `TODO(owner): confirm roles, contract types and rates.`
Labour cost = pay + employer social contributions (arbetsgivaravgift 31.42%) + holiday pay for hourly staff (semesterersättning 12%).
Monthly salaries are for 40 h/week; evening/weekend supplements (OB) are not modelled yet.

| staff_id | Name | Role | Contract | Hours/week | Rate | Start date | Notes |
|---|---|---|---|---|---|---|---|
| ST01 | Luca Moretti | Owner / general manager | owner, none | 60 | — | 2019-01-12 | works the floor at dinner; no salary in labour cost; `TODO(owner)` persona name |
| ST02 | Giulia Ferraro | Head chef (kökschef) | permanent, monthly | 40 | 33 600 SEK/month | 2019-01-12 | pasta specialist |
| ST03 | Erik Lindqvist | Sous chef | permanent, monthly | 40 | 28 800 SEK/month | 2019-01-12 |  |
| ST04 | Amira Haddad | Cook (kock) — pasta station | permanent, hourly | 40 | 150 SEK/h | 2019-01-12 |  |
| ST05 | Jonas Berg | Cook (kock) — grill/secondi | permanent, hourly | 40 | 145 SEK/h | 2019-01-12 | full-time from opening |
| ST06 | Samuel Okafor | Dishwasher (diskare) | permanent, hourly | 40 | 130 SEK/h | 2019-01-12 |  |
| ST07 | Wilma Sjöberg | Dishwasher (diskare) — weekends | on-call, hourly | 20 | 125 SEK/h | 2019-01-12 | student |
| ST08 | Francesca Rizzo | Head waiter (hovmästare) | permanent, monthly | 40 | 27 200 SEK/month | 2019-01-12 | runs the floor, bookings |
| ST09 | Oscar Nyström | Waiter (servitör) | permanent, hourly | 36 | 140 SEK/h | 2019-01-12 |  |
| ST10 | Elin Karlsson | Waitress (servitris) | permanent, hourly | 32 | 135 SEK/h | 2019-01-12 |  |
| ST11 | Matteo Conti | Waiter / bartender | permanent, hourly | 36 | 140 SEK/h | 2019-01-12 | wine & cocktails |
| ST12 | Sara Lund | Waitress — weekends | on-call, hourly | 20 | 130 SEK/h | 2019-01-12 | student |
| ST13 | Daniele Greco | Cook (kock) — on call | on-call, hourly | 36 | 145 SEK/h | 2019-01-12 | covers busy services and days off |
| ST14 | Ida Wallin | Waitress — on call | on-call, hourly | 28 | 135 SEK/h | 2019-01-12 |  |
| ST15 | Karim Said | Waiter — on call | on-call, hourly | 20 | 130 SEK/h | 2019-01-12 | evenings and weekends |
| ST16 | Nora Eklund | Dishwasher — on call | on-call, hourly | 28 | 125 SEK/h | 2019-01-12 | evenings and weekends |

## Service staffing (draft) and coverage
Shift length incl. preparation and closing: lunch 6 h, dinner 7 h.
| Service | Kitchen | Floor | Dish |
|---|---|---|---|
| Tue–Fri lunch | 2 (chef/sous + pasta cook) | 2 | 1 |
| Tue–Thu and Sun dinner | 3 | 3 (+ owner) | 1 |
| Fri and Sat dinner | 4 | 4 (+ owner) | 2 |
| Sat and Sun lunch | 2 | 2 | 1 |

Needed per week: kitchen 212 h, floor 212 h, dish 92 h (516 h). Planned: kitchen 196 h, floor 212 h, dish 88 h (496 h, 96%).
The gap in the kitchen is covered by the head chef and sous chef staying longer.
Estimated labour cost ≈ 30–35% of net revenue (the usual 30–35% target for restaurants); see `tests/test_staff_data.py`.

`TODO(owner): Who plans shifts, and how far ahead? How are on-call staff called in?`
`TODO(owner): Terrace waiter in summer (16 seats)? Decide with the permit in April 2019.`
