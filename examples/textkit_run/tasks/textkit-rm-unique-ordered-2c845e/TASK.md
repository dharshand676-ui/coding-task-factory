# Implement `unique_ordered`

**Repository:** `textkit` (snapshot `e3c5f530`)  
**Task type:** feature removal

## Background

The body of `unique_ordered` in `textkit/sequences.py` has been removed and replaced with a `NotImplementedError` stub. Re-implement it so that it behaves as documented.

## Interface (must be kept)

```python
def unique_ordered(items)
```

## Requirements

1. Return the items with duplicates removed, keeping the first occurrence order.

## Behaviours covered by the visible tests

- Unique ordered strings

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
