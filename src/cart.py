"""Shopping cart module combining the pricing helpers into checkout totals."""

from decimal import Decimal

from src.pricing import subtotal as _subtotal

_CENT = Decimal("0.01")
_SHIPPING_FEE = Decimal("4.95")
_SHIPPING_THRESHOLD = Decimal("50.00")
_VAT_RATE = Decimal("0.21")

_COUPONS = {"SAVE10", "FIVEOFF"}


class Cart:
    """A simple shopping cart supporting coupons, shipping and VAT."""

    def __init__(self):
        self._lines = {}  # sku -> [price, quantity]
        self._coupon = None

    def add(self, sku: str, price: float, quantity: int = 1):
        """Add an item to the cart, merging quantity if the SKU already exists."""
        if not sku:
            raise ValueError("sku must not be empty")
        if price < 0:
            raise ValueError("price must not be negative")
        if quantity < 1:
            raise ValueError("quantity must be at least 1")

        if sku in self._lines:
            existing_price, existing_quantity = self._lines[sku]
            if existing_price != price:
                raise ValueError(
                    f"price mismatch for existing line {sku!r}: "
                    f"expected {existing_price}, got {price}"
                )
            self._lines[sku] = [existing_price, existing_quantity + quantity]
        else:
            self._lines[sku] = [price, quantity]

    def remove(self, sku: str, quantity: int | None = None):
        """Remove a whole line, or lower its quantity, raising on unknown SKU."""
        if sku not in self._lines:
            raise KeyError(sku)

        if quantity is None:
            del self._lines[sku]
            return

        if quantity < 1:
            raise ValueError("quantity must be at least 1")

        price, existing_quantity = self._lines[sku]
        new_quantity = existing_quantity - quantity
        if new_quantity <= 0:
            del self._lines[sku]
        else:
            self._lines[sku] = [price, new_quantity]

    def apply_coupon(self, code: str):
        """Apply a coupon code, replacing any previously applied coupon."""
        normalized = code.upper()
        if normalized not in _COUPONS:
            raise ValueError(f"unknown coupon code: {code!r}")
        self._coupon = normalized

    def _items(self):
        return [(price, quantity) for price, quantity in self._lines.values()]

    def totals(self):
        """Return a dict with subtotal, discount, shipping, vat and total."""
        subtotal = Decimal(
            str(
                _subtotal(
                    (Decimal(str(price)), quantity)
                    for price, quantity in self._items()
                )
            )
        ).quantize(_CENT)

        if self._coupon == "SAVE10":
            discount = (subtotal * Decimal("0.10")).quantize(_CENT)
        elif self._coupon == "FIVEOFF":
            discount = min(Decimal("5.00"), subtotal)
        else:
            discount = Decimal("0.00")

        net = subtotal - discount
        if not self._lines:
            shipping = Decimal("0.00")
        else:
            shipping = (
                _SHIPPING_FEE
                if net < _SHIPPING_THRESHOLD
                else Decimal("0.00")
            )
        taxable = net + shipping
        vat = (taxable * _VAT_RATE).quantize(_CENT)
        total = net + shipping + vat

        return {
            "subtotal": float(subtotal),
            "discount": float(discount),
            "shipping": float(shipping),
            "vat": float(vat),
            "total": float(total),
        }
