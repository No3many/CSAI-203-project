"""Repository for Task database operations."""

from database.db import get_connection
from models.task import Task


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