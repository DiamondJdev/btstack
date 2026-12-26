from shop.money import split


def refund_lines(order, amount):
    """Return (sku, cents) for each item of a refund."""
    return list(zip(order["items"], split(amount, len(order["items"]))))
