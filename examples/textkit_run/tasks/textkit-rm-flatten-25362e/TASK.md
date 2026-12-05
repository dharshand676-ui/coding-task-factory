# Implement `flatten`

**Repository:** `textkit` (snapshot `e3c5f530`)  
**Task type:** feature removal

## Background

The body of `flatten` in `textkit/sequences.py` has been removed and replaced with a `NotImplementedError` stub. Re-implement it so that it behaves as documented.

## Interface (must be kept)

```python
def flatten(nested, depth=1)
```

## Requirements

1. Flatten nested lists and tuples by depth levels; a negative depth flattens completely.

## Behaviours covered by the visible tests

- Flatten does not split strings
- Flatten one level by default

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
