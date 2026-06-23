from __future__ import annotations

from datetime import date
from typing import Callable

import customtkinter as ctk

from trackexpense.domain.models import Category, Expense
from trackexpense.services.expense_service import ExpenseService, ValidationError
from trackexpense.ui.formatting import format_currency


class ExpenseForm(ctk.CTkToplevel):
    def __init__(
        self,
        master: ctk.CTk,
        expense_service: ExpenseService,
        on_saved: Callable[[], None],
        expense: Expense | None = None,
    ) -> None:
        super().__init__(master)
        self.expense_service = expense_service
        self.on_saved = on_saved
        self.expense = expense
        self.title("Edit Expense" if expense else "Add Expense")
        self.geometry("480x520")
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()

        self.name_var = ctk.StringVar(value=expense.name if expense else "")
        self.description_text: ctk.CTkTextbox | None = None
        self.amount_var = ctk.StringVar(value=str(expense.amount) if expense else "")
        self.category_var = ctk.StringVar(value=expense.category.value if expense else Category.FOOD.value)
        default_date = expense.expense_date if expense else date.today()
        self.date_var = ctk.StringVar(value=default_date.isoformat())

        self.error_label = ctk.CTkLabel(self, text="", text_color="#d9534f")
        self.error_label.pack(padx=20, pady=(10, 0), anchor="w")

        form = ctk.CTkFrame(self)
        form.pack(fill="both", expand=True, padx=20, pady=10)

        self._add_field(form, "Name", ctk.CTkEntry(form, textvariable=self.name_var))
        self._add_multiline_field(form, "Description")
        self._add_field(form, "Amount", ctk.CTkEntry(form, textvariable=self.amount_var))
        self._add_field(
            form,
            "Category",
            ctk.CTkOptionMenu(form, variable=self.category_var, values=[c.value for c in Category]),
        )
        self._add_field(form, "Date (YYYY-MM-DD)", ctk.CTkEntry(form, textvariable=self.date_var))

        buttons = ctk.CTkFrame(self, fg_color="transparent")
        buttons.pack(fill="x", padx=20, pady=(0, 20))
        ctk.CTkButton(buttons, text="Cancel", command=self.destroy, width=100).pack(side="right", padx=(8, 0))
        ctk.CTkButton(buttons, text="Save", command=self._save, width=100).pack(side="right")

        if expense:
            self.description_text.insert("1.0", expense.description)

    def _add_field(self, parent: ctk.CTkFrame, label: str, widget: ctk.CTkBaseClass) -> None:
        ctk.CTkLabel(parent, text=label, anchor="w").pack(fill="x", pady=(8, 4))
        widget.pack(fill="x")

    def _add_multiline_field(self, parent: ctk.CTkFrame, label: str) -> None:
        ctk.CTkLabel(parent, text=label, anchor="w").pack(fill="x", pady=(8, 4))
        self.description_text = ctk.CTkTextbox(parent, height=90)
        self.description_text.pack(fill="x")

    def _save(self) -> None:
        try:
            expense_date = date.fromisoformat(self.date_var.get().strip())
        except ValueError:
            self.error_label.configure(text="Date must be in YYYY-MM-DD format.")
            return

        description = ""
        if self.description_text is not None:
            description = self.description_text.get("1.0", "end-1c")

        try:
            if self.expense:
                self.expense_service.update_expense(
                    self.expense.id,
                    self.name_var.get(),
                    description,
                    self.amount_var.get(),
                    self.category_var.get(),
                    expense_date,
                )
            else:
                self.expense_service.add_expense(
                    self.name_var.get(),
                    description,
                    self.amount_var.get(),
                    self.category_var.get(),
                    expense_date,
                )
        except ValidationError as exc:
            self.error_label.configure(text=str(exc))
            return

        self.on_saved()
        self.destroy()


class ConfirmDialog(ctk.CTkToplevel):
    def __init__(
        self,
        master: ctk.CTk,
        message: str,
        on_confirm: Callable[[], None],
    ) -> None:
        super().__init__(master)
        self.title("Confirm")
        self.geometry("360x160")
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()

        ctk.CTkLabel(self, text=message, wraplength=320).pack(padx=20, pady=20)
        buttons = ctk.CTkFrame(self, fg_color="transparent")
        buttons.pack(fill="x", padx=20, pady=(0, 20))
        ctk.CTkButton(buttons, text="Cancel", command=self.destroy, width=100).pack(side="right", padx=(8, 0))
        ctk.CTkButton(
            buttons,
            text="Delete",
            fg_color="#d9534f",
            hover_color="#c9302c",
            width=100,
            command=lambda: (on_confirm(), self.destroy()),
        ).pack(side="right")
