"""Money is always whole cents."""


def split(total, parts):
    """Split total cents across parts."""
    return [round(total / parts)] * parts


def fmt(cents):
    return f"${cents // 100}.{cents % 100:02d}"
