# Implement `luhn_check`

**Repository:** `shop` (snapshot `a4de32c2`)  
**Task type:** feature removal

## Background

The body of `luhn_check` in `shop/validation.py` has been removed and replaced with a `NotImplementedError` stub. Re-implement it so that it behaves as documented.

## Interface (must be kept)

```python
def luhn_check(number: str) -> bool
```

## Requirements

1. Return True if a card number passes the Luhn checksum; spaces are ignored and non-digits are invalid.

## Behaviours covered by the visible tests

- Luhn two digit edge
- Luhn valid numbers

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
