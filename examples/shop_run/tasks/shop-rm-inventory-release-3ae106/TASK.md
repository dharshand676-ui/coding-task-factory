# Implement `Inventory.release`

**Repository:** `shop` (snapshot `a4de32c2`)  
**Task type:** feature removal

## Background

The body of `Inventory.release` in `shop/inventory.py` has been removed and replaced with a `NotImplementedError` stub. Re-implement it so that it behaves as documented.

## Interface (must be kept)

```python
def release(self, sku, qty)
```

## Requirements

1. Release previously reserved units; releasing more than reserved raises ValueError.
2. Raise `ValueError` for invalid input, as described above.

## Behaviours covered by the visible tests

- Release all reserved is allowed
- Release rejects non positive

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
