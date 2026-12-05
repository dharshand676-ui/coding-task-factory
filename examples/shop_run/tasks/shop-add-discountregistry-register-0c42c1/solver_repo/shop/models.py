from dataclasses import dataclass, field


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    price_cents: int
    weight_kg: float = 0.5


@dataclass
class CartItem:
    product: Product
    quantity: int = 1


@dataclass
class Cart:
    items: list = field(default_factory=list)

    def add(self, product, quantity=1):
        """Add quantity units of product; merge with an existing line for the same SKU."""
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        for item in self.items:
            if item.product.sku == product.sku:
                item.quantity += quantity
                return
        self.items.append(CartItem(product, quantity))

    def remove(self, sku):
        """Remove the line with the given SKU and return True if a line was removed."""
        before = len(self.items)
        self.items = [i for i in self.items if i.product.sku != sku]
        return len(self.items) != before

    def total_quantity(self):
        """Return the total number of units across all cart lines."""
        return sum(i.quantity for i in self.items)

    def subtotal_cents(self):
        """Return the sum of price times quantity over all lines, in cents."""
        return sum(i.product.price_cents * i.quantity for i in self.items)
