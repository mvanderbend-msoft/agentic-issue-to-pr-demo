import pytest

from src.pricing import apply_discount, shipping, subtotal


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
