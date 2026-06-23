from __future__ import annotations

import sqlite3
from datetime import date
from decimal import Decimal

from trackexpense.domain.models import Category, Expense


class ExpenseRepository:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._conn = connection

    def insert(self, expense: Expense) -> None:
        self._conn.execute(
            """
            INSERT INTO expenses (id, name, description, amount, category, expense_date)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                expense.id,
                expense.name,
                expense.description,
                str(expense.amount),
                expense.category.value,
                expense.expense_date.isoformat(),
            ),
        )
        self._conn.commit()

    def update(self, expense: Expense) -> None:
        self._conn.execute(
            """
            UPDATE expenses
            SET name = ?, description = ?, amount = ?, category = ?, expense_date = ?
            WHERE id = ?
            """,
            (
                expense.name,
                expense.description,
                str(expense.amount),
                expense.category.value,
                expense.expense_date.isoformat(),
                expense.id,
            ),
        )
        self._conn.commit()

    def delete(self, expense_id: str) -> None:
        self._conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        self._conn.commit()

    def get_by_id(self, expense_id: str) -> Expense | None:
        row = self._conn.execute(
            "SELECT * FROM expenses WHERE id = ?",
            (expense_id,),
        ).fetchone()
        return _row_to_expense(row) if row else None

    def list_expenses(
        self,
        year: int | None = None,
        month: int | None = None,
        category: Category | None = None,
    ) -> list[Expense]:
        query = "SELECT * FROM expenses WHERE 1=1"
        params: list[object] = []

        if year is not None and month is not None:
            start = date(year, month, 1)
            if month == 12:
                end = date(year + 1, 1, 1)
            else:
                end = date(year, month + 1, 1)
            query += " AND expense_date >= ? AND expense_date < ?"
            params.extend([start.isoformat(), end.isoformat()])

        if category is not None:
            query += " AND category = ?"
            params.append(category.value)

        query += " ORDER BY expense_date DESC, name ASC"
        rows = self._conn.execute(query, params).fetchall()
        return [_row_to_expense(row) for row in rows]

    def list_in_date_range(self, start: date, end: date) -> list[Expense]:
        rows = self._conn.execute(
            """
            SELECT * FROM expenses
            WHERE expense_date >= ? AND expense_date < ?
            ORDER BY expense_date ASC
            """,
            (start.isoformat(), end.isoformat()),
        ).fetchall()
        return [_row_to_expense(row) for row in rows]


def _row_to_expense(row: sqlite3.Row) -> Expense:
    return Expense(
        id=row["id"],
        name=row["name"],
        description=row["description"],
        amount=Decimal(row["amount"]),
        category=Category(row["category"]),
        expense_date=date.fromisoformat(row["expense_date"]),
    )
