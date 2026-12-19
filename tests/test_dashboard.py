"""Member 2 tests for FR-17 (Dashboard Statistics).
Run from the project root:  python -m unittest tests.test_dashboard"""
import os
import re
import tempfile
import unittest
from pathlib import Path

import database.db as db
from app import create_app
from repositories.task_repository import TaskRepository


class DashboardTests(unittest.TestCase):

    def setUp(self):
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.path = path
        db.DATABASE_PATH = Path(path)          # use a temp database
        db.initialize_database()

        conn = db.get_connection()
        conn.execute("INSERT INTO users (username, password_hash) VALUES ('alice','x'),('bob','x')")
        conn.commit()
        conn.close()

        app = create_app("testing", {"DATABASE_PATH": self.path})
        app.config["TESTING"] = True
        self.client = app.test_client()
        self.repo = TaskRepository()

    def tearDown(self):
        os.remove(self.path)

    def login_as(self, user_id):
        with self.client.session_transaction() as s:
            s["user_id"] = user_id

    def add_task(self, user_id, status="Pending"):
        conn = db.get_connection()
        conn.execute(
            "INSERT INTO tasks (creator_id, title, status) VALUES (?, 'T', ?)",
            (user_id, status),
        )
        conn.commit()
        conn.close()

    # ---- repository ----

    def test_statistics_for_user_without_tasks(self):
        self.assertEqual(
            self.repo.get_task_statistics(1),
            {"total": 0, "pending": 0, "in_progress": 0, "completed": 0},
        )

    def test_statistics_count_each_status(self):
        for status in ("Pending", "Pending", "In Progress", "Completed", "Completed", "Completed"):
            self.add_task(1, status)
        self.assertEqual(
            self.repo.get_task_statistics(1),
            {"total": 6, "pending": 2, "in_progress": 1, "completed": 3},
        )

    def test_statistics_count_only_own_tasks(self):
        self.add_task(1, "Pending")
        self.add_task(1, "Completed")
        self.add_task(2, "Completed")
        self.add_task(2, "Completed")
        self.assertEqual(self.repo.get_task_statistics(1)["total"], 2)
        self.assertEqual(self.repo.get_task_statistics(2)["completed"], 2)
        self.assertEqual(self.repo.get_task_statistics(1)["completed"], 1)

    # ---- page ----

    def test_dashboard_requires_login(self):
        self.assertEqual(self.client.get("/dashboard").status_code, 302)

    def test_dashboard_empty_state(self):
        self.login_as(1)
        r = self.client.get("/dashboard")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"You have no tasks yet", r.data)

    def test_dashboard_shows_the_numbers(self):
        self.login_as(1)
        for status in ("Pending", "Pending", "Completed"):
            self.add_task(1, status)
        self.add_task(2, "In Progress")          # someone else's task
        html = self.client.get("/dashboard").get_data(as_text=True)
        # Total, Pending, In Progress, Completed
        self.assertRegex(html, r"<td>3</td>\s*<td>2</td>\s*<td>0</td>\s*<td>1</td>")
        self.assertNotIn("You have no tasks yet", html)


if __name__ == "__main__":
    unittest.main()