# ADR-0010: Payments and tips are modelled as one-to-many payments per receipt

- **Status:** accepted
- **Date:** 2026-12-28
- **Deciders:** owner, Claude

## Context
The restaurant accepts card, Swish and cash. Bills are sometimes split, tips are added on the card terminal and
shared by the staff, and parties of 6+ leave a card guarantee that can be charged as a no-show fee. The first data draft
had one `payment_method` and one `tip` column on `receipt`, which cannot represent a split bill.

## Options considered
1. One payment per receipt (columns on `receipt`): simple, but wrong for split bills (about 12% of bills).
2. A separate `receipt_payment` table, one row per payment: realistic, a one-to-many relation to model and test.

## Decision
Option 2. Source entities (draft, see `docs/data-discovery.md`):
- `receipt` has no payment columns; `receipt_payment` holds `receipt_id`, `payment_no`, `method` (card/swish/cash), `amount`, `tip_amount` (card only), `paid_at`.
- `reservation_fee` holds a charged no-show fee (`reservation_id`, `charged_at`, `amount`, `reason`).
- `z_report` carries totals per method, `tips_card`, `cash_expected`, `cash_counted`, `cash_difference`.
- `tip_payout` (monthly, per staff, with hours worked) is created with payroll data (later).
- Full card numbers are never stored or generated (PCI DSS); only the method and, if needed later, a masked token.

## Consequences
- Sums must reconcile: the receipt total equals the sum of its payments (without tips); the Z-report totals equal the sum of the receipts of the day. These become data-quality expectations in Phase 1.
- Tips are not revenue and carry no VAT; the tip pool depends on shift hours (`data/manual/staff.csv`, shifts).
- The simulation parameters live in `business/policies/payment-and-tips-policy.md` (`TODO(owner)` for the tax questions).
