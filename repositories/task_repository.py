"""Task data access (Member 2). All task SQL for create/view lives here."""

from database.db import get_connection
from models.task import Task


def _row_to_task(row):
    return Task(
        id=row["id"],
        creator_id=row["creator_id"],
        assignee_id=row["assignee_id"],
        category_id=row["category_id"],
        category_name=row["category_name"],
        title=row["title"],
        description=row["description"],
        status=row["status"],
        due_date=row["due_date"],
        priority=row["priority"],
        created_at=row["created_at"]
    )


# Task + category name in one query
_SELECT_TASK = """
    SELECT tasks.*, categories.name AS category_name
    FROM tasks
    LEFT JOIN categories ON categories.id = tasks.category_id
"""


class TaskRepository:

    # Create a new task and write the activity log in the same transaction
    def create_task(self, creator_id, title, description=None,
                    due_date=None, priority="Medium", category_id=None):

        connection = get_connection()

        try:
            cursor = connection.execute(
                """
                INSERT INTO tasks
                    (creator_id, category_id, title, description,
                     due_date, priority)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (creator_id, category_id, title, description,
                 due_date, priority)
            )

            task_id = cursor.lastrowid

            connection.execute(
                """
                INSERT INTO activity_logs (user_id, action, details)
                VALUES (?, ?, ?)
                """,
                (creator_id, "CREATE_TASK", f"task_id={task_id}")
            )

            connection.commit()

            return task_id

        finally:
            connection.close()

    # All tasks created by one user
    def get_tasks_by_creator(self, user_id):

        connection = get_connection()

        try:
            rows = connection.execute(
                _SELECT_TASK + " WHERE tasks.creator_id = ? "
                "ORDER BY tasks.due_date IS NULL, tasks.due_date, tasks.id",
                (user_id,)
            ).fetchall()

            return [_row_to_task(row) for row in rows]

        finally:
            connection.close()

    # One task by ID (ownership is checked in the controller)
    def get_by_id(self, task_id):

        connection = get_connection()

        try:
            row = connection.execute(
                _SELECT_TASK + " WHERE tasks.id = ?",
                (task_id,)
            ).fetchone()

            if row is None:
                return None

            return _row_to_task(row)

        finally:
            connection.close()

    # Categories the user can choose from in the create form
    def get_user_categories(self, user_id):

        connection = get_connection()

        try:
            return connection.execute(
                "SELECT id, name FROM categories WHERE user_id = ? ORDER BY name",
                (user_id,)
            ).fetchall()

        finally:
            connection.close()

    # A user may only attach their own categories
    def category_belongs_to_user(self, category_id, user_id):

        connection = get_connection()

        try:
            row = connection.execute(
                "SELECT 1 FROM categories WHERE id = ? AND user_id = ?",
                (category_id, user_id)
            ).fetchone()

            return row is not None

        finally:
            connection.close()
