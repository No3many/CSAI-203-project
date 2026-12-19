
from database.db import get_connection
from models.task import Task


def row_to_task(row):
    if row is None:
        return None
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
        created_at=row["created_at"],
    )


SELECT_TASK_QUERY = """
    SELECT tasks.*, categories.name AS category_name
    FROM tasks
    LEFT JOIN categories ON categories.id = tasks.category_id
"""


class TaskRepository:

    def _log(self, conn, user_id, action, details):
        conn.execute(
            "INSERT INTO activity_logs (user_id, action, details) VALUES (?, ?, ?)",
            (user_id, action, details),
        )

    def create_task(self, creator_id, title, description=None, due_date=None, priority="Medium", category_id=None):
        conn = get_connection()
        try:
            cursor = conn.execute(
                """
                INSERT INTO tasks
                (creator_id, category_id, title, description, due_date, priority)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (creator_id, category_id, title, description, due_date, priority),
            )
            task_id = cursor.lastrowid
            self._log(conn, creator_id, "CREATE_TASK", f"task_id={task_id}")
            conn.commit()
            return task_id
        finally:
            conn.close()

    # FR-25: Duplicate an existing task
    def duplicate_task(self, task_id, creator_id):
        conn = get_connection()
        try:
            original_task = conn.execute(
                """
                SELECT title, description, due_date, priority, category_id
                FROM tasks
                WHERE id = ? AND creator_id = ?
                """,
                (task_id, creator_id),
            ).fetchone()

            if original_task is None:
                return None

            cursor = conn.execute(
                """
                INSERT INTO tasks
                (creator_id, category_id, title, description, due_date, priority)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    creator_id,
                    original_task["category_id"],
                    original_task["title"],
                    original_task["description"],
                    original_task["due_date"],
                    original_task["priority"],
                ),
            )

            new_task_id = cursor.lastrowid

            self._log(
                conn,
                creator_id,
                "DUPLICATE_TASK",
                f"original_task_id={task_id}, new_task_id={new_task_id}",
            )

            conn.commit()
            return new_task_id

        finally:
            conn.close()

    def get_tasks_by_creator(self, user_id):
        conn = get_connection()
        try:
            rows = conn.execute(
                SELECT_TASK_QUERY + """
                WHERE tasks.creator_id = ?
                ORDER BY tasks.due_date IS NULL, tasks.due_date, tasks.id
                """,
                (user_id,),
            ).fetchall()
            return [row_to_task(row) for row in rows]
        finally:
            conn.close()

    def get_by_id(self, task_id):
        conn = get_connection()
        try:
            row = conn.execute(
                SELECT_TASK_QUERY + " WHERE tasks.id = ?",
                (task_id,),
            ).fetchone()
            return row_to_task(row)
        finally:
            conn.close()

    def get_task_by_id(self, task_id):
        return self.get_by_id(task_id)

    def get_user_categories(self, user_id):
        conn = get_connection()
        try:
            return conn.execute(
                """
                SELECT id, name
                FROM categories
                WHERE user_id = ?
                ORDER BY name
                """,
                (user_id,),
            ).fetchall()
        finally:
            conn.close()

    def category_belongs_to_user(self, category_id, user_id):
        conn = get_connection()
        try:
            row = conn.execute(
                """
                SELECT 1
                FROM categories
                WHERE id = ? AND user_id = ?
                """,
                (category_id, user_id),
            ).fetchone()
            return row is not None
        finally:
            conn.close()

    def update_task(self, task_id, creator_id, title, description, status, due_date, priority="Medium", category_id=None):
        conn = get_connection()
        try:
            cursor = conn.execute(
                """
                UPDATE tasks
                SET title = ?, description = ?, status = ?,
                    due_date = ?, priority = ?, category_id = ?
                WHERE id = ? AND creator_id = ?
                """,
                (
                    title,
                    description,
                    status,
                    due_date or None,
                    priority,
                    category_id,
                    task_id,
                    creator_id,
                ),
            )
            if cursor.rowcount > 0:
                self._log(
                    conn,
                    creator_id,
                    "UPDATE_TASK",
                    f"task_id={task_id}, title={title}, status={status}, due_date={due_date}",
                )
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    def update_task_status(self, task_id, creator_id, status):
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
            if cursor.rowcount > 0:
                self._log(
                    conn,
                    creator_id,
                    "UPDATE_STATUS",
                    f"task_id={task_id}, status={status}",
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
            if cursor.rowcount > 0:
                self._log(
                    conn,
                    creator_id,
                    "UPDATE_DUE_DATE",
                    f"task_id={task_id}, due_date={due_date}",
                )
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    def delete_task(self, task_id, creator_id):
        conn = get_connection()
        try:
            row = conn.execute(
                """
                SELECT title
                FROM tasks
                WHERE id = ? AND creator_id = ?
                """,
                (task_id, creator_id),
            ).fetchone()

            if row is None:
                return False

            cursor = conn.execute(
                """
                DELETE FROM tasks
                WHERE id = ? AND creator_id = ?
                """,
                (task_id, creator_id),
            )

            if cursor.rowcount > 0:
                self._log(
                    conn,
                    creator_id,
                    "DELETE_TASK",
                    f"task_id={task_id}, title={row['title']}",
                )

            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    def search_and_filter(self, user_id, query=None, status=None, category_id=None, priority=None, sort_by="due_date"):
        sql = SELECT_TASK_QUERY + " WHERE tasks.creator_id = ?"
        params = [user_id]

        if query and query.strip():
            like_pattern = f"%{query.strip()}%"
            sql += " AND (tasks.title LIKE ? OR tasks.description LIKE ?)"
            params.extend([like_pattern, like_pattern])

        if status and status != "All":
            sql += " AND tasks.status = ?"
            params.append(status)

        if category_id and str(category_id) != "All" and str(category_id).isdigit():
            sql += " AND tasks.category_id = ?"
            params.append(int(category_id))

        if priority and priority != "All":
            sql += " AND tasks.priority = ?"
            params.append(priority)

        sort_map = {
            "due_date": "tasks.due_date IS NULL, tasks.due_date ASC, tasks.id ASC",
            "created_at": "tasks.created_at DESC",
            "priority": """
                CASE tasks.priority
                    WHEN 'High' THEN 1
                    WHEN 'Medium' THEN 2
                    WHEN 'Low' THEN 3
                    ELSE 4
                END ASC
            """,
            "title": "tasks.title ASC",
        }

        sql += f" ORDER BY {sort_map.get(sort_by, sort_map['due_date'])}"

        conn = get_connection()
        try:
            rows = conn.execute(sql, params).fetchall()
            return [row_to_task(row) for row in rows]
        finally:
            conn.close()

    def search_by_keyword(self, user_id, keyword):
        return self.search_and_filter(user_id=user_id, query=keyword)
    def get_task_statistics(self, user_id):
        conn = get_connection()
        try:
            row = conn.execute(
                """
                SELECT COUNT(*) AS total,
                       COALESCE(SUM(status = 'Pending'), 0) AS pending,
                       COALESCE(SUM(status = 'In Progress'), 0) AS in_progress,
                       COALESCE(SUM(status = 'Completed'), 0) AS completed
                FROM tasks
                WHERE creator_id = ?
                """,
                (user_id,),
            ).fetchone()
            return {
                "total": row["total"],
                "pending": row["pending"],
                "in_progress": row["in_progress"],
                "completed": row["completed"],
            }
        finally:
            conn.close()