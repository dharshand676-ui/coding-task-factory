# Implement `slugify`

**Repository:** `textkit` (snapshot `e3c5f530`)  
**Task type:** feature removal

## Background

The body of `slugify` in `textkit/strings.py` has been removed and replaced with a `NotImplementedError` stub. Re-implement it so that it behaves as documented.

## Interface (must be kept)

```python
def slugify(text: str, max_length: int=0) -> str
```

## Requirements

1. Lowercase text, replace runs of non-alphanumeric characters with a single hyphen, strip leading and trailing hyphens, and truncate to max_length (0 means unlimited) without leaving a trailing hyphen.

## Behaviours covered by the visible tests

- Slugify collapses runs and strips edges
- Slugify keeps digits
- Slugify max length no trailing hyphen
- Slugify zero means unlimited

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
