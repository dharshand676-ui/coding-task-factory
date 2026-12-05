import pytest

from shop.models import Cart, Product

APPLE = Product("apple", "Apple", 100)
PEAR = Product("pear", "Pear", 250, weight_kg=1.0)


def test_cart_add_merges_same_sku():
    cart = Cart()
    cart.add(APPLE, 2)
    cart.add(APPLE, 3)
    assert len(cart.items) == 1
    assert cart.items[0].quantity == 5


def test_cart_add_keeps_distinct_skus_separate():
    cart = Cart()
    cart.add(APPLE)
    cart.add(PEAR)
    assert [i.product.sku for i in cart.items] == ["apple", "pear"]


def test_cart_add_rejects_non_positive_quantity():
    cart = Cart()
    with pytest.raises(ValueError):
        cart.add(APPLE, 0)
    with pytest.raises(ValueError):
        cart.add(APPLE, -1)
    assert cart.items == []


def test_cart_remove_existing_line():
    cart = Cart()
    cart.add(APPLE)
    cart.add(PEAR)
    assert cart.remove("apple") is True
    assert [i.product.sku for i in cart.items] == ["pear"]


def test_cart_remove_missing_line_returns_false():
    cart = Cart()
    cart.add(APPLE)
    assert cart.remove("kiwi") is False
    assert len(cart.items) == 1


def test_cart_total_quantity():
    cart = Cart()
    assert cart.total_quantity() == 0
    cart.add(APPLE, 2)
    cart.add(PEAR, 3)
    assert cart.total_quantity() == 5


def test_cart_subtotal_cents():
    cart = Cart()
    assert cart.subtotal_cents() == 0
    cart.add(APPLE, 2)
    cart.add(PEAR, 3)
    assert cart.subtotal_cents() == 2 * 100 + 3 * 250
