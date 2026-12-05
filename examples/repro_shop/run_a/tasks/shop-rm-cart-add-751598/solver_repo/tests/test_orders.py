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


