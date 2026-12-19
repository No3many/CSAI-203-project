import os
import tempfile
import unittest
from pathlib import Path
import database.db as db
from app import create_app


class TaskWriteTests(unittest.TestCase):

    def setUp(self):
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.path = path
        db.DATABASE_PATH = Path(path)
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

    def create(self):
        return self.client.post(
            "/tasks/new",
            data=dict(title="Task 1", description="d", due_date="2026-12-31", priority="High", category_id="1"),
            follow_redirects=True,
        )

    def get_task(self, task_id):
        conn = db.get_connection()
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        conn.close()
        return row

    def last_log(self):
        conn = db.get_connection()
        row = conn.execute("SELECT * FROM activity_logs ORDER BY id DESC LIMIT 1").fetchone()
        conn.close()
        return row

    def test_edit_task_and_log(self):
        self.login_as(1)
        self.create()
        r = self.client.post(
            "/tasks/1/edit",
            data=dict(title="Updated", description="new", status="In Progress", due_date="2027-01-15", priority="Low", category_id="1"),
            follow_redirects=True,
        )
        self.assertIn(b"Task updated successfully.", r.data)
        row = self.get_task(1)
        self.assertEqual((row["title"], row["status"], row["due_date"], row["priority"]), ("Updated", "In Progress", "2027-01-15", "Low"))
        self.assertEqual(self.last_log()["action"], "UPDATE_TASK")

    def test_edit_task_validation(self):
        self.login_as(1)
        self.create()
        base = dict(title="Task 1", description="d", status="Pending", due_date="2026-12-31", priority="High", category_id="1")
        cases = [
            (dict(title=""), b"Task title is required."),
            (dict(due_date=""), b"Please select a due date."),
            (dict(due_date="31-12-2026"), b"Invalid date format. Please use YYYY-MM-DD."),
            (dict(status="Done"), b"Invalid task status."),
            (dict(priority="Urgent"), b"Invalid task priority."),
            (dict(category_id="2"), b"Invalid category."),
        ]
        for change, msg in cases:
            payload = dict(base, **change)
            self.assertIn(msg, self.client.post("/tasks/1/edit", data=payload).data)

    def test_update_status_and_log(self):
        self.login_as(1)
        self.create()
        r = self.client.post("/tasks/1/status", data={"status": "Completed"}, follow_redirects=True)
        self.assertIn(b"Task status updated.", r.data)
        self.assertEqual(self.get_task(1)["status"], "Completed")
        self.assertEqual(self.last_log()["action"], "UPDATE_STATUS")

    def test_update_due_date_and_log(self):
        self.login_as(1)
        self.create()
        bad = self.client.post("/tasks/1/due-date", data={"due_date": ""}, follow_redirects=True)
        self.assertIn(b"Please select a due date.", bad.data)
        self.assertEqual(self.get_task(1)["due_date"], "2026-12-31")
        bad_fmt = self.client.post("/tasks/1/due-date", data={"due_date": "31-12-2026"}, follow_redirects=True)
        self.assertIn(b"Invalid date format. Please use YYYY-MM-DD.", bad_fmt.data)
        good = self.client.post("/tasks/1/due-date", data={"due_date": "2027-02-01"}, follow_redirects=True)
        self.assertIn(b"Due date updated.", good.data)
        self.assertEqual(self.get_task(1)["due_date"], "2027-02-01")
        self.assertEqual(self.last_log()["action"], "UPDATE_DUE_DATE")

    def test_delete_task_and_log(self):
        self.login_as(1)
        self.create()
        r = self.client.post("/tasks/1/delete", follow_redirects=True)
        self.assertIn(b"Task deleted successfully.", r.data)
        self.assertIsNone(self.get_task(1))
        self.assertEqual(self.last_log()["action"], "DELETE_TASK")

    def test_ownership_blocked(self):
        self.login_as(1)
        self.create()
        self.login_as(2)
        self.assertEqual(self.client.get("/tasks/1/edit").status_code, 403)
        self.assertEqual(self.client.post("/tasks/1/edit", data=dict(title="X", status="Completed", due_date="2027-01-01", priority="Low")).status_code, 403)
        self.assertEqual(self.client.post("/tasks/1/status", data={"status": "Completed"}).status_code, 403)
        self.assertEqual(self.client.post("/tasks/1/due-date", data={"due_date": "2027-01-01"}).status_code, 403)
        self.assertEqual(self.client.post("/tasks/1/delete").status_code, 403)

    def test_missing_task_404(self):
        self.login_as(1)
        self.assertEqual(self.client.get("/tasks/999/edit").status_code, 404)
        self.assertEqual(self.client.post("/tasks/999/status", data={"status": "Completed"}).status_code, 404)
        self.assertEqual(self.client.post("/tasks/999/due-date", data={"due_date": "2027-01-01"}).status_code, 404)
        self.assertEqual(self.client.post("/tasks/999/delete").status_code, 404)


if __name__ == "__main__":
    unittest.main()
