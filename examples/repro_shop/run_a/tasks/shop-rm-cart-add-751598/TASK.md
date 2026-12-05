# Implement `Cart.add`

**Repository:** `shop` (snapshot `a4de32c2`)  
**Task type:** feature removal

## Background

The body of `Cart.add` in `shop/models.py` has been removed and replaced with a `NotImplementedError` stub. Re-implement it so that it behaves as documented.

## Interface (must be kept)

```python
def add(self, product, quantity=1)
```

## Requirements

1. Add quantity units of product; merge with an existing line for the same SKU.
2. Raise `ValueError` for invalid input, as described above.

## Behaviours covered by the visible tests

- Cart add keeps distinct skus separate
- Cart add merges same sku
- Cart remove missing line returns false
- Cart subtotal cents
- Cart total quantity
- Small order pays shipping

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
