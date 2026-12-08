"""Shopping cart module combining the pricing helpers into checkout totals."""

from src.pricing import subtotal as _subtotal

_SHIPPING_FEE = 4.95
_SHIPPING_THRESHOLD = 50
_VAT_RATE = 21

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
        subtotal = _subtotal(self._items())

        if self._coupon == "SAVE10":
            discount = subtotal * 0.10
        elif self._coupon == "FIVEOFF":
            discount = min(5.00, subtotal)
        else:
            discount = 0.0

        net = subtotal - discount
        if not self._lines:
            shipping = 0.0
        else:
            shipping = _SHIPPING_FEE if net < _SHIPPING_THRESHOLD else 0.0
        taxable = net + shipping
        vat = taxable * (_VAT_RATE / 100)
        total = net + shipping + vat

        return {
            "subtotal": round(subtotal, 2),
            "discount": round(discount, 2),
            "shipping": round(shipping, 2),
            "vat": round(vat, 2),
            "total": round(total, 2),
        }
