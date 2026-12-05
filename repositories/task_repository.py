<<<<<<< HEAD
"""Task data access (Member 2). All task SQL for create/view lives here."""
=======
"""Repository for Task database operations."""
>>>>>>> origin/feature/task-updates

from database.db import get_connection
from models.task import Task


<<<<<<< HEAD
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
=======
class TaskRepository:
    VALID_STATUSES = ("Pending", "In Progress", "Completed")

    def get_task_by_id(self, task_id):
        conn = get_connection()
        try:
            row = conn.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,),
            ).fetchone()
            return Task.from_row(row)
        finally:
            conn.close()

    def update_task(self, task_id, creator_id, title, description, status, due_date):
        if status not in self.VALID_STATUSES:
            raise ValueError("Invalid task status.")

        conn = get_connection()
        try:
            cursor = conn.execute(
                """
                UPDATE tasks
                SET title = ?, description = ?, status = ?, due_date = ?
                WHERE id = ? AND creator_id = ?
                """,
                (title, description, status, due_date or None, task_id, creator_id),
            )
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    def update_task_status(self, task_id, creator_id, status):
        if status not in self.VALID_STATUSES:
            raise ValueError("Invalid task status.")

        conn = get_connection()
        try:
            cursor = conn.execute(
                """
                UPDATE tasks
                SET status = ?
                WHERE id = ? AND creator_id = ?
                """,
                (status, task_id, creator_id),
            )
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    def update_task_due_date(self, task_id, creator_id, due_date):
        conn = get_connection()
        try:
            cursor = conn.execute(
                """
                UPDATE tasks
                SET due_date = ?
                WHERE id = ? AND creator_id = ?
                """,
                (due_date or None, task_id, creator_id),
            )
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    def delete_task(self, task_id, creator_id):
        conn = get_connection()
        try:
            cursor = conn.execute(
                "DELETE FROM tasks WHERE id = ? AND creator_id = ?",
                (task_id, creator_id),
            )
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()
>>>>>>> origin/feature/task-updates
