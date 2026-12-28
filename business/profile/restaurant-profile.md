---
doc_type: profile
title: Trattoria Vasastan — restaurant profile
language: en
version: 0.1
effective_from: 2019-01-12
owner: owner
status: draft
lakehouse_target: /Volumes/trattoria_landing/manual/files/documents/profile/
---

# Trattoria Vasastan — restaurant profile

## Concept
A casual **neighbourhood trattoria** in Vasastan, Stockholm. Fresh pasta made in-house every morning,
regional Italian cooking (mostly central and northern Italy), a short wine list of small Italian producers,
and a weekday *dagens lunch* for people working nearby. Warm, family-style service; no tablecloths, paper menus.

## Key facts
| Item | Value |
|---|---|
| Legal entity | Trattoria Vasastan AB (fictional), org.nr 559999-0101 |
| Address | Fictional address on Upplandsgatan, 113 xx Stockholm (Vasastan) — `TODO(owner): street number/name ok?` |
| Opening date | **Saturday 2019-01-12** (simulated clock, ADR-0007) — `TODO(owner): ok to open on a Saturday?` |
| Seats | 40 indoor (10 tables: 6×2, 3×4, 1×8 combinable) — `TODO(owner): table layout?` ; outdoor terrace 16 seats (seasonal, **closed at opening**: cold and dark in a Stockholm winter; permit decision in April 2019, see ADR-0007) — `TODO(owner): staffing and opening date of the terrace` |
| Opening hours | Tue–Fri lunch 11:00–14:30, dinner 17:00–22:30; Sat–Sun lunch 12:00–15:00, dinner 17:00–23:00; **Monday closed** (weekly day off) — `TODO(owner): per holiday decide closed/open/special hours; if a holiday falls on the day off and we open, move the day off (ADR-0007)` |
| Staff | 12 baseline staff (owner included) + 4 on-call hourly staff (see `staff/staff-roster.md`) |
| Target volume | ~900 covers/week (≈35% lunch, ≈65% dinner) |
| Average spend per cover | ≈180 SEK weekday lunch (Tue–Fri; weekend lunch uses the dinner menu and is higher), ≈450 SEK dinner (incl. VAT) |
| Systems | Certified POS "KassaNova" (fictional), booking tool "BordBokaren" (fictional), Excel for staff & costs |
| Payment | Card, Swish and cash; card tips shared by all staff (see `policies/payment-and-tips-policy.md`, ADR-0010) |

## Owner (persona)
`TODO(owner): your persona's name and background.` Draft: **Luca Moretti** (fictional), 38, born in Bologna,
moved to Stockholm 2015, previously sous-chef at other restaurants in town (unnamed). First own restaurant. Runs the business
on gut feeling, the till's daily report and one Excel workbook — until data starts to help.

## Positioning
- Guests: locals from Vasastan (families, couples), office workers at lunch, weekend groups.
- Competitors: other Italian and neighbourhood restaurants nearby (not modelled individually).
- Promise: "La cucina di casa, i Vasastan" — home-style Italian, fair prices.

## Year-one goals (business story)
1. Reach ~900 covers/week by month 3. — `TODO(owner): realistic ramp-up?`
2. Food cost ≤ 30%, labour cost ≤ 35%, rating ≥ 4.4.
3. Build a base of regulars (later: Customer 360).
4. Year 2 ambitions: second site and a jarred sauce deli line (*sughi* in jars) sold in-house and to local shops.
