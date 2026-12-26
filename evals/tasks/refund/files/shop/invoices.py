from shop.money import fmt


def installments(total, months):
    """Monthly amounts for a payment plan, in cents."""
    monthly = round(total / months)
    return [monthly for _ in range(months)]


def describe(total, months):
    return ", ".join(fmt(c) for c in installments(total, months))
