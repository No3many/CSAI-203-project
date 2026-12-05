"""Seed initial users and sample tasks for testing."""

from werkzeug.security import generate_password_hash
from database.db import get_connection, initialize_database


def seed_data():
    initialize_database()
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT OR IGNORE INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
            """,
            ("ahmed_test", generate_password_hash("Password123"), "Regular User"),
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
            """,
            ("other_user", generate_password_hash("Password123"), "Regular User"),
        )

        ahmed_id = conn.execute(
            "SELECT id FROM users WHERE username = ?", ("ahmed_test",)
        ).fetchone()["id"]
        other_id = conn.execute(
            "SELECT id FROM users WHERE username = ?", ("other_user",)
        ).fetchone()["id"]

        existing_count = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        if existing_count == 0:
            conn.executemany(
                """
                INSERT INTO tasks (creator_id, title, description, status, due_date, priority)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (ahmed_id, "Finish CSAI 203 Backend", "Implement edit, delete, and status routes", "Pending", "2026-12-10", "High"),
                    (ahmed_id, "Task To Be Deleted", "Sample task to test delete route", "In Progress", "2026-12-12", "Low"),
                    (other_id, "Other User Private Task", "Ahmed should get 403 when opening this", "Pending", "2026-12-15", "Medium"),
                ],
            )

        conn.commit()
        print("Seed data inserted successfully!")
    finally:
        conn.close()


if __name__ == "__main__":
    seed_data()