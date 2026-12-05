# Implement `calculate_tax`

**Repository:** `shop` (snapshot `a4de32c2`)  
**Task type:** feature removal

## Background

The body of `calculate_tax` in `shop/pricing.py` has been removed and replaced with a `NotImplementedError` stub. Re-implement it so that it behaves as documented.

## Interface (must be kept)

```python
def calculate_tax(amount_cents: int, rate: float, inclusive: bool=False) -> int
```

## Requirements

1. Return the tax in cents for an amount.
2. If inclusive, the amount already contains tax and the tax part is extracted; otherwise tax is added on top.
3. Rounded half up.
4. Raise `ValueError` for invalid input, as described above.

## Behaviours covered by the visible tests

- Express never free
- Small order pays shipping
- Tax applied on subtotal only
- Tax inclusive extracts tax
- Tax negative rate rejected
- Total is sum of parts

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
