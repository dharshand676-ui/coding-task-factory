# Implement `word_frequencies`

**Repository:** `textkit` (snapshot `e3c5f530`)  
**Task type:** feature removal

## Background

The body of `word_frequencies` in `textkit/strings.py` has been removed and replaced with a `NotImplementedError` stub. Re-implement it so that it behaves as documented.

## Interface (must be kept)

```python
def word_frequencies(text: str) -> dict
```

## Requirements

1. Count lowercase words (letters and apostrophes only) and return a dict from word to count.

## Behaviours covered by the visible tests

- Word frequencies counts case insensitively
- Word frequencies empty

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
