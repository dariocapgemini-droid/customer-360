---
doc_type: template
title: Lunch — weekly special (template)
language: sv+it
version: 0.2
effective_from: 2019-01-12
owner: owner
status: draft
lakehouse_target: /Volumes/trattoria_landing/manual/files/documents/menu/lunch/
---

# Veckans rätter / Piatti della settimana — vecka {{iso_week}}

One or two weekly dishes on top of the standard lunch menu (`lunch-menu.md`). Published every Monday (the day off) as a PDF.
Same lunch price rules: salad, focaccia, water and coffee included.

| ID | Rätt (it) | Beskrivning (sv) | Pris SEK | Allergener |
|---|---|---|---|---|
| LW-{{year}}W{{week}}-1 | {{piatto della settimana}} | {{pasta eller risotto}} | 145 | {{…}} |
| LW-{{year}}W{{week}}-2 | {{secondo della settimana}} | {{kött, fisk eller vegetariskt}} | 145 | {{…}} |

The second dish is optional (some weeks only one special).

## Exempel — vecka 2, 2019
| ID | Rätt | Beskrivning | Pris | Allergener |
|---|---|---|---|---|
| LW-2019W02-1 | Gnocchi al gorgonzola | Potatisgnocchi, gorgonzolasås, valnötter | 145 | 1, 3, 7, 8 |
| LW-2019W02-2 | Polpette al sugo | Köttbullar i tomatsås, potatismos | 145 | 1, 3, 7 |

`TODO(owner): who chooses the weekly dishes: you or the head chef?`
