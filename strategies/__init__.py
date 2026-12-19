
from strategies.due_date_strategy import DueDateStrategy
from strategies.created_at_strategy import CreatedAtStrategy
from strategies.priority_strategy import PriorityStrategy
from strategies.title_strategy import TitleStrategy


SORT_STRATEGIES = {
    "due_date": DueDateStrategy(),
    "created_at": CreatedAtStrategy(),
    "priority": PriorityStrategy(),
    "title": TitleStrategy(),
}


def get_sort_strategy(sort_by):
    return SORT_STRATEGIES.get(
        sort_by,
        SORT_STRATEGIES["due_date"]
    )
