# Implement `truncate_words`

**Repository:** `textkit` (snapshot `e3c5f530`)  
**Task type:** feature removal

## Background

The body of `truncate_words` in `textkit/strings.py` has been removed and replaced with a `NotImplementedError` stub. Re-implement it so that it behaves as documented.

## Interface (must be kept)

```python
def truncate_words(text: str, max_words: int, suffix: str='...') -> str
```

## Requirements

1. Keep at most max_words words, collapsing whitespace, and append the suffix only when words were dropped.
2. Raise `ValueError` for invalid input, as described above.

## Behaviours covered by the visible tests

- Truncate words appends suffix
- Truncate words collapses whitespace
- Truncate words zero words

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
