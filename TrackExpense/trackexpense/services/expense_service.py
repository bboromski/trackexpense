from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from uuid import uuid4

from trackexpense.domain.models import Category, Expense
from trackexpense.storage.repository import ExpenseRepository


class ValidationError(ValueError):
    pass


class ExpenseService:
    def __init__(self, repository: ExpenseRepository) -> None:
        self._repository = repository

    def add_expense(
        self,
        name: str,
        description: str,
        amount: str | Decimal,
        category: Category | str,
        expense_date: date,
    ) -> Expense:
        expense = Expense(
            id=str(uuid4()),
            name=self._validate_name(name),
            description=description or "",
            amount=self._validate_amount(amount),
            category=self._validate_category(category),
            expense_date=expense_date,
        )
        self._repository.insert(expense)
        return expense

    def update_expense(
        self,
        expense_id: str,
        name: str,
        description: str,
        amount: str | Decimal,
        category: Category | str,
        expense_date: date,
    ) -> Expense:
        existing = self._repository.get_by_id(expense_id)
        if existing is None:
            raise ValidationError("Expense not found.")

        expense = Expense(
            id=expense_id,
            name=self._validate_name(name),
            description=description or "",
            amount=self._validate_amount(amount),
            category=self._validate_category(category),
            expense_date=expense_date,
        )
        self._repository.update(expense)
        return expense

    def delete_expense(self, expense_id: str) -> None:
        existing = self._repository.get_by_id(expense_id)
        if existing is None:
            raise ValidationError("Expense not found.")
        self._repository.delete(expense_id)

    def get_expense(self, expense_id: str) -> Expense | None:
        return self._repository.get_by_id(expense_id)

    def list_expenses(
        self,
        year: int | None = None,
        month: int | None = None,
        category: Category | None = None,
    ) -> list[Expense]:
        return self._repository.list_expenses(year=year, month=month, category=category)

    @staticmethod
    def _validate_name(name: str) -> str:
        cleaned = name.strip()
        if not cleaned:
            raise ValidationError("Name is required.")
        return cleaned

    @staticmethod
    def _validate_amount(amount: str | Decimal) -> Decimal:
        try:
            value = amount if isinstance(amount, Decimal) else Decimal(str(amount).strip())
        except (InvalidOperation, ValueError) as exc:
            raise ValidationError("Amount must be a valid number.") from exc

        if value <= 0:
            raise ValidationError("Amount must be greater than zero.")

        return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @staticmethod
    def _validate_category(category: Category | str) -> Category:
        if isinstance(category, Category):
            return category
        try:
            return Category(category)
        except ValueError as exc:
            raise ValidationError("Invalid category.") from exc
