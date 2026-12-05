# Implement `Cart.remove`

**Repository:** `shop` (snapshot `a4de32c2`)  
**Task type:** feature removal

## Background

The body of `Cart.remove` in `shop/models.py` has been removed and replaced with a `NotImplementedError` stub. Re-implement it so that it behaves as documented.

## Interface (must be kept)

```python
def remove(self, sku)
```

## Requirements

1. Remove the line with the given SKU and return True if a line was removed.

## Behaviours covered by the visible tests

- Cart remove existing line

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
