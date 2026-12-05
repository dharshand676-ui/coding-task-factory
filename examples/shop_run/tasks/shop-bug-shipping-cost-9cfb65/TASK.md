# Fix the bug in `shipping_cost`

**Repository:** `shop` (snapshot `a4de32c2`)  
**Task type:** bug injection

## Background

`shipping_cost` in `shop/pricing.py` contains a bug: it no longer behaves as documented. Find and fix it without changing the public interface.

## Interface (must be kept)

```python
def shipping_cost(weight_kg: float, express: bool=False) -> int
```

## Requirements

1. Return the shipping cost in cents: up to 1kg costs 500, up to 5kg costs 900, heavier parcels cost 900 plus 150 per started kg above 5.
2. Express shipping doubles the price.
3. Raise `ValueError` for invalid input, as described above.

## Observed failures

These visible tests currently fail:

- `test_shipping_rejects_non_positive_weight` - Failed: DID NOT RAISE ValueError

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
