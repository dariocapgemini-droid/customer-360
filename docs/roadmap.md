# Roadmap (living document)

Duration ≈ 1 year. Phases 0–6 on **Databricks Free Edition**; 7–8 on the owner's **Azure Databricks** (budget ≈500 SEK/month).
Each phase pairs a **business story beat** (what happens in the restaurant) with **tech learning goals**.
Update status, dates and the decision log as we go. Use `/new-phase` to start or close a phase.

| # | Phase | Business story | Tech learning goals | Platform | Status |
|---|---|---|---|---|---|
| — | Setup | Owner writes down the concept, menu, suppliers, staff | Repo, CLAUDE.md, skills, ADRs, business context docs | local | **in progress** |
| 0 | Excel → first catalog | Restaurant opens; POS, booking tool and the owner's Excel | UC catalog/schemas/volumes, first tables, Declarative Automation Bundle, scheduled Job, living simulation (4 runs/day) | Free | planned |
| 1 | Sources & core data products | Owner wants reliable daily numbers (Z-report vs bookings) | Landing → sources → core data products, Auto Loader, Lakeflow declarative pipelines, expectations | Free | planned |
| 2 | Unstructured files | Invoices (PDF), menus, emails, reviews pile up | Volumes, document parsing (`ai_parse_document` etc.), text in tables | Free | planned |
| 3 | Ask the data | "How did last week go?" without SQL | Genie spaces, Unity Ontology (ex Genie Ontology), metric views | Free | planned |
| 4 | Agents | Assistant for allergen questions, supplier issues, review replies | Agent Bricks / agent frameworks (check Free Edition limits), evaluation | Free* | planned |
| 5 | Customer 360 | Know the regulars: loyalty, preferences, no-shows | Identity resolution across POS/booking/reviews, Databricks Customer 360 | Free* | planned |
| 6 | Data products & growth | Second site + jarred sauce deli line (retail/CPG) | Data products, data contracts, multi-site modelling, product/SKU data | Free | planned |
| 7 | Knowledge graphs | Supplier ↔ ingredient ↔ dish ↔ guest relations | Neo4j + Databricks, graph modelling | Azure | planned |
| 8 | Extensions | Supply chain (deli line distribution), then telco lens | Cross-industry modelling, reuse of data products | Azure | planned |

\* Feature availability on Free Edition to be verified — see [platform-notes.md](platform-notes.md).

Cross-cutting, all phases: Unity Gateway (`ug claude`) in the terminal/VS Code when available, bundles for everything deployable, AI-assisted SDLC practices ([sdlc.md](sdlc.md)).

## Phase 0 — detail (next)
**Goal:** a "living" restaurant. The simulation runs in compressed time and lands source-system exports in Unity Catalog.
- Simulated time: 1 real day = 2 restaurant days. Job runs 4×/day (Europe/Stockholm):
  06:00 Day A lunch · 12:00 Day A dinner · 18:00 Day B lunch · 00:00 Day B dinner. Mondays are skipped (closed).
- The simulated calendar starts on **Saturday 2019-01-12** (ADR-0007) and is kept in `state.json` (volume `trattoria_ops.simulator.state`), with the speed as a setting, so runs advance correctly and idempotently.
- **Built (calendar):** `bundle/src/tick.py` advances the calendar (first service Saturday 2019-01-12 lunch, Monday skipped, `speed` setting with carry-over, stops when it catches up with the real date, state written last), tested in `tests/test_sim_clock.py`. Opening days: holidays from `opening_exception.csv` (closed/dinner-only, moved day off) and weekly plans by ISO week number in `weekly_opening/`. The job is still paused.
- **Built (shifts, ADR-0012):** `bundle/src/shifts.py` plans each ISO week from the opening days and `staffing_requirement.csv`, publishes it two weeks ahead (`shift_plan/`), and writes worked shifts per service (`shift_actual/`: sickness, replacements, overtime).
- Each run produces that service's exports: POS receipts, reservations/no-shows, staff shifts, a few reviews.
- The owner's hand-kept files (staff list, shift plan) live in `data/manual/` and are uploaded to the Volume.
- Deployed with a Declarative Automation Bundle; the job starts **paused**.

**Later, not now:** owner reminders on the simulated clock (first: terrace permit, 2019-04-01); owner-controlled scenarios.

**Before building:** walk through [data-discovery.md](data-discovery.md) and the `TODO(owner)` items in `business/` with the owner.

**Definition of done:** bundle validates and deploys; job run advances the calendar; files land in the Volume; first tables queryable; tests green.

## Decision log
| Date | Decision | Ref |
|---|---|---|
| 2026-12-19 | Business baseline confirmed (40 seats, Tue–Sun, ~12 staff, ~900 covers/wk, just opening) | CLAUDE.md |
| 2026-12-19 | Simulate source-system exports as files, not direct table writes | [ADR-0001](adr/0001-simulate-source-system-exports.md) |
| 2026-12-19 | Business docs: Markdown source of truth → rendered PDF/DOCX later | [ADR-0002](adr/0002-markdown-source-for-business-docs.md) |
| 2026-12-19 | Simulation scheduled as a Databricks Job deployed via bundle | [ADR-0003](adr/0003-databricks-job-via-bundle-for-simulation.md) |
| 2026-12-19 | Naming convention (snake_case, `<domain>_<purpose>_<action>`) | [ADR-0004](adr/0004-naming-convention.md) |
| 2026-12-19 | Unity Catalog assets created by the bundle (fallback: one catalog, prefixed schemas) | [ADR-0005](adr/0005-unity-catalog-assets-via-bundle.md) |
| 2026-12-19 | Four catalogs (landing, sources, dataproducts, ops) instead of medallion schemas; core/composite data products | [ADR-0006](adr/0006-catalog-structure.md) |
| 2026-12-23 | Simulated clock: opening 2019-01-12, 2 sim days per real day, business time vs load time, scenarios off by default | [ADR-0007](adr/0007-simulated-clock.md) |
| 2026-12-24 | Deploy job uploads business documents and owner files to the manual landing volume (overwrite) | [ADR-0008](adr/0008-upload-owner-files-on-deploy.md) |
| 2026-12-28 | Payments and tips modelled as one-to-many payments per receipt | [ADR-0010](adr/0010-payments-and-tips-model.md) |
| 2026-12-28 | Food cost computed from recipe lines and ingredient prices; waste log + monthly stocktake | [ADR-0011](adr/0011-recipes-and-ingredient-model.md) |
| 2026-12-28 | Shifts: weekly plan published two weeks ahead + actual shifts per service (plan vs actual) | [ADR-0012](adr/0012-shift-plan-and-actual-shifts.md) |
