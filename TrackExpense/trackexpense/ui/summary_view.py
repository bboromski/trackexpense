from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Callable

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from trackexpense.services.summary_service import SummaryService
from trackexpense.ui.formatting import format_currency, format_month_year


class SummaryView(ctk.CTkFrame):
    def __init__(
        self,
        master: ctk.CTkFrame,
        summary_service: SummaryService,
        get_selected_month: Callable[[], tuple[int, int]],
    ) -> None:
        super().__init__(master)
        self.summary_service = summary_service
        self.get_selected_month = get_selected_month

        self.summary_text = ctk.CTkTextbox(self, height=180)
        self.summary_text.pack(fill="x", padx=16, pady=16)
        self.summary_text.configure(state="disabled")

        charts = ctk.CTkFrame(self)
        charts.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        self.bar_frame = ctk.CTkFrame(charts)
        self.bar_frame.pack(side="left", fill="both", expand=True, padx=(0, 8))
        ctk.CTkLabel(self.bar_frame, text="Monthly spending trend").pack(anchor="w", padx=8, pady=(8, 0))

        self.pie_frame = ctk.CTkFrame(charts)
        self.pie_frame.pack(side="right", fill="both", expand=True, padx=(8, 0))
        ctk.CTkLabel(self.pie_frame, text="Category breakdown").pack(anchor="w", padx=8, pady=(8, 0))

        self._bar_canvas: FigureCanvasTkAgg | None = None
        self._pie_canvas: FigureCanvasTkAgg | None = None

    def refresh(self) -> None:
        year, month = self.get_selected_month()
        anchor = date(year, month, 1)

        total = self.summary_service.total_for_month(year, month)
        by_category = self.summary_service.by_category_for_month(year, month)

        prev_year, prev_month = _previous_month(year, month)
        prev_total, current_total = self.summary_service.compare_months(
            prev_year, prev_month, year, month
        )
        comparison = _format_comparison(prev_year, prev_month, prev_total, year, month, current_total)

        lines = [
            f"Summary for {format_month_year(year, month)}",
            f"Total spending: {format_currency(total)}",
            "",
            "By category:",
        ]
        if by_category:
            for category, amount in sorted(by_category.items(), key=lambda item: item[1], reverse=True):
                lines.append(f"  • {category.value}: {format_currency(amount)}")
        else:
            lines.append("  (no expenses recorded)")

        lines.extend(["", comparison])
        self._set_summary_text("\n".join(lines))

        monthly_totals = self.summary_service.monthly_totals(last_n_months=6, anchor=anchor)
        self._render_bar_chart(monthly_totals)
        self._render_pie_chart(by_category, year, month)

    def _set_summary_text(self, text: str) -> None:
        self.summary_text.configure(state="normal")
        self.summary_text.delete("1.0", "end")
        self.summary_text.insert("1.0", text)
        self.summary_text.configure(state="disabled")

    def _render_bar_chart(self, monthly_totals: list[tuple[int, int, Decimal]]) -> None:
        if self._bar_canvas is not None:
            self._bar_canvas.get_tk_widget().destroy()
            self._bar_canvas = None

        labels = [f"{m:02d}/{y % 100}" for y, m, _ in monthly_totals]
        values = [float(total) for _, _, total in monthly_totals]

        figure = Figure(figsize=(4.8, 3.2), dpi=100)
        axis = figure.add_subplot(111)
        axis.bar(labels, values, color="#1f77b4")
        axis.set_ylabel("Amount ($)")
        axis.set_title("Last 6 months")
        axis.tick_params(axis="x", rotation=45)
        figure.tight_layout()

        self._bar_canvas = FigureCanvasTkAgg(figure, master=self.bar_frame)
        self._bar_canvas.draw()
        self._bar_canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)

    def _render_pie_chart(self, by_category: dict, year: int, month: int) -> None:
        if self._pie_canvas is not None:
            self._pie_canvas.get_tk_widget().destroy()
            self._pie_canvas = None

        figure = Figure(figsize=(4.8, 3.2), dpi=100)
        axis = figure.add_subplot(111)

        if by_category:
            labels = [category.value for category in by_category]
            values = [float(amount) for amount in by_category.values()]
            axis.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
        else:
            axis.text(0.5, 0.5, "No data", ha="center", va="center")
            axis.set_axis_off()

        axis.set_title(format_month_year(year, month))
        figure.tight_layout()

        self._pie_canvas = FigureCanvasTkAgg(figure, master=self.pie_frame)
        self._pie_canvas.draw()
        self._pie_canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)


def _previous_month(year: int, month: int) -> tuple[int, int]:
    if month == 1:
        return year - 1, 12
    return year, month - 1


def _format_comparison(
    prev_year: int,
    prev_month: int,
    prev_total: Decimal,
    year: int,
    month: int,
    current_total: Decimal,
) -> str:
    prev_label = format_month_year(prev_year, prev_month)
    current_label = format_month_year(year, month)

    if prev_total == 0:
        if current_total == 0:
            change_text = "no change"
        else:
            change_text = "new spending this month"
    else:
        change_pct = ((current_total - prev_total) / prev_total) * Decimal("100")
        sign = "+" if change_pct >= 0 else ""
        change_text = f"{sign}{change_pct:.1f}% vs previous month"

    return (
        f"Comparison: {prev_label} {format_currency(prev_total)} → "
        f"{current_label} {format_currency(current_total)} ({change_text})"
    )
