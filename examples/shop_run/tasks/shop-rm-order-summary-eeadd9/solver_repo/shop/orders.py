from shop.pricing import calculate_tax, is_free_shipping, shipping_cost


def order_summary(cart, tax_rate=0.0, express=False):
    """Return a dict with subtotal, tax, shipping and total (all cents) for a cart; an empty cart costs nothing and standard shipping is free above the free shipping threshold."""
    raise NotImplementedError("TODO: implement order_summary")
