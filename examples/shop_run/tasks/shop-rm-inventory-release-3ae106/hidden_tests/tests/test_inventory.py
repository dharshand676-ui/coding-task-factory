import pytest

from shop.inventory import Inventory, OutOfStock


def make():
    inv = Inventory()
    inv.add_stock("a", 10)
    return inv


def test_add_stock_accumulates():
    inv = make()
    inv.add_stock("a", 5)
    assert inv.available("a") == 15


def test_add_stock_rejects_non_positive():
    inv = Inventory()
    with pytest.raises(ValueError):
        inv.add_stock("a", 0)
    with pytest.raises(ValueError):
        inv.add_stock("a", -3)


def test_available_unknown_sku_is_zero():
    assert Inventory().available("zzz") == 0


def test_reserve_reduces_available():
    inv = make()
    inv.reserve("a", 4)
    assert inv.available("a") == 6


def test_reserve_exact_stock_is_allowed():
    inv = make()
    inv.reserve("a", 10)
    assert inv.available("a") == 0


def test_reserve_more_than_available_raises_out_of_stock():
    inv = make()
    inv.reserve("a", 8)
    with pytest.raises(OutOfStock):
        inv.reserve("a", 3)
    assert inv.available("a") == 2


def test_reserve_rejects_non_positive():
    inv = make()
    with pytest.raises(ValueError):
        inv.reserve("a", 0)


def test_release_restores_availability():
    inv = make()
    inv.reserve("a", 6)
    inv.release("a", 2)
    assert inv.available("a") == 6


def test_release_all_reserved_is_allowed():
    inv = make()
    inv.reserve("a", 3)
    inv.release("a", 3)
    assert inv.available("a") == 10


def test_release_more_than_reserved_rejected():
    inv = make()
    inv.reserve("a", 3)
    with pytest.raises(ValueError):
        inv.release("a", 4)


def test_release_rejects_non_positive():
    inv = make()
    inv.reserve("a", 3)
    with pytest.raises(ValueError):
        inv.release("a", 0)


def test_low_stock_sorted_and_inclusive():
    inv = Inventory()
    inv.add_stock("z", 5)
    inv.add_stock("b", 2)
    inv.add_stock("m", 6)
    assert inv.low_stock() == ["b", "z"]


def test_low_stock_accounts_for_reservations():
    inv = Inventory()
    inv.add_stock("a", 10)
    inv.reserve("a", 6)
    assert inv.low_stock() == ["a"]
    assert inv.low_stock(threshold=3) == []
