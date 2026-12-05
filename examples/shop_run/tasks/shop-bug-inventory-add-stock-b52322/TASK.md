# Fix the bug in `Inventory.add_stock`

**Repository:** `shop` (snapshot `a4de32c2`)  
**Task type:** bug injection

## Background

`Inventory.add_stock` in `shop/inventory.py` contains a bug: it no longer behaves as documented. Find and fix it without changing the public interface.

## Interface (must be kept)

```python
def add_stock(self, sku, qty)
```

## Requirements

1. Increase the stock of a SKU by qty units; qty must be positive.
2. Raise `ValueError` for invalid input, as described above.

## Observed failures

These visible tests currently fail:

- `test_low_stock_sorted_and_inclusive` - AssertionError: assert ['b'] == ['b', 'z']
- `test_release_all_reserved_is_allowed` - AssertionError: assert 11 == 10
- `test_release_restores_availability` - AssertionError: assert 7 == 6
- `test_reserve_reduces_available` - AssertionError: assert 7 == 6

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
