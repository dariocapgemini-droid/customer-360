---
doc_type: supplier_register
title: Leverantörsregister
language: sv
version: 0.1
effective_from: 2019-01-12
owner: owner
status: draft
lakehouse_target: /Volumes/trattoria_landing/manual/files/documents/suppliers/
---

# Leverantörsregister — Trattoria Vasastan

Alla företag är fiktiva. `TODO(owner): bekräfta leverantörer, leveransdagar och betalningsvillkor.`

| ID | Leverantör | Kategori | Org.nr (fiktivt) | Leveransdagar | Minsta order | Betalningsvillkor | Fakturaformat | Kontakt |
|---|---|---|---|---|---|---|---|---|
| SUP01 | NordGross Restaurangservice AB | Grossist: torrvaror, mejeri, kött, rengöring | 559999-1001 | tis, tor, lör | 2 000 SEK | 30 dagar | e-faktura (PDF-kopia) | order@nordgross.example.se |
| SUP02 | Sapori d'Italia Import AB | Italienska specialvaror: ost, chark, olivolja, mjöl 00, vin | 559999-1002 | tis, fre | 3 500 SEK | 30 dagar | PDF (sv/it) | ordini@saporiditalia.example.se |
| SUP03 | Roslagens Grönt HB | Frukt & grönt, örter | 969999-1003 | tis–lör | 800 SEK | 15 dagar | PDF | info@roslagensgront.example.se |
| SUP04 | Stockholms Fiskhall AB | Fisk & skaldjur | 559999-1004 | tis, tor, fre | 1 000 SEK | 15 dagar | PDF | bestallning@sthlmfiskhall.example.se |
| SUP05 | Vasa Surdegsbageri AB | Bröd (surdeg), focacciabas | 559999-1005 | dagligen tis–sön | — | 30 dagar, månadsfaktura | PDF | hej@vasasurdeg.example.se |
| SUP06 | Dryckeslagret Norden AB | Öl, läsk, mineralvatten, sprit (partihandel) | 559999-1006 | tor | 1 500 SEK | 30 dagar | e-faktura | kundtjanst@dryckeslagret.example.se |

## Typiska artiklar (för framtida fakturagenerator)
| Leverantör | Artikel | Enhet | Ca pris exkl. moms |
|---|---|---|---|
| SUP02 | Mjöl tipo 00, 25 kg | säck | 395 |
| SUP02 | Parmigiano Reggiano 24 mån | kg | 265 |
| SUP02 | Pecorino Romano DOP | kg | 220 |
| SUP02 | Guanciale | kg | 245 |
| SUP02 | Extra vergine olivolja 5 l | dunk | 495 |
| SUP01 | Ägg, frigående, 180 st | kartong | 540 |
| SUP01 | Grädde 36%, 1 l | st | 42 |
| SUP01 | Nötfärs 10%, 1 kg | kg | 105 |
| SUP01 | Kalvlägg | kg | 189 |
| SUP03 | Tomater, kvist | kg | 38 |
| SUP03 | Basilika | kruka | 22 |
| SUP04 | Havsabborre (branzino), hel | kg | 215 |
| SUP04 | Vongole | kg | 165 |
| SUP05 | Surdegsbröd | st | 42 |

Notes: Italian importer invoices may contain Italian product names; units vary (kg, st, kartong, säck) — deliberate realism for Phase 2.
