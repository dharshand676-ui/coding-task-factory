from datetime import date

import pytest

from shop.discounts import DiscountCode, DiscountError, DiscountRegistry

TODAY = date(2026, 1, 15)


def make(*codes):
    reg = DiscountRegistry()
    for c in codes:
        reg.register(c)
    return reg


def test_percentage_code_reduces_subtotal():
    reg = make(DiscountCode("SAVE10", percent=10))
    assert reg.apply("SAVE10", 2000, TODAY) == 1800


def test_fixed_code_subtracts_amount():
    reg = make(DiscountCode("FIVE", fixed_cents=500))
    assert reg.apply("FIVE", 2000, TODAY) == 1500


def test_codes_are_case_insensitive_and_trimmed():
    reg = make(DiscountCode("Save10", percent=10))
    assert reg.apply("  save10 ", 1000, TODAY) == 900


def test_unknown_code_raises_discount_error():
    with pytest.raises(DiscountError):
        make().apply("NOPE", 1000, TODAY)


def test_successful_apply_counts_a_use():
    reg = make(DiscountCode("A", percent=5))
    reg.apply("A", 1000, TODAY)
    assert reg.uses("A") == 1
