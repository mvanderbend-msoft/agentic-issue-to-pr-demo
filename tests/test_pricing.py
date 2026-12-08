import pytest

from src.pricing import add_vat, apply_discount, bulk_discount, format_eur, shipping, subtotal


def test_subtotal():
    assert subtotal([(2.5, 2), (1.0, 3)]) == 8.0


def test_subtotal_empty():
    assert subtotal([]) == 0


def test_apply_discount():
    assert apply_discount(100, 15) == 85.0


def test_apply_discount_rejects_invalid_percent():
    with pytest.raises(ValueError):
        apply_discount(100, 120)


def test_shipping_below_threshold():
    assert shipping(49.99) == 4.95


def test_shipping_at_threshold_is_free():
    assert shipping(50) == 0


def test_shipping_above_threshold_is_free():
    assert shipping(75) == 0


def test_shipping_zero_subtotal():
    assert shipping(0) == 4.95


def test_shipping_rejects_negative_subtotal():
    with pytest.raises(ValueError):
        shipping(-1)


def test_add_vat_default_rate():
    assert add_vat(100) == 121.0


def test_add_vat_custom_rate():
    assert add_vat(100, 10) == 110.0


def test_add_vat_rounds_to_two_decimals():
    assert add_vat(19.99) == 24.19


def test_add_vat_rejects_negative_amount():
    with pytest.raises(ValueError):
        add_vat(-1)


def test_add_vat_rejects_rate_below_zero():
    with pytest.raises(ValueError):
        add_vat(100, -1)


def test_add_vat_rejects_rate_above_hundred():
    with pytest.raises(ValueError):
        add_vat(100, 101)


def test_bulk_discount_below_ten():
    assert bulk_discount(9) == 0


def test_bulk_discount_at_ten():
    assert bulk_discount(10) == 5


def test_bulk_discount_between_ten_and_fifty():
    assert bulk_discount(49) == 5


def test_bulk_discount_at_fifty():
    assert bulk_discount(50) == 10


def test_bulk_discount_above_fifty():
    assert bulk_discount(100) == 10


def test_bulk_discount_zero():
    assert bulk_discount(0) == 0


def test_bulk_discount_rejects_negative_quantity():
    with pytest.raises(ValueError):
        bulk_discount(-1)


def test_format_eur_basic():
    assert format_eur(1234.5) == "EUR 1,234.50"


def test_format_eur_negative():
    assert format_eur(-5) == "EUR -5.00"


def test_format_eur_zero():
    assert format_eur(0) == "EUR 0.00"


def test_format_eur_rounds_to_two_decimals():
    assert format_eur(19.999) == "EUR 20.00"


def test_format_eur_large_number():
    assert format_eur(1234567.891) == "EUR 1,234,567.89"
