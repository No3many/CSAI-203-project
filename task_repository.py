from database.db import get_connection


class TaskRepository:
    def search_and_filter(
        self,
        user_id,
        query=None,
        status=None,
        category_id=None,
        priority=None,
        sort_by="due_date",
    ):
        sql = """
            SELECT id, creator_id, assignee_id, category_id, title, description,
                   status, due_date, priority, created_at
            FROM tasks
            WHERE creator_id = ?
        """
        params = [user_id]

        if query and query.strip():
            like_pattern = f"%{query.strip()}%"
            sql += " AND (title LIKE ? OR description LIKE ?)"
            params.extend([like_pattern, like_pattern])

        if status and status != "All":
            sql += " AND status = ?"
            params.append(status)

        if category_id and category_id != "All":
            sql += " AND category_id = ?"
            params.append(category_id)

        if priority and priority != "All":
            sql += " AND priority = ?"
            params.append(priority)

        sort_map = {
            "due_date": "due_date ASC",
            "created_at": "created_at DESC",
            "priority": """
                CASE priority
                    WHEN 'High' THEN 1
                    WHEN 'Medium' THEN 2
                    WHEN 'Low' THEN 3
                    ELSE 4
                END ASC
            """,
            "title": "title ASC",
        }
        order_clause = sort_map.get(sort_by, "due_date ASC")
        sql += f" ORDER BY {order_clause}"

        conn = get_connection()
        try:
            rows = conn.execute(sql, params).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def search_by_keyword(self, user_id, keyword):
        return self.search_and_filter(user_id=user_id, query=keyword)