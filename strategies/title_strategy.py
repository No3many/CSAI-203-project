
from strategies.base_strategy import SortStrategy


class TitleStrategy(SortStrategy):

    def get_order_clause(self):
        return "tasks.title ASC"
