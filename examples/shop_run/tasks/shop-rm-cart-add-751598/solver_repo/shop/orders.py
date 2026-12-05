from shop.pricing import calculate_tax, is_free_shipping, shipping_cost


def order_summary(cart, tax_rate=0.0, express=False):
    """Return a dict with subtotal, tax, shipping and total (all cents) for a cart; an empty cart costs nothing and standard shipping is free above the free shipping threshold."""
    if not cart.items:
        return {"subtotal": 0, "tax": 0, "shipping": 0, "total": 0}
    subtotal = cart.subtotal_cents()
    weight = sum(i.product.weight_kg * i.quantity for i in cart.items)
    if is_free_shipping(subtotal) and not express:
        shipping = 0
    else:
        shipping = shipping_cost(weight, express)
    tax = calculate_tax(subtotal, tax_rate)
    return {"subtotal": subtotal, "tax": tax, "shipping": shipping, "total": subtotal + tax + shipping}
