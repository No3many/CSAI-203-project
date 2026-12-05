from database.db import get_connection


class PriorityRepository:
    LEVELS = ("Low", "Medium", "High")

    def get_all(self):
        return [
            {"id": 1, "name": "Low", "level": 1},
            {"id": 2, "name": "Medium", "level": 2},
            {"id": 3, "name": "High", "level": 3},
        ]

    def is_valid(self, priority):
        return priority in self.LEVELS

    def get_tasks_by_priority(self, user_id, priority):
        if not self.is_valid(priority):
            return []
        conn = get_connection()
        try:
            rows = conn.execute(
                """
                SELECT id, creator_id, assignee_id, category_id, title, description, status, due_date, priority, created_at
                FROM tasks
                WHERE creator_id = ? AND priority = ?
                ORDER BY created_at DESC
                """,
                (user_id, priority)
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()