"""Currency rounding and billable schedule amounts."""

from decimal import ROUND_HALF_UP, Decimal

from ..misc import SUB_ANA_TITLE


def Currency(x, places=2):
    """Round half up, with fractional places specifying a rounding interval."""
    if int(places) == places:
        return Decimal(x).quantize(Decimal(str(Decimal(10) ** (-places))), rounding=ROUND_HALF_UP)
    precision = int(places)
    base = int((places - int(places)) * 10)
    mod_x = Decimal(base / (10**precision)) * Decimal(x * (10**precision) / base).quantize(
        Decimal("1."), rounding=ROUND_HALF_UP
    )
    return Decimal(mod_x).quantize(Decimal(str(Decimal(10) ** (-precision))), rounding=ROUND_HALF_UP)


def is_billable_category(category):
    """Only the reserved dependency category is excluded from the estimate."""
    return category != SUB_ANA_TITLE


def schedule_amount(rate, quantity, unit):
    """Price one schedule row from its stored rate. Headings have no amount."""
    if not unit:
        return None
    return Currency((rate or 0) * (quantity or 0))
