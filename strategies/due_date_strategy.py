
from strategies.base_strategy import SortStrategy


class DueDateStrategy(SortStrategy):

    def get_order_clause(self):
        return (
            "tasks.due_date IS NULL, "
            "tasks.due_date ASC, tasks.id ASC"
        )
