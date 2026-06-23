from __future__ import annotations

from trackexpense.services.expense_service import ExpenseService
from trackexpense.services.summary_service import SummaryService
from trackexpense.storage.database import get_connection, init_database
from trackexpense.storage.repository import ExpenseRepository
from trackexpense.ui.app import configure_app
from trackexpense.ui.main_window import MainWindow


def main() -> None:
    init_database()
    connection = get_connection()
    repository = ExpenseRepository(connection)
    expense_service = ExpenseService(repository)
    summary_service = SummaryService(repository)

    configure_app()
    app = MainWindow(expense_service, summary_service)
    app.mainloop()
    connection.close()


if __name__ == "__main__":
    main()
