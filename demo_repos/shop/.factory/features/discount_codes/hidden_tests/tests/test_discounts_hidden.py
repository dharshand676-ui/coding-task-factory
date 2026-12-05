from datetime import date

import pytest

from shop.discounts import DiscountCode, DiscountError, DiscountRegistry

TODAY = date(2026, 1, 15)


def make(*codes):
    reg = DiscountRegistry()
    for c in codes:
        reg.register(c)
    return reg


def test_fixed_discount_never_goes_below_zero():
    reg = make(DiscountCode("BIG", fixed_cents=5000))
    assert reg.apply("BIG", 1200, TODAY) == 0


def test_percentage_discount_rounds_half_up():
    reg = make(DiscountCode("HALF", percent=50))
    assert reg.apply("HALF", 5, TODAY) == 2


def test_expired_code_is_rejected():
    reg = make(DiscountCode("OLD", percent=10, expires_on=date(2026, 1, 14)))
    with pytest.raises(DiscountError):
        reg.apply("OLD", 1000, TODAY)


def test_code_is_valid_on_its_expiry_date():
    reg = make(DiscountCode("LAST", percent=10, expires_on=TODAY))
    assert reg.apply("LAST", 1000, TODAY) == 900


def test_minimum_subtotal_is_enforced_inclusively():
    reg = make(DiscountCode("MIN", percent=10, min_subtotal_cents=1000))
    with pytest.raises(DiscountError):
        reg.apply("MIN", 999, TODAY)
    assert reg.apply("MIN", 1000, TODAY) == 900


def test_max_uses_limit_is_enforced():
    reg = make(DiscountCode("TWICE", percent=10, max_uses=2))
    reg.apply("TWICE", 1000, TODAY)
    reg.apply("TWICE", 1000, TODAY)
    with pytest.raises(DiscountError):
        reg.apply("TWICE", 1000, TODAY)
    assert reg.uses("TWICE") == 2


def test_failed_apply_does_not_count_as_a_use():
    reg = make(DiscountCode("MIN", percent=10, min_subtotal_cents=1000))
    with pytest.raises(DiscountError):
        reg.apply("MIN", 10, TODAY)
    assert reg.uses("MIN") == 0


def test_unknown_code_has_zero_uses():
    assert make().uses("whatever") == 0


def test_duplicate_code_is_rejected_case_insensitively():
    reg = make(DiscountCode("dup", percent=10))
    with pytest.raises(ValueError):
        reg.register(DiscountCode("DUP", fixed_cents=100))


def test_code_must_define_exactly_one_kind_of_discount():
    reg = DiscountRegistry()
    with pytest.raises(ValueError):
        reg.register(DiscountCode("NONE"))
    with pytest.raises(ValueError):
        reg.register(DiscountCode("BOTH", percent=10, fixed_cents=100))


def test_empty_code_is_rejected():
    with pytest.raises(ValueError):
        DiscountRegistry().register(DiscountCode("   ", percent=10))


def test_percent_above_100_is_rejected():
    with pytest.raises(ValueError):
        DiscountRegistry().register(DiscountCode("TOOMUCH", percent=101))


def test_full_percent_is_allowed():
    reg = make(DiscountCode("FREE", percent=100))
    assert reg.apply("FREE", 700, TODAY) == 0
