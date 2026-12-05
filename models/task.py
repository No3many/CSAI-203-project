"""Task model (Member 2)."""


class Task:

    def __init__(
        self,
        id,
        creator_id,
        title,
        description=None,
        status="Pending",
        due_date=None,
        priority="Medium",
        assignee_id=None,
        category_id=None,
        category_name=None,
        created_at=None
    ):

        self.id = id
        self.creator_id = creator_id
        self.assignee_id = assignee_id
        self.category_id = category_id
        self.category_name = category_name
        self.title = title
        self.description = description
        self.status = status
        self.due_date = due_date
        self.priority = priority
        self.created_at = created_at

    # FR-21: a task belongs to the user who created it
    def belongs_to(self, user_id):
        return self.creator_id == user_id
