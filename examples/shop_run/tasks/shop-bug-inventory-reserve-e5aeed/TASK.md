# Fix the bug in `Inventory.reserve`

**Repository:** `shop` (snapshot `a4de32c2`)  
**Task type:** bug injection

## Background

`Inventory.reserve` in `shop/inventory.py` contains a bug: it no longer behaves as documented. Find and fix it without changing the public interface.

## Interface (must be kept)

```python
def reserve(self, sku, qty)
```

## Requirements

1. Reserve qty units of a SKU, raising OutOfStock when not enough units are available.
2. Raise `OutOfStock` for invalid input, as described above.
3. Raise `ValueError` for invalid input, as described above.

## Observed failures

These visible tests currently fail:

- `test_reserve_rejects_non_positive` - Failed: DID NOT RAISE ValueError

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
