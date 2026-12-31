# Glossary

## Restaurant
| Term | Meaning |
|---|---|
| Cover | One guest served. "900 covers/week" = 900 guests. |
| Service | One meal period: lunch or dinner. |
| Table turn | How many times a seat is used in a service (covers ÷ seats). |
| Average spend / ticket average | Net sales ÷ covers. |
| Z-report (dagsrapport) | End-of-day POS report with totals per VAT rate and payment method. X-report = intermediate. |
| Kassaregister / kontrollenhet | Certified till + control unit required by Skatteverket for cash-handling businesses in Sweden. |
| Food cost % | Cost of ingredients used ÷ food sales. |
| Prime cost | Food + beverage + labour cost. |
| No-show | Booked guest who doesn't come and doesn't cancel. |
| Mise en place | Prep before service. |
| Coperto | Italian cover charge (bread/service) — not common in Sweden. |
| Dagens lunch | Swedish weekday lunch offer, fixed price incl. salad/bread/coffee. |
| Arbetsgivaravgift | Swedish employer social contributions (~31.42% of gross wages). |
| Moms | Swedish VAT: 12% food & non-alcoholic drinks, 25% alcohol. |
| Swish | Swedish mobile payment. |

## Data & Databricks
| Term | Meaning |
|---|---|
| Lakehouse | Data lake storage + warehouse features (tables, ACID, SQL). |
| Unity Catalog (UC) | Governance layer: `catalog.schema.object`, permissions, lineage. |
| Volume | UC object for files (non-tabular): CSV, JSON, PDF… |
| Medallion (bronze/silver/gold) | Common layer naming; **not used here**. Rough mapping: landing ≈ pre-bronze, sources ≈ bronze, data products ≈ silver/gold. |
| Core data product | Built from one source application, close to its table, lightly enriched. |
| Composite data product | Built only from other data products (core or composite). |
| Auto Loader | Incremental file ingestion from cloud storage/Volumes. |
| Lakeflow Declarative Pipelines | Declarative ETL with expectations (formerly DLT). |
| Declarative Automation Bundles | IaC for Databricks jobs/pipelines (formerly Databricks Asset Bundles, DABs); `databricks.yml`. |
| Genie | Natural-language Q&A over tables. |
| Unity Ontology | Semantic layer for business concepts (formerly Genie Ontology). |
| Agent Bricks | Databricks framework for building agents (e.g. Knowledge Assistant). |
| Unity Gateway | Governed gateway to AI models/tools; usable from terminal (e.g. `ug claude`). |
| Data product | A dataset (or set) with an owner, consumers, docs and guarantees. |
| Data contract | Machine-readable agreement on schema, quality and SLA of a dataset (e.g. ODCS). |
| ADR | Architecture Decision Record. |
| Simulated clock | The restaurant's own calendar (starts 2019-01-12). Business dates use it; load timestamps use the real clock. |
| Scenario | An owner-controlled event on the simulated clock (e.g. lockdown); off by default. |
| Split bill | One bill paid in several parts (several guests or methods): 1-4 `receipt_payment` rows per receipt. |
| Tip pool (dricksfördelning) | Card tips shared by all staff by hours worked, paid out monthly. |
| Edible yield | Share of a purchased ingredient that ends up usable after trimming (e.g. vegetables 88%). |
| Theoretical food cost | Cost from recipes × items sold; compared with the actual cost from purchases and stock counts. |
| Delivery note (följesedel) | List that comes with a delivery; checked against the order before the invoice is paid. |
| ISO week (veckonummer) | Swedish week numbering: weeks start on Monday, week 1 holds the first Thursday of the year; 2019-01-12 is in week 2 |
| Shift plan (schema) / actual shifts | The owner's plan of who works which service, published two weeks ahead / what really happened (sick, replacement, overtime), ADR-0012 |
