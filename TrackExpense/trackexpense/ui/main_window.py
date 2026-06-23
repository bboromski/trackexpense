from __future__ import annotations

from datetime import date

import customtkinter as ctk

from trackexpense.domain.models import Category
from trackexpense.services.expense_service import ExpenseService
from trackexpense.services.summary_service import SummaryService
from trackexpense.ui.expense_form import ExpenseForm
from trackexpense.ui.expense_list import ExpenseListView
from trackexpense.ui.formatting import format_month_year
from trackexpense.ui.summary_view import SummaryView


class MainWindow(ctk.CTk):
    def __init__(
        self,
        expense_service: ExpenseService,
        summary_service: SummaryService,
    ) -> None:
        super().__init__()
        self.expense_service = expense_service
        self.summary_service = summary_service

        today = date.today()
        self.selected_year = today.year
        self.selected_month = today.month
        self.selected_category: Category | None = None

        self.title("TrackExpense")
        self.geometry("980x720")
        self.minsize(900, 640)

        self._build_header()
        self._build_navigation()
        self._build_status_bar()

        self.content = ctk.CTkFrame(self)
        self.content.pack(fill="both", expand=True)

        self.expense_list_view = ExpenseListView(
            self.content,
            expense_service=self.expense_service,
            get_selected_month=self.get_selected_month,
            get_selected_category=lambda: self.selected_category,
            on_month_change=self.set_selected_month,
            on_category_change=self.set_selected_category,
        )
        self.summary_view = SummaryView(
            self.content,
            summary_service=self.summary_service,
            get_selected_month=self.get_selected_month,
        )

        self._show_view("expenses")

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=16, pady=(16, 8))
        ctk.CTkLabel(
            header,
            text="TrackExpense",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).pack(side="left")

    def _build_navigation(self) -> None:
        nav = ctk.CTkFrame(self, fg_color="transparent")
        nav.pack(fill="x", padx=16, pady=(0, 8))

        self.nav_buttons: dict[str, ctk.CTkButton] = {}
        for key, label in (
            ("expenses", "Expenses"),
            ("add", "Add Expense"),
            ("summary", "Summary"),
        ):
            button = ctk.CTkButton(nav, text=label, command=lambda k=key: self._on_nav(k))
            button.pack(side="left", padx=(0, 8))
            self.nav_buttons[key] = button

    def _build_status_bar(self) -> None:
        self.status_label = ctk.CTkLabel(self, text="", anchor="w", text_color="gray")
        self.status_label.pack(fill="x", padx=16, pady=(0, 8))

    def get_selected_month(self) -> tuple[int, int]:
        return self.selected_year, self.selected_month

    def set_selected_month(self, year: int, month: int) -> None:
        self.selected_year = year
        self.selected_month = month
        self._refresh_all()

    def set_selected_category(self, category: Category | None) -> None:
        self.selected_category = category
        self._refresh_all()

    def _on_nav(self, key: str) -> None:
        if key == "add":
            ExpenseForm(self, self.expense_service, self._refresh_all)
            return
        self._show_view(key)

    def _show_view(self, key: str) -> None:
        self.expense_list_view.pack_forget()
        self.summary_view.pack_forget()

        if key == "summary":
            self.summary_view.pack(fill="both", expand=True)
            self.summary_view.refresh()
        else:
            self.expense_list_view.pack(fill="both", expand=True)

        self._refresh_all()

    def _refresh_all(self) -> None:
        category_text = self.selected_category.value if self.selected_category else "All categories"
        self.status_label.configure(
            text=f"{format_month_year(self.selected_year, self.selected_month)} · {category_text}"
        )
        if self.expense_list_view.winfo_ismapped():
            self.expense_list_view.refresh()
        if self.summary_view.winfo_ismapped():
            self.summary_view.refresh()
