# Implement `rolling_window`

**Repository:** `textkit` (snapshot `e3c5f530`)  
**Task type:** feature removal

## Background

The body of `rolling_window` in `textkit/sequences.py` has been removed and replaced with a `NotImplementedError` stub. Re-implement it so that it behaves as documented.

## Interface (must be kept)

```python
def rolling_window(seq, size)
```

## Requirements

1. Return all consecutive windows of the given size as lists; size must be positive and larger sequences than size yield nothing.
2. Raise `ValueError` for invalid input, as described above.

## Behaviours covered by the visible tests

- Rolling window basic
- Rolling window too short yields nothing

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
