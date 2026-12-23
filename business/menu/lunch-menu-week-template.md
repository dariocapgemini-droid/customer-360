---
doc_type: template
title: Dagens lunch — veckomeny (mall)
language: sv+it
version: 0.1
effective_from: 2019-01-12
owner: owner
status: draft
lakehouse_target: /Volumes/trattoria_landing/manual/files/documents/menu/lunch/
---

# Lunch vecka {{iso_week}} — Trattoria Vasastan

**Tisdag–fredag 11:00–14:30** · Inkl. sallad, focaccia, vatten och kaffe.
Helger: à la carte från kl. 12:00.

| ID | Rätt (it) | Beskrivning (sv) | Pris SEK | Allergener |
|---|---|---|---|---|
| L-{{week}}-1 | Pasta del giorno | {{veckans pasta}} | 155 | {{…}} |
| L-{{week}}-2 | Secondo del giorno | {{veckans kött/fisk}} | 175 | {{…}} |
| L-{{week}}-3 | Piatto vegetariano | {{veckans vegetariska}} | 155 | {{…}} |

Lunchkort: var 10:e lunch bjuder vi på. `TODO(owner): stamp card yes/no? (useful later for Customer 360)`

## Exempel — vecka 2, 2019
| ID | Rätt | Beskrivning | Pris | Allergener |
|---|---|---|---|---|
| L-2019W02-1 | Penne all'arrabbiata | Penne, stark tomatsås, vitlök, persilja | 155 | 1 |
| L-2019W02-2 | Polpette al sugo | Köttbullar i tomatsås, potatismos | 175 | 1, 3, 7 |
| L-2019W02-3 | Gnocchi al gorgonzola | Potatisgnocchi, gorgonzolasås, valnötter | 155 | 1, 3, 7, 8 |

Notes for generators: lunch item IDs are `L-<ISO year>W<week>-<n>`; the lunch menu is published every Monday (closed day) as a PDF.
`TODO(owner): who writes the weekly lunch — you or the chef?`
