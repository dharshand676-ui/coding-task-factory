from shop.models import Cart, Product
from shop.orders import order_summary

LIGHT = Product("l", "Light", 1000, weight_kg=0.5)
HEAVY = Product("h", "Heavy", 1000, weight_kg=3.0)


def test_empty_cart_costs_nothing():
    assert order_summary(Cart()) == {"subtotal": 0, "tax": 0, "shipping": 0, "total": 0}


def test_small_order_pays_shipping():
    cart = Cart()
    cart.add(LIGHT, 2)
    s = order_summary(cart)
    assert s == {"subtotal": 2000, "tax": 0, "shipping": 500, "total": 2500}


def test_order_above_threshold_ships_free():
    cart = Cart()
    cart.add(LIGHT, 5)
    s = order_summary(cart)
    assert s["shipping"] == 0
    assert s["total"] == 5000


def test_express_never_free():
    cart = Cart()
    cart.add(LIGHT, 5)
    s = order_summary(cart, express=True)
    assert s["shipping"] == 1800  # 2.5kg -> 900 doubled


def test_tax_applied_on_subtotal_only():
    cart = Cart()
    cart.add(LIGHT, 5)
    s = order_summary(cart, tax_rate=0.1)
    assert s["tax"] == 500
    assert s["total"] == 5500


def test_total_is_sum_of_parts():
    cart = Cart()
    cart.add(HEAVY, 1)
    s = order_summary(cart, tax_rate=0.2)
    assert s["total"] == s["subtotal"] + s["tax"] + s["shipping"]
    assert s["shipping"] == 900
