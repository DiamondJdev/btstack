from shop.money import split


def seller_payouts(sellers, pot):
    """Share the pot between sellers. Returns {seller: cents}."""
    return dict(zip(sellers, split(pot, len(sellers))))
