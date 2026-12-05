from database.db import get_connection


class CategoryRepository:
    def list_for_user(self, user_id):
        conn = get_connection()
        try:
            cursor = conn.execute(
                """
                SELECT id, user_id, name, description
                FROM categories
                WHERE user_id = ?
                ORDER BY name ASC
                """,
                (user_id,),
            )
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def get_by_user(self, user_id):
        return self.list_for_user(user_id)

    def get_by_id_for_user(self, category_id, user_id):
        conn = get_connection()
        try:
            cursor = conn.execute(
                """
                SELECT id, user_id, name, description
                FROM categories
                WHERE id = ? AND user_id = ?
                """,
                (category_id, user_id),
            )
            row = cursor.fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def add(self, user_id, name, description=None):
        conn = get_connection()
        try:
            cursor = conn.execute(
                """
                INSERT INTO categories (user_id, name, description)
                VALUES (?, ?, ?)
                """,
                (user_id, name, description),
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    def create(self, user_id, name, description=None):
        return self.add(user_id, name, description)

    def delete_for_user(self, category_id, user_id):
        conn = get_connection()
        try:
            cursor = conn.execute(
                """
                DELETE FROM categories
                WHERE id = ? AND user_id = ?
                """,
                (category_id, user_id),
            )
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    def delete(self, category_id, user_id):
        return self.delete_for_user(category_id, user_id)