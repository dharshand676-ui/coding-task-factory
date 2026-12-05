# Implement `snake_to_camel`

**Repository:** `textkit` (snapshot `e3c5f530`)  
**Task type:** feature removal

## Background

The body of `snake_to_camel` in `textkit/strings.py` has been removed and replaced with a `NotImplementedError` stub. Re-implement it so that it behaves as documented.

## Interface (must be kept)

```python
def snake_to_camel(name: str, upper_first: bool=False) -> str
```

## Requirements

1. Convert snake_case to camelCase, or PascalCase when upper_first is set; empty parts are ignored.

## Behaviours covered by the visible tests

- Snake to camel ignores empty parts
- Snake to camel normalizes case

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
