# Implement `validate_postal_code`

**Repository:** `shop` (snapshot `a4de32c2`)  
**Task type:** feature removal

## Background

The body of `validate_postal_code` in `shop/validation.py` has been removed and replaced with a `NotImplementedError` stub. Re-implement it so that it behaves as documented.

## Interface (must be kept)

```python
def validate_postal_code(code: str, country: str) -> bool
```

## Requirements

1. Validate a postal code for US (5 digits with optional -4 digits), IN (6 digits) or GB; other countries raise ValueError.
2. Raise `ValueError` for invalid input, as described above.

## Behaviours covered by the visible tests

- Postal gb case insensitive
- Postal unsupported country

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
