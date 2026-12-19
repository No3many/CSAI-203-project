"""Member 2 tests. Run from the project root:  python -m unittest tests.test_tasks"""
import os
import tempfile
import unittest
from pathlib import Path

import database.db as db
from app import create_app


class TaskTests(unittest.TestCase):

    def setUp(self):
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.path = path
        db.DATABASE_PATH = Path(path)          # use a temp database
        db.initialize_database()

        conn = db.get_connection()
        conn.execute("INSERT INTO users (username, password_hash) VALUES ('alice','x'),('bob','x')")
        conn.execute("INSERT INTO categories (user_id, name) VALUES (1,'Work'),(2,'Home')")
        conn.commit()
        conn.close()

        app = create_app("testing", {"DATABASE_PATH": self.path})
        app.config["TESTING"] = True
        self.client = app.test_client()

    def tearDown(self):
        os.remove(self.path)

    def login_as(self, user_id):
        with self.client.session_transaction() as s:
            s["user_id"] = user_id

    def create(self, **overrides):
        data = dict(title="Task 1", description="d", due_date="2026-12-31",
                    priority="High", category_id="")
        data.update(overrides)
        return self.client.post("/tasks/new", data=data, follow_redirects=True)

    def count_tasks(self):
        conn = db.get_connection()
        n = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        conn.close()
        return n

    def test_login_required(self):
        for url in ("/tasks", "/tasks/new", "/tasks/1"):
            self.assertEqual(self.client.get(url).status_code, 302)

    def test_create_and_list(self):
        self.login_as(1)
        r = self.create(category_id="1")
        self.assertIn(b"Task created successfully", r.data)
        self.assertIn(b"Task 1", r.data)
        conn = db.get_connection()
        row = conn.execute("SELECT * FROM tasks").fetchone()
        log = conn.execute("SELECT * FROM activity_logs").fetchone()
        conn.close()
        self.assertEqual((row["creator_id"], row["status"], row["priority"]), (1, "Pending", "High"))
        self.assertEqual((log["user_id"], log["action"]), (1, "CREATE_TASK"))

    def test_validation(self):
        self.login_as(1)
        cases = [(dict(title=""), b"Title is required"),
                 (dict(due_date="31-12-2026"), b"Due date is not valid"),
                 (dict(priority="Urgent"), b"valid priority"),
                 (dict(category_id="abc"), b"Invalid category")]
        for overrides, msg in cases:
            self.assertIn(msg, self.create(**overrides).data)
        self.assertEqual(self.count_tasks(), 0)

    def test_due_date_required(self):
        self.login_as(1)
        self.assertIn(b"Due date is required", self.create(due_date="").data)
        self.assertEqual(self.count_tasks(), 0)

    def test_other_users_category_rejected(self):
        self.login_as(1)
        self.assertIn(b"Invalid category", self.create(category_id="2").data)

    def test_owner_comes_from_session_not_form(self):
        self.login_as(1)
        self.create(creator_id="2")
        conn = db.get_connection()
        owner = conn.execute("SELECT creator_id FROM tasks").fetchone()[0]
        conn.close()
        self.assertEqual(owner, 1)

    def test_list_shows_only_own_tasks(self):
        self.login_as(1); self.create(title="alice-task")
        self.login_as(2); self.create(title="bob-task")
        r = self.client.get("/tasks")
        self.assertIn(b"bob-task", r.data)
        self.assertNotIn(b"alice-task", r.data)

    def test_details_and_ownership(self):
        self.login_as(1); self.create(title="secret")
        self.assertIn(b"secret", self.client.get("/tasks/1").data)
        self.login_as(2)
        for url in ("/tasks/1", "/tasks/999"):
            r = self.client.get(url, follow_redirects=True)
            self.assertIn(b"Task not found", r.data)
            self.assertNotIn(b"secret", r.data)


if __name__ == "__main__":
    unittest.main()
