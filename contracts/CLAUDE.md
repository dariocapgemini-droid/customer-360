# contracts/ — data contracts

- One YAML per **data product** (schema in `trattoria_data_products`): `contracts/<data_product>/<table>.yaml`, created with the `/data-contract` skill from `_template.yaml`.
- Template follows the Open Data Contract Standard (ODCS) shape. **Verify the current ODCS version** before the first real contract (Phase 6) and update `apiVersion`.
- Contracts describe the **promise to consumers**: schema, quality rules, freshness, owner, PII classification.
- Mark PII (guest names, phones, emails — even fake ones) with `classification: pii`.
- Every contract must parse (tests will check this).
