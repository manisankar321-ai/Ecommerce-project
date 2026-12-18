from decimal import Decimal, InvalidOperation

from django import template
from django.conf import settings

register = template.Library()


def format_indian_number(amount: Decimal) -> str:
    """Format a Decimal with Indian numbering separators (e.g., 1,29,999.00)."""
    quantized = amount.quantize(Decimal("0.01"))
    sign = "-" if quantized < 0 else ""
    abs_str = f"{abs(quantized):.2f}"
    integer_part, decimal_part = abs_str.split(".")

    if len(integer_part) > 3:
        last_three = integer_part[-3:]
        rest = integer_part[:-3]
        groups = []
        while len(rest) > 2:
            groups.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.append(rest)
        formatted_int = ",".join(reversed(groups)) + "," + last_three
    else:
        formatted_int = integer_part

    if decimal_part == "00":
        return f"{sign}{formatted_int}"
    return f"{sign}{formatted_int}.{decimal_part}"


@register.filter
def currency(value) -> str:
    """Format a numeric price using the configured currency symbol (default ₹)."""
    if value is None or value == "":
        return ""
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return str(value)
    symbol = getattr(settings, "CURRENCY_SYMBOL", "₹")
    return f"{symbol}{format_indian_number(amount)}"

