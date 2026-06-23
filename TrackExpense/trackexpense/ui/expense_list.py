from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Callable

import customtkinter as ctk

from trackexpense.domain.models import Category, Expense
from trackexpense.services.expense_service import ExpenseService
from trackexpense.ui.expense_form import ConfirmDialog, ExpenseForm
from trackexpense.ui.formatting import format_currency, format_month_year


class ExpenseListView(ctk.CTkFrame):
    def __init__(
        self,
        master: ctk.CTkFrame,
        expense_service: ExpenseService,
        get_selected_month: Callable[[], tuple[int, int]],
        get_selected_category: Callable[[], Category | None],
        on_month_change: Callable[[int, int], None],
        on_category_change: Callable[[Category | None], None],
    ) -> None:
        super().__init__(master)
        self.expense_service = expense_service
        self.get_selected_month = get_selected_month
        self.get_selected_category = get_selected_category
        self.on_month_change = on_month_change
        self.on_category_change = on_category_change

        self._build_filters()
        self.list_frame = ctk.CTkScrollableFrame(self, label_text="Expenses")
        self.list_frame.pack(fill="both", expand=True, padx=16, pady=(0, 8))

        self.empty_label = ctk.CTkLabel(self, text="", text_color="gray")
        self.empty_label.pack(padx=16, pady=(0, 4), anchor="w")

        self.total_label = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=14, weight="bold"))
        self.total_label.pack(padx=16, pady=(0, 16), anchor="w")

    def _build_filters(self) -> None:
        year, month = self.get_selected_month()
        filter_frame = ctk.CTkFrame(self, fg_color="transparent")
        filter_frame.pack(fill="x", padx=16, pady=16)

        month_frame = ctk.CTkFrame(filter_frame, fg_color="transparent")
        month_frame.pack(side="left")
        ctk.CTkLabel(month_frame, text="Month:").pack(side="left", padx=(0, 8))
        ctk.CTkButton(month_frame, text="<", width=36, command=self._previous_month).pack(side="left")
        self.month_label = ctk.CTkLabel(month_frame, text=format_month_year(year, month), width=140)
        self.month_label.pack(side="left", padx=8)
        ctk.CTkButton(month_frame, text=">", width=36, command=self._next_month).pack(side="left")

        category_frame = ctk.CTkFrame(filter_frame, fg_color="transparent")
        category_frame.pack(side="right")
        ctk.CTkLabel(category_frame, text="Category:").pack(side="left", padx=(0, 8))
        values = ["All"] + [category.value for category in Category]
        self.category_var = ctk.StringVar(value="All")
        category_menu = ctk.CTkOptionMenu(
            category_frame,
            variable=self.category_var,
            values=values,
            command=self._on_category_selected,
        )
        category_menu.pack(side="left")

    def _previous_month(self) -> None:
        year, month = self.get_selected_month()
        if month == 1:
            year -= 1
            month = 12
        else:
            month -= 1
        self.on_month_change(year, month)

    def _next_month(self) -> None:
        year, month = self.get_selected_month()
        today = date.today()
        next_year, next_month = (year, month + 1) if month < 12 else (year + 1, month - 11)
        if (next_year, next_month) > (today.year, today.month):
            return
        self.on_month_change(next_year, next_month)

    def _on_category_selected(self, value: str) -> None:
        category = None if value == "All" else Category(value)
        self.on_category_change(category)

    def refresh(self) -> None:
        year, month = self.get_selected_month()
        category = self.get_selected_category()
        self.category_var.set(category.value if category else "All")
        self.month_label.configure(text=format_month_year(year, month))

        for widget in self.list_frame.winfo_children():
            widget.destroy()

        expenses = self.expense_service.list_expenses(year=year, month=month, category=category)
        if not expenses:
            category_text = category.value if category else "All categories"
            self.empty_label.configure(
                text=f"No expenses in {format_month_year(year, month)} · {category_text}."
            )
        else:
            self.empty_label.configure(text="")

        for expense in expenses:
            self._add_expense_row(expense)

        total = sum((expense.amount for expense in expenses), Decimal("0.00"))
        self.total_label.configure(text=f"Month total: {format_currency(total)}")

    def _add_expense_row(self, expense: Expense) -> None:
        row = ctk.CTkFrame(self.list_frame)
        row.pack(fill="x", pady=4)

        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True, padx=8, pady=8)

        title = f"{expense.expense_date.isoformat()} · {expense.name} · {expense.category.value}"
        ctk.CTkLabel(info, text=title, anchor="w", font=ctk.CTkFont(weight="bold")).pack(fill="x")
        amount_text = format_currency(expense.amount)
        description = expense.description.strip() or "(no description)"
        if len(description) > 80:
            description = description[:77] + "..."
        ctk.CTkLabel(info, text=f"{amount_text} — {description}", anchor="w").pack(fill="x")

        actions = ctk.CTkFrame(row, fg_color="transparent")
        actions.pack(side="right", padx=8, pady=8)
        ctk.CTkButton(actions, text="Edit", width=70, command=lambda e=expense: self._edit_expense(e)).pack(
            side="left", padx=4
        )
        ctk.CTkButton(
            actions,
            text="Delete",
            width=70,
            fg_color="#d9534f",
            hover_color="#c9302c",
            command=lambda e=expense: self._delete_expense(e),
        ).pack(side="left", padx=4)

    def _edit_expense(self, expense: Expense) -> None:
        root = self.winfo_toplevel()
        ExpenseForm(root, self.expense_service, self.refresh, expense=expense)

    def _delete_expense(self, expense: Expense) -> None:
        root = self.winfo_toplevel()

        def confirm() -> None:
            self.expense_service.delete_expense(expense.id)
            self.refresh()

        ConfirmDialog(root, f"Delete '{expense.name}'?", confirm)
