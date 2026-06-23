from __future__ import annotations

from datetime import date
from decimal import Decimal

from trackexpense.domain.models import Category
from trackexpense.storage.repository import ExpenseRepository


class SummaryService:
    def __init__(self, repository: ExpenseRepository) -> None:
        self._repository = repository

    def total_for_month(self, year: int, month: int) -> Decimal:
        expenses = self._repository.list_expenses(year=year, month=month)
        return sum((expense.amount for expense in expenses), Decimal("0.00"))

    def by_category_for_month(self, year: int, month: int) -> dict[Category, Decimal]:
        expenses = self._repository.list_expenses(year=year, month=month)
        totals: dict[Category, Decimal] = {category: Decimal("0.00") for category in Category}
        for expense in expenses:
            totals[expense.category] += expense.amount
        return {category: amount for category, amount in totals.items() if amount > 0}

    def monthly_totals(self, last_n_months: int, anchor: date | None = None) -> list[tuple[int, int, Decimal]]:
        anchor = anchor or date.today()
        results: list[tuple[int, int, Decimal]] = []

        year = anchor.year
        month = anchor.month
        for _ in range(last_n_months):
            total = self.total_for_month(year, month)
            results.append((year, month, total))
            year, month = _previous_month(year, month)

        results.reverse()
        return results

    def compare_months(
        self,
        year_a: int,
        month_a: int,
        year_b: int,
        month_b: int,
    ) -> tuple[Decimal, Decimal]:
        return (
            self.total_for_month(year_a, month_a),
            self.total_for_month(year_b, month_b),
        )


def _previous_month(year: int, month: int) -> tuple[int, int]:
    if month == 1:
        return year - 1, 12
    return year, month - 1
