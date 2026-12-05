class OutOfStock(Exception):
    """Raised when a reservation exceeds the available stock."""

class Inventory:

    def __init__(self):
        self._stock = {}
        self._reserved = {}

    def add_stock(self, sku, qty):
        """Increase the stock of a SKU by qty units; qty must be positive."""
        if qty <= 0:
            raise ValueError('qty must be positive')
        self._stock[sku] = self._stock.get(sku, 0) + qty

    def available(self, sku):
        """Return stock minus reserved units for a SKU (0 for unknown SKUs)."""
        return self._stock.get(sku, 0) - self._reserved.get(sku, 0)

    def reserve(self, sku, qty):
        """Reserve qty units of a SKU, raising OutOfStock when not enough units are available."""
        if qty <= 0:
            raise ValueError('qty must be positive')
        if qty > self.available(sku):
            raise OutOfStock(sku)
        self._reserved[sku] = self._reserved.get(sku, 0) + qty

    def release(self, sku, qty):
        """Release previously reserved units; releasing more than reserved raises ValueError."""
        if not qty <= 0:
            raise ValueError('qty must be positive')
        if qty > self._reserved.get(sku, 0):
            raise ValueError('cannot release more than reserved')
        self._reserved[sku] -= qty

    def low_stock(self, threshold=5):
        """Return the sorted SKUs whose available units are at or below the threshold."""
        return sorted((sku for sku in self._stock if self.available(sku) <= threshold))
