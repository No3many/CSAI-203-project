
from database.db import get_connection
from models.user import User


class UserRepository:

    # Create a new user
    def create_user(self, username, password_hash, role="Regular User"):

        connection = get_connection()

        try:
            cursor = connection.execute(
                """
                INSERT INTO users (username, password_hash, role)
                VALUES (?, ?, ?)
                """,
                (username, password_hash, role)
            )

            user_id = cursor.lastrowid
            connection.commit()

            return self.get_by_id(user_id)

        finally:
            connection.close()

    #  user by username
    def get_by_username(self, username):

        connection = get_connection()

        try:
            row = connection.execute(
                "SELECT * FROM users WHERE username = ?",
                (username,)
            ).fetchone()

            if row is None:
                return None

            return User(
                id=row["id"],
                username=row["username"],
                password_hash=row["password_hash"],
                role=row["role"],
                is_active=row["is_active"],
                created_at=row["created_at"]
            )

        finally:
            connection.close()

    #  user by ID
    def get_by_id(self, user_id):

        connection = get_connection()

        try:
            row = connection.execute(
                "SELECT * FROM users WHERE id = ?",
                (user_id,)
            ).fetchone()

            if row is None:
                return None

            return User(
                id=row["id"],
                username=row["username"],
                password_hash=row["password_hash"],
                role=row["role"],
                is_active=row["is_active"],
                created_at=row["created_at"]
            )

        finally:
            connection.close()

    # Update account status
    def update_active_status(self, user_id, is_active):

        connection = get_connection()

        try:
            connection.execute(
                "UPDATE users SET is_active = ? WHERE id = ?",
                (int(is_active), user_id)
            )

            connection.commit()

        finally:
            connection.close()

        ### Update user profile
    def update_profile(self, user_id, username, password_hash=None):

        connection = get_connection()

        try:
            if password_hash:
                connection.execute(
                    """
                    UPDATE users
                    SET username = ?, password_hash = ?
                    WHERE id = ?
                    """,
                    (username, password_hash, user_id)
                )

            else:
                connection.execute(
                    """
                    UPDATE users
                    SET username = ?
                    WHERE id = ?
                    """,
                    (username, user_id)
                )

            connection.commit()

        finally:
            connection.close()

            
        # Get all registered users
    def get_all_users(self):

        connection = get_connection()

        try:
            rows = connection.execute(
                "SELECT * FROM users ORDER BY id"
            ).fetchall()

            users = []

            for row in rows:
                user = User(
                    id=row["id"],
                    username=row["username"],
                    password_hash=row["password_hash"],
                    role=row["role"],
                    is_active=row["is_active"],
                    created_at=row["created_at"]
                )

                users.append(user)

            return users

        finally:
            connection.close()        
