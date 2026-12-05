import math


def apply_percentage(amount_cents: int, percent: float) -> int:
    """Return the amount reduced by percent (0-100), with the discount rounded half up to whole cents."""
    if percent < 0 or percent > 100:
        raise ValueError("percent must be between 0 and 100")
    discount = amount_cents * percent / 100
    return amount_cents - int(discount + 0.5)


def calculate_tax(amount_cents: int, rate: float, inclusive: bool = False) -> int:
    """Return the tax in cents for an amount. If inclusive, the amount already contains tax and the tax part is extracted; otherwise tax is added on top. Rounded half up."""
    if rate < 0:
        raise ValueError("rate must not be negative")
    if inclusive:
        net = amount_cents / (1 + rate)
        return amount_cents - int(net + 0.5)
    return int(amount_cents * rate + 0.5)


def shipping_cost(weight_kg: float, express: bool = False) -> int:
    """Return the shipping cost in cents: up to 1kg costs 500, up to 5kg costs 900, heavier parcels cost 900 plus 150 per started kg above 5. Express shipping doubles the price."""
    if weight_kg <= 0:
        raise ValueError("weight must be positive")
    if weight_kg <= 1:
        cost = 500
    elif weight_kg <= 5:
        cost = 900
    else:
        extra_kg = math.ceil(weight_kg - 5)
        cost = 900 + 150 * extra_kg
    if express:
        cost *= 2
    return cost


def bulk_discount(quantity: int, unit_price_cents: int) -> int:
    """Return the total price for quantity units, giving 10% off for 10 or more units and 20% off for 50 or more."""
    if quantity < 1:
        raise ValueError("quantity must be at least 1")
    total = quantity * unit_price_cents
    if quantity >= 50:
        return apply_percentage(total, 20)
    if quantity >= 10:
        return apply_percentage(total, 10)
    return total


def loyalty_points(total_cents: int, tier: str) -> int:
    """Return loyalty points earned: one point per whole currency unit spent, multiplied by 1 for bronze, 2 for silver and 3 for gold."""
    multipliers = {"bronze": 1, "silver": 2, "gold": 3}
    if tier not in multipliers:
        raise ValueError("unknown tier")
    return (total_cents // 100) * multipliers[tier]


def is_free_shipping(subtotal_cents: int, threshold_cents: int = 5000) -> bool:
    """Return True when the subtotal reaches the free shipping threshold."""
    return subtotal_cents >= threshold_cents


def format_price(cents: int, currency: str = "USD") -> str:
    """Format cents as a price string such as $19.99, using a minus sign for negative values."""
    symbol = {"USD": "$", "EUR": "€", "GBP": "£"}.get(currency, currency + " ")
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{symbol}{cents // 100}.{cents % 100:02d}"
