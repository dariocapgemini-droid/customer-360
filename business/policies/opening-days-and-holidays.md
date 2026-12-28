---
doc_type: policy
title: Öppettider och helgdagar / Opening days and holidays
language: sv+en
version: 0.1
effective_from: 2019-01-12
owner: owner
status: draft
lakehouse_target: /Volumes/trattoria_landing/manual/files/documents/policies/
---

# Öppettider och helgdagar / Opening days and holidays

## Svenska
- Vi har öppet **tisdag–söndag**; **måndag är vår lediga dag**. Vanliga öppettider: se restaurangprofilen.
- På helgdagar bestämmer ägaren från fall till fall (tabellen nedan är vårt förslag). Faller en helgdag på måndagen och vi
  har öppet, **flyttas den lediga dagen** till nästa dag i veckan som vi har öppet.
- Alla helgdagar och bestämmelser listas i `opening_exception.csv`; personalen får veckans öppna dagar i god tid för skiftplaneringen.
- Midsommarafton, julafton och nyårsafton är inga allmänna helgdagar, men vi behandlar dem som sådana.

## English
- Open **Tuesday–Sunday**; **Monday is the weekly day off**. If a holiday falls on a Monday and we open, the day off moves to the
  next open-able day that week. The owner decides per holiday; the table is our suggestion. Staff get the open days of the coming
  weeks in time for shift planning.

## Förslag per helgdag / Suggestion per holiday (`TODO(owner)`: review every row)
| Holiday | Rule | Decision | Hours | Demand |
|---|---|---|---|---|
| Nyårsdagen | 1 Jan | closed | — | — |
| Trettondedag jul | 6 Jan | open | normal | 0.9 |
| Långfredagen | Friday before Easter | open | normal | 0.9 |
| Påskafton | Saturday before Easter | open | normal | 1.1 |
| Påskdagen | Easter Sunday | closed | — | — |
| Annandag påsk | Monday after Easter | special: dinner only (day off moves to Tuesday) | dinner | 0.8 |
| Första maj | 1 May | open | normal | 1.0 |
| Kristi himmelsfärdsdag | Easter + 39 days (Thursday) | open | normal | 1.0 |
| Nationaldagen | 6 Jun | open | normal | 1.0 |
| Pingstdagen | Easter + 49 days (Sunday) | open | normal | 0.9 |
| Midsommarafton | Friday 19–25 Jun | closed | — | — |
| Midsommardagen | Saturday 20–26 Jun | closed | — | — |
| Alla helgons dag | Saturday 31 Oct–6 Nov | open | normal | 1.0 |
| Julafton | 24 Dec | closed | — | — |
| Juldagen | 25 Dec | closed | — | — |
| Annandag jul | 26 Dec | special: dinner only | dinner | 1.1 |
| Nyårsafton | 31 Dec | special: set menu, dinner only, booking required | dinner | 1.5 |

Weekday lunch (Tue–Fri) is not served on holidays; on Saturdays, Sundays and holidays that are open, lunch uses the dinner menu.
`TODO(owner): other special days (Valentine's Day, Mother's Day, the week before Christmas: julbord)? Add them as exceptions later.`
`TODO(owner): staff pay on holidays (OB supplements) is not modelled yet.`

## Simulation notes (not part of the guest-facing document)
The holiday dates are computed from rules (Easter formula), so the simulation is deterministic; the decisions are configuration
(`generators/swedish_holidays.py`, table `DECISIONS`) written to `data/manual/opening_exception.csv` for 2019-2028.
The calendar in `bundle/src/tick.py` reads the file (`/Volumes/trattoria_landing/manual/files/opening_exception.csv`, uploaded on deploy) after the Monday rule, so closed days are never simulated.
For shift planning it writes the opening days of the service's **ISO week and of the coming week** to `weekly_opening/<year>-W<week>.csv` in the ops state volume. Week numbers are the Swedish ones (ISO 8601: weeks start on Monday, week 1 holds the first Thursday).
