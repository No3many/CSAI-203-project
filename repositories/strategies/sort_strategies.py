class DueDateStrategy:
    def get_order(self):
        return "tasks.due_date IS NULL, tasks.due_date ASC, tasks.id ASC"


class CreatedAtStrategy:
    def get_order(self):
        return "tasks.created_at DESC"


class PriorityStrategy:
    def get_order(self):
        return """
            CASE tasks.priority
                WHEN 'High' THEN 1
                WHEN 'Medium' THEN 2
                WHEN 'Low' THEN 3
                ELSE 4
            END ASC
        """


class TitleStrategy:
    def get_order(self):
        return "tasks.title ASC"


def get_sort_strategy(sort_by):
    strategies = {
        "due_date": DueDateStrategy(),
        "created_at": CreatedAtStrategy(),
        "priority": PriorityStrategy(),
        "title": TitleStrategy(),
    }

    return strategies.get(sort_by, DueDateStrategy())
