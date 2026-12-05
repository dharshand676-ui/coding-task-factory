# Add discount codes to the shop

**Repository:** `shop` (snapshot `a4de32c2`)  
**Task type:** feature addition

## Background

The shop needs promotional discount codes. Add a `shop/discounts.py` module with a `DiscountRegistry` that stores codes and applies them to a cart subtotal. The `DiscountCode` dataclass and `DiscountError` exception already exist in the module; implement the `DiscountRegistry` methods.

## Interface (must be kept)

```python
class DiscountRegistry:
    def register(self, discount: DiscountCode) -> None
    def apply(self, code: str, subtotal_cents: int, today: datetime.date) -> int
    def uses(self, code: str) -> int
```

## Requirements

1. Codes are case-insensitive and surrounding whitespace is ignored, both when registering and when applying.
2. `register(discount)` must raise `ValueError` for an empty code, for a duplicate code, for a code that defines both or neither of `percent` and `fixed_cents`, and for a `percent` above 100.
3. `apply(code, subtotal_cents, today)` returns the discounted subtotal in cents and never returns less than 0.
4. Percentage codes reduce the subtotal using `shop.pricing.apply_percentage`; fixed codes subtract `fixed_cents`.
5. `apply` must raise `DiscountError` for an unknown code, an expired code (a code is still valid on its `expires_on` date), a subtotal below `min_subtotal_cents`, and a code whose `max_uses` has been reached.
6. Each successful `apply` increments the usage counter reported by `uses(code)`; failed applications must not change it, and unknown codes have 0 uses.

## Behaviours covered by the visible tests

- Codes are case insensitive and trimmed
- Fixed code subtracts amount
- Percentage code reduces subtotal
- Successful apply counts a use
- Unknown code raises discount error

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
