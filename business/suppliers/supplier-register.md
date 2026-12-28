---
doc_type: supplier_register
title: Leverantörsregister
language: sv
version: 0.2
effective_from: 2019-01-12
owner: owner
status: draft
lakehouse_target: /Volumes/trattoria_landing/manual/files/documents/suppliers/
---

# Leverantörsregister — Trattoria Vasastan

Alla företag är fiktiva. Priser är på 2019-års nivå. `TODO(owner): bekräfta leverantörer, leveransdagar och betalningsvillkor.`

| ID | Leverantör | Kategori | Org.nr (fiktivt) | Leveransdagar | Minsta order | Betalningsvillkor | Fakturaformat | Kontakt |
|---|---|---|---|---|---|---|---|---|
| SUP01 | NordGross Restaurangservice AB | Grossist: torrvaror, mejeri, kött, rengöring | 559999-1001 | tis, tor, lör | 2 000 SEK | 30 dagar | e-faktura (PDF-kopia) | order@nordgross.example.se |
| SUP02 | Sapori d'Italia Import AB | Italienska specialvaror: ost, chark, olivolja, mjöl 00, vin | 559999-1002 | tis, fre | 3 500 SEK | 30 dagar | PDF (sv/it) | ordini@saporiditalia.example.se |
| SUP03 | Roslagens Grönt HB | Frukt & grönt, örter | 969999-1003 | tis–lör | 800 SEK | 15 dagar | PDF | info@roslagensgront.example.se |
| SUP04 | Stockholms Fiskhall AB | Fisk & skaldjur | 559999-1004 | tis, tor, fre | 1 000 SEK | 15 dagar | PDF | bestallning@sthlmfiskhall.example.se |
| SUP05 | Vasa Surdegsbageri AB | Bröd (surdeg), focacciabas | 559999-1005 | dagligen tis–sön | — | 30 dagar, månadsfaktura | PDF | hej@vasasurdeg.example.se |
| SUP06 | Dryckeslagret Norden AB | Öl, läsk, mineralvatten, sprit (partihandel) | 559999-1006 | tor | 1 500 SEK | 30 dagar | e-faktura | kundtjanst@dryckeslagret.example.se |

## Prislista och recept
Artikelpriser (2019-nivå, exkl. moms) finns i `data/manual/ingredient.csv`; ingredienser per portion i `data/manual/recipe_line.csv`
(matlagningskostnad per rätt i `data/manual/menu_item_cost.csv`). Registret ovan beskriver leverantörerna, inte priserna.

## Beställning, leverans och faktura
1. **Beställning:** köket (souschef ST03, vid behov kökschef ST02) beställer mat; hovmästaren (ST08) beställer dryck. Via e-post, telefon eller leverantörens webbportal, dagen före leverans (fisk och grönt senast kl. 14:00 dagen före).
2. **Leverans:** varor kommer med **följesedel**; den som tar emot kontrollerar mot beställningen och noterar avvikelser.
3. **Faktura:** skickas av leverantören (PDF eller e-faktura) och betalas enligt betalningsvillkor; kreditnota vid avvikelser.
4. **Svinn och inventering:** svinn loggas dagligen i `data/manual/waste_log.csv`; lagerinventering sista dagen i varje månad (`stocktake_<YYYY-MM>.csv`).

## Simulation notes (not part of the document)
| Parameter | Draft value |
|---|---|
| Seasonal prices (vegetables, herbs, fish) | multiplier on the list price by month: Dec–Feb 1.15 · Mar–May 1.00 · Jun–Aug 0.85 · Sep–Nov 1.05 (sea bass and vongole ±10% on top, random) |
| Short delivery or substitution | about 5% of deliveries; a credit note follows on the invoice |
| Invoice price differs from the agreed price | about 3% of invoice lines (overcharge); the owner should catch them |
| Wholesale price changes | list prices change at most once a year, 1 January, for non-seasonal goods; `TODO(owner)` |
| Invoice language | importer invoices may use Italian product names; units vary (kg, st, kartong, säck) |
