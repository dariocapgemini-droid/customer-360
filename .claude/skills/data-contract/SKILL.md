---
name: data-contract
description: Scaffold or update a data contract for a Trattoria Vasastan dataset (a table of a data product in trattoria_data_products). Use when a dataset gets consumers or when the owner asks for a contract.
---

# Scaffold a data contract

1. Read `contracts/CLAUDE.md` and `contracts/_template.yaml`.
2. Verify the current contract standard version (ODCS) in its docs before writing; note it in `docs/platform-notes.md`.
3. Identify the dataset: UC name, producer (generator/pipeline), consumers, grain, primary key.
4. Ask the owner (business view): who uses this data, what freshness they expect, what would make it "wrong".
5. Create `contracts/<domain>/<dataset>.yaml` from the template: schema, quality rules, SLA, owner, classification (PII?).
6. Where possible, mirror quality rules as pipeline expectations and add a test that the contract file parses.
