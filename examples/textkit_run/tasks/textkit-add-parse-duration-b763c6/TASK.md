# Add human-readable duration parsing and formatting

**Repository:** `textkit` (snapshot `e3c5f530`)  
**Task type:** feature addition

## Background

Add a `textkit/durations.py` module with `parse_duration` (text such as `1h30m` to seconds) and `format_duration` (seconds back to compact text).

## Interface (must be kept)

```python
def parse_duration(text: str) -> int
def format_duration(seconds: int) -> str
```

## Requirements

1. `parse_duration(text)` supports the units `d` (86400 s), `h` (3600 s), `m` (60 s) and `s` (1 s), in any order, case-insensitive, with optional whitespace between parts, e.g. `1h 30m` is 5400.
2. `parse_duration` raises `ValueError` for an empty or blank string, for text that is not made only of number+unit parts (including a bare number), and for a unit that appears more than once.
3. `format_duration(seconds)` returns the compact form using the largest units first, such as `1h30m` or `2d4s`, omitting zero-valued units.
4. `format_duration(0)` returns `0s` and a negative number of seconds raises `ValueError`.

## Behaviours covered by the visible tests

- Format combined units
- Parse combined units
- Parse simple units

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
