# Fix the bug in `bulk_discount`

**Repository:** `shop` (snapshot `a4de32c2`)  
**Task type:** bug injection

## Background

`bulk_discount` in `shop/pricing.py` contains a bug: it no longer behaves as documented. Find and fix it without changing the public interface.

## Interface (must be kept)

```python
def bulk_discount(quantity: int, unit_price_cents: int) -> int
```

## Requirements

1. Return the total price for quantity units, giving 10% off for 10 or more units and 20% off for 50 or more.
2. Raise `ValueError` for invalid input, as described above.

## Observed failures

These visible tests currently fail:

- `test_bulk_ten_percent_tier` - ValueError: quantity must be at least 1
- `test_bulk_twenty_percent_tier` - ValueError: quantity must be at least 1

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
