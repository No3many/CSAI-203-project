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
        self.id = id
        self.creator_id = creator_id
        self.assignee_id = assignee_id
        self.category_id = category_id
        self.title = title
        self.description = description
        self.status = status
        self.due_date = due_date
        self.priority = priority
        self.created_at = created_at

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