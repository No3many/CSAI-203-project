from database.db import get_connection
from models.activity_log import ActivityLog


class ActivityLogRepository:

    def log_action(self, user_id, action, details=""):
        conn = get_connection()
        try:
            conn.execute(
                "INSERT INTO activity_logs (user_id, action, details) VALUES (?, ?, ?)",
                (user_id, action, details),
            )
            conn.commit()
        finally:
            conn.close()

    def get_recent_logs(self, limit=100):
        conn = get_connection()
        try:
            rows = conn.execute(
                """
                SELECT activity_logs.*, users.username
                FROM activity_logs
                LEFT JOIN users ON users.id = activity_logs.user_id
                ORDER BY activity_logs.timestamp DESC, activity_logs.id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [
                ActivityLog(
                    id=row["id"],
                    user_id=row["user_id"],
                    action=row["action"],
                    details=row["details"],
                    timestamp=row["timestamp"],
                    username=row["username"],
                )
                for row in rows
            ]
        finally:
            conn.close()
