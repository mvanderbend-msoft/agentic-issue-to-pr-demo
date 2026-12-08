import pytest

from src.cart import Cart


def test_add_single_item():
    cart = Cart()
    cart.add("SKU1", 10.0, 2)
    totals = cart.totals()
    assert totals["subtotal"] == 20.0


def test_add_merges_existing_sku():
    cart = Cart()
    cart.add("SKU1", 10.0, 1)
    cart.add("SKU1", 10.0, 2)
    totals = cart.totals()
    assert totals["subtotal"] == 30.0


def test_add_default_quantity_is_one():
    cart = Cart()
    cart.add("SKU1", 10.0)
    assert cart.totals()["subtotal"] == 10.0


def test_add_price_mismatch_raises():
    cart = Cart()
    cart.add("SKU1", 10.0, 1)
    with pytest.raises(ValueError):
        cart.add("SKU1", 12.0, 1)


def test_add_rejects_empty_sku():
    cart = Cart()
    with pytest.raises(ValueError):
        cart.add("", 10.0, 1)


def test_add_rejects_negative_price():
    cart = Cart()
    with pytest.raises(ValueError):
        cart.add("SKU1", -1.0, 1)


def test_add_rejects_quantity_below_one():
    cart = Cart()
    with pytest.raises(ValueError):
        cart.add("SKU1", 10.0, 0)


def test_remove_whole_line():
    cart = Cart()
    cart.add("SKU1", 10.0, 2)
    cart.remove("SKU1")
    assert cart.totals()["subtotal"] == 0


def test_remove_lowers_quantity():
    cart = Cart()
    cart.add("SKU1", 10.0, 3)
    cart.remove("SKU1", 1)
    assert cart.totals()["subtotal"] == 20.0


def test_remove_quantity_reaching_zero_removes_line():
    cart = Cart()
    cart.add("SKU1", 10.0, 2)
    cart.remove("SKU1", 2)
    assert cart.totals()["subtotal"] == 0


def test_remove_quantity_exceeding_available_removes_line():
    cart = Cart()
    cart.add("SKU1", 10.0, 2)
    cart.remove("SKU1", 10)
    assert cart.totals()["subtotal"] == 0


def test_remove_unknown_sku_raises_keyerror():
    cart = Cart()
    with pytest.raises(KeyError):
        cart.remove("UNKNOWN")


def test_remove_rejects_quantity_below_one():
    cart = Cart()
    cart.add("SKU1", 10.0, 2)
    with pytest.raises(ValueError):
        cart.remove("SKU1", 0)


def test_apply_coupon_save10():
    cart = Cart()
    cart.add("SKU1", 100.0, 1)
    cart.apply_coupon("SAVE10")
    totals = cart.totals()
    assert totals["discount"] == 10.0


def test_apply_coupon_fiveoff():
    cart = Cart()
    cart.add("SKU1", 100.0, 1)
    cart.apply_coupon("FIVEOFF")
    totals = cart.totals()
    assert totals["discount"] == 5.0


def test_apply_coupon_is_case_insensitive():
    cart = Cart()
    cart.add("SKU1", 100.0, 1)
    cart.apply_coupon("save10")
    totals = cart.totals()
    assert totals["discount"] == 10.0


def test_apply_coupon_replaces_previous():
    cart = Cart()
    cart.add("SKU1", 100.0, 1)
    cart.apply_coupon("SAVE10")
    cart.apply_coupon("FIVEOFF")
    totals = cart.totals()
    assert totals["discount"] == 5.0


def test_apply_unknown_coupon_raises():
    cart = Cart()
    with pytest.raises(ValueError):
        cart.apply_coupon("NOTREAL")


def test_fiveoff_discount_capped_on_small_cart():
    cart = Cart()
    cart.add("SKU1", 2.0, 1)
    cart.apply_coupon("FIVEOFF")
    totals = cart.totals()
    assert totals["discount"] == 2.0
    assert totals["discount"] <= totals["subtotal"]


def test_shipping_below_threshold():
    cart = Cart()
    cart.add("SKU1", 49.99, 1)
    assert cart.totals()["shipping"] == 4.95


def test_shipping_exactly_at_threshold_is_free():
    cart = Cart()
    cart.add("SKU1", 50.0, 1)
    assert cart.totals()["shipping"] == 0


def test_shipping_is_free_at_multiline_threshold_with_float_prices():
    cart = Cart()
    cart.add("SKU1", 16.15, 3)
    cart.add("SKU2", 1.55, 1)
    totals = cart.totals()
    assert totals["subtotal"] == 50.0
    assert totals["shipping"] == 0


def test_shipping_above_threshold_is_free():
    cart = Cart()
    cart.add("SKU1", 75.0, 1)
    assert cart.totals()["shipping"] == 0


def test_empty_cart_has_all_zero_totals():
    cart = Cart()
    totals = cart.totals()
    assert totals == {
        "subtotal": 0,
        "discount": 0,
        "shipping": 0,
        "vat": 0,
        "total": 0,
    }


def test_totals_rounding_with_fractional_prices():
    cart = Cart()
    cart.add("SKU1", 19.99, 3)
    totals = cart.totals()
    subtotal = round(19.99 * 3, 2)
    assert totals["subtotal"] == subtotal
    net = subtotal
    shipping = 4.95 if net < 50 else 0
    vat = round((net + shipping) * 0.21, 2)
    assert totals["shipping"] == shipping
    assert totals["vat"] == vat
    assert totals["total"] == round(net + shipping + vat, 2)


def test_totals_with_coupon_and_shipping_combination():
    cart = Cart()
    cart.add("SKU1", 30.0, 1)
    cart.apply_coupon("SAVE10")
    totals = cart.totals()
    # subtotal 30, discount 3, net 27 -> below 50, shipping 4.95
    assert totals["subtotal"] == 30.0
    assert totals["discount"] == 3.0
    assert totals["shipping"] == 4.95
    assert totals["vat"] == round((27 + 4.95) * 0.21, 2)
    assert totals["total"] == round(27 + 4.95 + totals["vat"], 2)


def test_totals_with_coupon_reconcile_rounded_components():
    cart = Cart()
    cart.add("SKU1", 10.04)
    cart.apply_coupon("SAVE10")
    totals = cart.totals()
    assert totals == {
        "subtotal": 10.04,
        "discount": 1.00,
        "shipping": 4.95,
        "vat": 2.94,
        "total": 16.93,
    }
    assert totals["total"] == sum(
        totals[key] for key in ("subtotal", "shipping", "vat")
    ) - totals["discount"]
