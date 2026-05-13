"""Simulated test payment gateway (no external PSP)."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class ParsedCard:
    digits: str
    pan_masked: str
    pan_last_four: str
    pan_bin: str | None


def normalize_card_number(raw: str) -> str:
    return re.sub(r"\D", "", raw or "")


def luhn_ok(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if len(digits) < 12:
        return False
    checksum = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0


def parse_and_mask_pan(digits: str) -> ParsedCard:
    if len(digits) < 12 or len(digits) > 19:
        raise ValueError("Card number must be between 12 and 19 digits")
    last4 = digits[-4:]
    bin6 = digits[:6] if len(digits) >= 6 else None
    inner = max(0, len(digits) - 8)
    masked = f"{digits[:4]}{'*' * inner}{digits[-4:]}"
    return ParsedCard(digits=digits, pan_masked=masked, pan_last_four=last4, pan_bin=bin6)


# Stripe-style test decline PAN (normalized, no spaces).
DECLINE_TEST_PANS: frozenset[str] = frozenset(
    {
        "4000000000000002",
        "4000000000000341",
    }
)


def simulate_gateway_decision(digits: str) -> tuple[bool, str | None]:
    if digits in DECLINE_TEST_PANS:
        return False, "card_declined (test simulator)"
    if not luhn_ok(digits):
        return False, "invalid_card_number"
    return True, None
