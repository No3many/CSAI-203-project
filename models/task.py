<<<<<<< HEAD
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

=======
"""Task domain model."""


class Task:
    def __init__(
        self,
        id=None,
        creator_id=None,
        assignee_id=None,
        category_id=None,
        title="",
        description="",
        status="Pending",
        due_date=None,
        priority="Medium",
        created_at=None,
    ):
>>>>>>> origin/feature/task-updates
        self.id = id
        self.creator_id = creator_id
        self.assignee_id = assignee_id
        self.category_id = category_id
<<<<<<< HEAD
        self.category_name = category_name
=======
>>>>>>> origin/feature/task-updates
        self.title = title
        self.description = description
        self.status = status
        self.due_date = due_date
        self.priority = priority
        self.created_at = created_at

<<<<<<< HEAD
    # FR-21: a task belongs to the user who created it
    def belongs_to(self, user_id):
        return self.creator_id == user_id
=======
    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row["id"],
            creator_id=row["creator_id"],
            assignee_id=row["assignee_id"],
            category_id=row["category_id"],
            title=row["title"],
            description=row["description"],
            status=row["status"],
            due_date=row["due_date"],
            priority=row["priority"],
            created_at=row["created_at"],
        )
>>>>>>> origin/feature/task-updates
