# Fix the bug in `apply_percentage`

**Repository:** `shop` (snapshot `a4de32c2`)  
**Task type:** bug injection

## Background

`apply_percentage` in `shop/pricing.py` contains a bug: it no longer behaves as documented. Find and fix it without changing the public interface.

## Interface (must be kept)

```python
def apply_percentage(amount_cents: int, percent: float) -> int
```

## Requirements

1. Return the amount reduced by percent (0-100), with the discount rounded half up to whole cents.
2. Raise `ValueError` for invalid input, as described above.

## Observed failures

These visible tests currently fail:

- `test_percentage_boundaries_are_valid` - assert None == 0
- `test_percentage_rounds_half_up` - assert None == 2
- `test_percentage_zero_and_full` - assert None == 1000

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
