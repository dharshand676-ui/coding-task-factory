from dataclasses import dataclass
from datetime import date
from typing import Optional

from shop.pricing import apply_percentage


class DiscountError(Exception):
    """Raised when a discount code cannot be applied."""


@dataclass(frozen=True)
class DiscountCode:
    code: str
    percent: float = 0.0
    fixed_cents: int = 0
    min_subtotal_cents: int = 0
    max_uses: Optional[int] = None
    expires_on: Optional[date] = None


def _normalize(code):
    return code.strip().upper()


class DiscountRegistry:
    def __init__(self):
        self._codes = {}
        self._uses = {}

    def register(self, discount):
        """Register a discount code (see the task requirements)."""
        key = _normalize(discount.code)
        if not key:
            raise ValueError("code must not be empty")
        has_percent = discount.percent > 0
        has_fixed = discount.fixed_cents > 0
        if has_percent == has_fixed:
            raise ValueError("exactly one of percent or fixed_cents is required")
        if discount.percent > 100:
            raise ValueError("percent must not exceed 100")
        if key in self._codes:
            raise ValueError("duplicate code")
        self._codes[key] = discount
        self._uses[key] = 0

    def apply(self, code, subtotal_cents, today):
        """Apply a code to a subtotal and return the new subtotal in cents."""
        key = _normalize(code)
        discount = self._codes.get(key)
        if discount is None:
            raise DiscountError("unknown discount code")
        if discount.expires_on is not None and today > discount.expires_on:
            raise DiscountError("discount code expired")
        if subtotal_cents < discount.min_subtotal_cents:
            raise DiscountError("minimum subtotal not met")
        if discount.max_uses is not None and self._uses[key] >= discount.max_uses:
            raise DiscountError("usage limit reached")
        if discount.percent > 0:
            result = apply_percentage(subtotal_cents, discount.percent)
        else:
            result = subtotal_cents - discount.fixed_cents
        self._uses[key] += 1
        return max(result, 0)

    def uses(self, code):
        """Return how many times a code has been successfully applied."""
        return self._uses.get(_normalize(code), 0)
