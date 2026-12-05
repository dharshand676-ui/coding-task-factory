import pytest

from shop.pricing import (apply_percentage, bulk_discount, calculate_tax, format_price,
                          is_free_shipping, loyalty_points, shipping_cost)


def test_percentage_basic():
    assert apply_percentage(1000, 10) == 900


def test_percentage_zero_and_full():
    assert apply_percentage(1000, 0) == 1000
    assert apply_percentage(1000, 100) == 0


def test_percentage_rounds_half_up():
    assert apply_percentage(5, 50) == 2  # discount 2.5 -> 3
    assert apply_percentage(999, 10) == 899  # discount 99.9 -> 100


def test_percentage_rejects_out_of_range():
    with pytest.raises(ValueError):
        apply_percentage(100, -1)
    with pytest.raises(ValueError):
        apply_percentage(100, 101)


def test_percentage_boundaries_are_valid():
    assert apply_percentage(200, 100) == 0
    assert apply_percentage(200, 0) == 200


def test_tax_added_on_top():
    assert calculate_tax(1000, 0.2) == 200


def test_tax_rounds_half_up():
    assert calculate_tax(25, 0.1) == 3  # 2.5 -> 3


def test_tax_inclusive_extracts_tax():
    assert calculate_tax(1200, 0.2, inclusive=True) == 200


def test_tax_inclusive_rounding():
    assert calculate_tax(1000, 0.2, inclusive=True) == 167  # net 833.33 -> 833


def test_tax_zero_rate():
    assert calculate_tax(1000, 0) == 0
    assert calculate_tax(1000, 0, inclusive=True) == 0


def test_tax_negative_rate_rejected():
    with pytest.raises(ValueError):
        calculate_tax(100, -0.1)


def test_shipping_weight_tiers():
    assert shipping_cost(0.5) == 500
    assert shipping_cost(1) == 500
    assert shipping_cost(1.01) == 900
    assert shipping_cost(5) == 900


def test_shipping_heavy_parcels_pay_per_started_kg():
    assert shipping_cost(5.1) == 1050
    assert shipping_cost(6) == 1050
    assert shipping_cost(7.5) == 1350


def test_shipping_express_doubles():
    assert shipping_cost(0.5, express=True) == 1000
    assert shipping_cost(6, express=True) == 2100


def test_shipping_rejects_non_positive_weight():
    with pytest.raises(ValueError):
        shipping_cost(0)
    with pytest.raises(ValueError):
        shipping_cost(-2)


def test_bulk_no_discount_below_ten():
    assert bulk_discount(9, 100) == 900
    assert bulk_discount(1, 250) == 250


def test_bulk_ten_percent_tier():
    assert bulk_discount(10, 100) == 900
    assert bulk_discount(49, 100) == 4410


def test_bulk_twenty_percent_tier():
    assert bulk_discount(50, 100) == 4000
    assert bulk_discount(100, 100) == 8000


def test_bulk_rejects_zero_quantity():
    with pytest.raises(ValueError):
        bulk_discount(0, 100)


def test_loyalty_tier_multipliers():
    assert loyalty_points(10000, "bronze") == 100
    assert loyalty_points(10000, "silver") == 200
    assert loyalty_points(10000, "gold") == 300


def test_loyalty_uses_whole_currency_units():
    assert loyalty_points(1999, "bronze") == 19
    assert loyalty_points(99, "gold") == 0


def test_loyalty_unknown_tier_rejected():
    with pytest.raises(ValueError):
        loyalty_points(100, "platinum")


def test_free_shipping_threshold():
    assert is_free_shipping(5000) is True
    assert is_free_shipping(4999) is False
    assert is_free_shipping(10000) is True


def test_free_shipping_custom_threshold():
    assert is_free_shipping(999, threshold_cents=1000) is False
    assert is_free_shipping(1000, threshold_cents=1000) is True


def test_format_price_basic():
    assert format_price(1999) == "$19.99"
