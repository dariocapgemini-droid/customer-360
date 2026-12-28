"""The payment policy's simulation parameters must be internally consistent (ADR-0010)."""

import re
from pathlib import Path

POLICY = (
    Path(__file__).resolve().parents[1] / "business" / "policies" / "payment-and-tips-policy.md"
)


def _row(label: str) -> str:
    match = re.search(
        rf"^\| {re.escape(label)}[^|]*\| (.*) \|$", POLICY.read_text(encoding="utf-8"), re.M
    )
    assert match, label
    return match.group(1)


def test_payment_mix_adds_up_to_100_percent() -> None:
    shares = [int(n) for n in re.findall(r"(\d+)%", _row("Payment mix"))]
    assert len(shares) == 3 and sum(shares) == 100


def test_split_bill_distribution_adds_up_to_100_percent() -> None:
    parts = [int(n) for n in re.findall(r"parts? (\d+)%", _row("Bills paid in several parts"))]
    assert len(parts) == 3 and sum(parts) == 100


def test_policy_never_stores_full_card_numbers() -> None:
    text = POLICY.read_text(encoding="utf-8")
    assert "never store full card numbers" in text and "aldrig fullständiga kortnummer" in text
