# Fix the bug in `Inventory.release`

**Repository:** `shop` (snapshot `a4de32c2`)  
**Task type:** bug injection

## Background

`Inventory.release` in `shop/inventory.py` contains a bug: it no longer behaves as documented. Find and fix it without changing the public interface.

## Interface (must be kept)

```python
def release(self, sku, qty)
```

## Requirements

1. Release previously reserved units; releasing more than reserved raises ValueError.
2. Raise `ValueError` for invalid input, as described above.

## Observed failures

These visible tests currently fail:

- `test_release_all_reserved_is_allowed` - ValueError: qty must be positive
- `test_release_rejects_non_positive` - Failed: DID NOT RAISE ValueError

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
