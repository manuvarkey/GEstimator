"""Validate and evaluate optional project-wide estimate operations."""

import json
import re
from dataclasses import dataclass
from decimal import Decimal, localcontext

from estimator.data.schedule import AnalysisTotals, Currency, ScheduleItemModel

from .numbers import decimal, weighted_fraction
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


def _check_rows(rows):
    if not isinstance(rows, list) or len(rows) > 30:
        raise ValueError("Use up to 30 estimate adjustment rows")


def _operation(row):
    """Normalize a single input row into the units consumed by the analysis engine."""
    if not isinstance(row, dict) or set(row) != {"kind", "description", "value"}:
        raise ValueError("Invalid estimate adjustment row")
    kind = row["kind"]
    if not isinstance(kind, str) or kind not in KINDS:
        raise ValueError("Unknown estimate adjustment operation")
    description = text(row["description"]).strip()
    value = ""
    if kind != "Subtotal":
        entered = text(row["value"])
        number = weighted_fraction(entered) if kind == "Weight" else decimal(entered)
        if kind == "Weight" and abs(number) > 100:
            raise ValueError("Enter a weighted addition between -10000% and 10000%")
        if abs(number) > 10000:
            raise ValueError("Estimate adjustment values must be between -10000 and 10000")
        if kind == "Round" and (
            not -12 <= number <= 12 or number * 10 != int(number * 10) or (number < 0 and number != int(number))
        ):
            raise ValueError("Use whole rounding places from -12 to 12 or a positive rounding increment")
        value = format(number, "f")
    return dict(kind=kind, description=description, value=value)


def validate(rows):
    """Normalize numeric input before storage or use in calculations."""
    _check_rows(rows)
    return [_operation(row) for row in rows]


def preview(subtotal, rows):
    """Evaluate a valid draft prefix against a captured Schedule subtotal without a write."""
    _check_rows(rows)
    if not re.fullmatch(r"-?[0-9]{1,30}\.[0-9]{2}", text(subtotal)):
        raise ValueError("Invalid schedule subtotal")
    accepted = []
    for row in rows:
        try:
            accepted.append(_operation(row))
        except ValueError:
            # Later rows can depend on the missing amount through a subtotal or multiplier.
            break
    _, breakdown = evaluate(Decimal(subtotal), accepted)
    return [row.amount for row in breakdown] + [None] * (len(rows) - len(breakdown))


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
            amount = totals.apply(KINDS[kind], factor)
            breakdown.append(Adjustment(kind, row["description"], value, str(amount)))
        return str(Currency(totals.total)), tuple(breakdown)
