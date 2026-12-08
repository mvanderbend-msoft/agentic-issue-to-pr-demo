"""Tiny pricing module used to demo agentic auto-review and auto-merge."""


def subtotal(items):
    """Sum of price * quantity for a list of (price, quantity) tuples."""
    return sum(price * quantity for price, quantity in items)


def apply_discount(amount, percent):
    """Apply a percentage discount (0-100) to an amount."""
    if not 0 <= percent <= 100:
        raise ValueError("percent must be between 0 and 100")
    return round(amount * (1 - percent / 100), 2)


def shipping(subtotal):
    """Return the shipping cost for a given subtotal.

    Costs 4.95 when the subtotal is below 50, and is free (0) from 50 up.
    """
    if subtotal < 0:
        raise ValueError("subtotal must not be negative")
    return 0 if subtotal >= 50 else 4.95
