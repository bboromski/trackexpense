from __future__ import annotations

from decimal import Decimal


def format_currency(amount: Decimal) -> str:
    sign = "-" if amount < 0 else ""
    value = abs(amount)
    return f"{sign}${value:,.2f}"


def format_month_year(year: int, month: int) -> str:
    return date_label(year, month)


def date_label(year: int, month: int) -> str:
    import calendar

    return f"{calendar.month_name[month]} {year}"
