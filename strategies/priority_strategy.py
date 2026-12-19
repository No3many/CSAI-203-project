
from strategies.base_strategy import SortStrategy


class PriorityStrategy(SortStrategy):

    def get_order_clause(self):
        return (
            "CASE tasks.priority "
            "WHEN 'High' THEN 1 "
            "WHEN 'Medium' THEN 2 "
            "WHEN 'Low' THEN 3 "
            "ELSE 4 END ASC"
        )
