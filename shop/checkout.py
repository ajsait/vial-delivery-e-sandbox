PRICES = {"mug": 1200, "tee": 2500, "poster": 1000}
SHIPPING_CENTS = 495
FREE_SHIPPING_FROM = 5000
BUNDLE_SKUS = ("mug", "tee")
BUNDLE_DISCOUNT_CENTS = 300


def checkout(cart):
    """Price a cart of (sku, quantity) pairs. Returns amounts in cents."""
    quantities = {}
    for sku, qty in cart:
        quantities[sku] = quantities.get(sku, 0) + qty
    items = sum(PRICES[sku] * qty for sku, qty in quantities.items())
    shipping = 0 if items > FREE_SHIPPING_FROM else SHIPPING_CENTS
    has_bundle = all(quantities.get(sku, 0) >= 1 for sku in BUNDLE_SKUS)
    discount = BUNDLE_DISCOUNT_CENTS if has_bundle else 0
    return {
        "items": items,
        "shipping": shipping,
        "discount": discount,
        "total": items + shipping - discount,
    }
