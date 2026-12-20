from decimal import Decimal, InvalidOperation

from django import template

register = template.Library()


@register.filter
def som(value):
    """12000000 -> '12 000 000' (narrow no-break spaces), so large sums read at a glance."""
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return value
    text = f'{amount:,.2f}' if amount != amount.to_integral_value() else f'{int(amount):,}'
    return text.replace(',', '\u202f')
