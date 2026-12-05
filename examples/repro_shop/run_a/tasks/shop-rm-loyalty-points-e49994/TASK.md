# Implement `loyalty_points`

**Repository:** `shop` (snapshot `a4de32c2`)  
**Task type:** feature removal

## Background

The body of `loyalty_points` in `shop/pricing.py` has been removed and replaced with a `NotImplementedError` stub. Re-implement it so that it behaves as documented.

## Interface (must be kept)

```python
def loyalty_points(total_cents: int, tier: str) -> int
```

## Requirements

1. Return loyalty points earned: one point per whole currency unit spent, multiplied by 1 for bronze, 2 for silver and 3 for gold.
2. Raise `ValueError` for invalid input, as described above.

## Behaviours covered by the visible tests

- Loyalty tier multipliers
- Loyalty unknown tier rejected

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
