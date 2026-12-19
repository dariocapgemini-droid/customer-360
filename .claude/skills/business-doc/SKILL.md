---
name: business-doc
description: Co-author a Trattoria Vasastan business document (menu, profile, supplier register, staff roster, handbook, policy, invoice, email...). Use when creating or updating anything under business/.
---

# Co-author a business document

Business docs are both **context for us** and future **unstructured data** for the lakehouse. The owner decides the content; Claude proposes and drafts.

1. Read `business/CLAUDE.md` (rules, front-matter, language mix) and `business/README.md` (index).
2. **Explain what this document is for** in a real restaurant and which data it will feed later
   (e.g. menu → `menu_item` dimension, allergen Q&A for an agent). Keep it to a few lines.
3. **Interview the owner** with AskUserQuestion: 2–4 questions on the decisions that matter most. Offer a recommended default.
4. **Draft** using the owner's answers. Anything not decided → realistic default marked `TODO(owner): <question>`.
5. Add/refresh the YAML front-matter (`status: draft` unless the owner explicitly confirms).
6. Update the status table in `business/README.md`.
7. List the open `TODO(owner)` items back to the owner at the end.
