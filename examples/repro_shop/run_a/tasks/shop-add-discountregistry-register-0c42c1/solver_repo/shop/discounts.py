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


class DiscountRegistry:
    def __init__(self):
        self._codes = {}
        self._uses = {}

    def register(self, discount):
        """Register a discount code (see the task requirements)."""
        raise NotImplementedError("TODO: implement DiscountRegistry.register")

    def apply(self, code, subtotal_cents, today):
        """Apply a code to a subtotal and return the new subtotal in cents."""
        raise NotImplementedError("TODO: implement DiscountRegistry.apply")

    def uses(self, code):
        """Return how many times a code has been successfully applied."""
        raise NotImplementedError("TODO: implement DiscountRegistry.uses")
