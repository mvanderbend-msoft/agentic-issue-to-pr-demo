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
    """Flat shipping fee: 4.95 below 50, free (0) from 50 onward."""
    if subtotal < 0:
        raise ValueError("subtotal must not be negative")
    return 0 if subtotal >= 50 else 4.95


def bulk_discount(quantity):
    """Return the discount percent for buying `quantity` items.

    0% below 10 items, 5% from 10 items, 10% from 50 items.
    """
    if quantity < 0:
        raise ValueError("quantity must not be negative")
    if quantity >= 50:
        return 10
    if quantity >= 10:
        return 5
    return 0


def format_eur(amount):
    """Format `amount` as a euro string, e.g. 'EUR 1,234.50'.

    Always shows 2 decimals and a comma thousands separator.
    Negative amounts are formatted like 'EUR -5.00'.
    """
    return f"EUR {amount:,.2f}"


def add_vat(amount, rate=21):
    """Return `amount` including VAT at `rate` percent, rounded to 2 decimals."""
    if amount < 0:
        raise ValueError("amount must not be negative")
    if not 0 <= rate <= 100:
        raise ValueError("rate must be between 0 and 100")
    return round(amount * (1 + rate / 100), 2)
