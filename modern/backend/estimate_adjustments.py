"""Validate and evaluate optional project-wide estimate operations."""

import json
from dataclasses import dataclass
from decimal import Decimal, localcontext

from estimator.data.schedule import AnalysisTotals, Currency, ScheduleItemModel

from .numbers import decimal
from .validation import text

KEY = "project_estimate_adjustments"
LABELS = {"Subtotal": "Subtotal", "Weight": "Percentage addition", "Multiply": "Multiply", "Round": "Round"}
KINDS = {
    "Subtotal": ScheduleItemModel.ANA_SUM,
    "Weight": ScheduleItemModel.ANA_WEIGHT,
    "Multiply": ScheduleItemModel.ANA_TIMES,
    "Round": ScheduleItemModel.ANA_ROUND,
}


@dataclass(frozen=True)
class Adjustment:
    """An accepted operation with its calculated row amount."""

    kind: str
    description: str
    value: str
    amount: str


def validate(rows):
    """Normalize numeric input before storage or use in calculations."""
    if not isinstance(rows, list) or len(rows) > 30:
        raise ValueError("Use up to 30 estimate adjustment rows")
    result = []
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"kind", "description", "value"}:
            raise ValueError("Invalid estimate adjustment row")
        kind = row["kind"]
        if not isinstance(kind, str) or kind not in KINDS:
            raise ValueError("Unknown estimate adjustment operation")
        description = text(row["description"]).strip()
        value = ""
        if kind != "Subtotal":
            number = decimal(text(row["value"]))
            if abs(number) > 10000:
                raise ValueError("Estimate adjustment values must be between -10000 and 10000")
            if kind == "Round" and (
                not -12 <= number <= 12 or number * 10 != int(number * 10) or (number < 0 and number != int(number))
            ):
                raise ValueError("Use whole rounding places from -12 to 12 or a positive rounding increment")
            value = format(number, "f")
        result.append(dict(kind=kind, description=description, value=value))
    return result


def load(settings):
    """Read optional settings without making malformed data hide the estimate."""
    try:
        return validate(json.loads(settings.get(KEY, "[]")))
    except (ValueError, TypeError, RecursionError):
        return []


def evaluate(base, rows):
    """Seed the analysis accumulator with the schedule subtotal."""
    # Allow all bounded chains to finish, including repeated large multipliers.
    with localcontext() as context:
        context.prec = 180
        totals = AnalysisTotals(Currency(base))
        breakdown = []
        for row in rows:
            kind, value = row["kind"], row["value"]
            factor = Decimal(value) if value else None
            if kind == "Weight":
                factor = factor.scaleb(-2)
            amount = totals.apply(KINDS[kind], factor)
            breakdown.append(Adjustment(kind, row["description"], value, str(amount)))
        return str(Currency(totals.total)), tuple(breakdown)
