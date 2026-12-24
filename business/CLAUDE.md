# business/ — rules for business context documents

These documents describe the fictional restaurant **and** become unstructured data for the lakehouse (ADR-0002).
Use the `/business-doc` skill to create or change one.

## Rules
- **Co-authored with the owner.** Claude drafts; every unconfirmed assumption is marked `TODO(owner): <question>`.
  Never set `status: confirmed` unless the owner explicitly says so.
- **Fictional only.** Invented people, companies, org numbers (`559999-xxxx` style), phone numbers (`08-123 45 xx`), emails (`@example.se`), addresses.
- **Language mix (realistic):** menu = Italian names + Swedish + English descriptions; staff handbook & policies = Swedish;
  supplier docs = Swedish (Italian importer partly Italian). Front-matter keys and file names in English.
- **Prices** in SEK incl. VAT (as on a Swedish menu). VAT: 12% food/non-alcoholic, 25% alcohol.
- **Allergens** use the EU 14 list; codes in the `menu/dinner-menu.md` legend. Menus carry a Diet column: VG vegan, V vegetarian, LF lactose-free.
- Stable IDs (`item_id`, `supplier_id`, `staff_id`) — generators will join on them. Never reuse an ID for something else; retire it.
- New version of a document (e.g. spring menu) = bump `version`, set `effective_from`, keep history in git.

## Front-matter (required)
```yaml
---
doc_type: menu | profile | supplier_register | staff_roster | handbook | policy | template
title: <human title>
language: it+sv+en | sv | en | it
version: 0.1
effective_from: YYYY-MM-DD
owner: owner            # the restaurant owner (user)
status: draft | confirmed
lakehouse_target: /Volumes/trattoria_landing/manual/files/documents/<subfolder>/
---
```
