
from strategies.base_strategy import SortStrategy


class CreatedAtStrategy(SortStrategy):

    def get_order_clause(self):
        return "tasks.created_at DESC"
