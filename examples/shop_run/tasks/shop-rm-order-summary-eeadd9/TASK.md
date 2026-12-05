# Implement `order_summary`

**Repository:** `shop` (snapshot `a4de32c2`)  
**Task type:** feature removal

## Background

The body of `order_summary` in `shop/orders.py` has been removed and replaced with a `NotImplementedError` stub. Re-implement it so that it behaves as documented.

## Interface (must be kept)

```python
def order_summary(cart, tax_rate=0.0, express=False)
```

## Requirements

1. Return a dict with subtotal, tax, shipping and total (all cents) for a cart; an empty cart costs nothing and standard shipping is free above the free shipping threshold.

## Behaviours covered by the visible tests

- Express never free
- Small order pays shipping
- Tax applied on subtotal only

Additional hidden tests exercise edge cases of the requirements above.

## Rules

- Do not modify existing tests; hidden tests are restored before grading.
- Use only the Python standard library and modules already in the repository.
- All previously passing tests must keep passing.
