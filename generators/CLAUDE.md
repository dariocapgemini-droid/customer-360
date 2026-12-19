# generators/ — rules

- Plain Python package (runs locally and as a Databricks Job task). No Spark dependency in core generation.
- **Deterministic:** seeded RNG derived from `(sim_date, service)` so reruns produce identical files (idempotent).
- Read business facts (menu items, prices, staff, suppliers) from `business/` and `data/manual/`, never hard-code them.
- Output file names: `<source>/<sim_date>_<service>_<entity>.<ext>`; never overwrite a different service's file.
- Respect: Monday closed, VAT 12%/25%, SEK rounding to whole kronor on receipts, fictional PII only.
- Every rule that can be subtly wrong (calendar, money, VAT) gets a pytest.
