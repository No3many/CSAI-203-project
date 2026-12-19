"""Member 4 tests (categories, priorities, search/filter, admin user management).
Run from the project root:  python -m unittest tests.test_organization_admin"""
import os
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

import database.db as db
from app import create_app


class OrganizationAdminTests(unittest.TestCase):

    def setUp(self):
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.path = path
        db.DATABASE_PATH = Path(path)          # use a temp database
        db.initialize_database()

        conn = db.get_connection()
        pw = generate_password_hash("Password123")
        conn.execute(
            "INSERT INTO users (username, password_hash, role) VALUES "
            "('admin1', ?, 'Administrator'), ('alice', ?, 'Regular User'), ('bob', ?, 'Regular User')",
            (pw, pw, pw),
        )
        conn.execute("INSERT INTO categories (user_id, name) VALUES (2,'Work'),(3,'Home')")
        conn.execute(
            "INSERT INTO tasks (creator_id, title, description, priority) VALUES "
            "(2,'Write report','for class','High'),"
            "(2,'Buy milk','groceries','Low')"
        )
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

    def get_user(self, user_id):
        conn = db.get_connection()
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        conn.close()
        return row

    # ---- Categories (FR-10) ----
    def test_create_category(self):
        self.login_as(2)
        r = self.client.post("/categories", data={"name": "Study", "description": "x"}, follow_redirects=True)
        self.assertIn(b"Category created successfully", r.data)

    def test_empty_category_name_rejected(self):
        self.login_as(2)
        r = self.client.post("/categories", data={"name": "   "}, follow_redirects=True)
        self.assertIn(b"Category name is required", r.data)

    def test_cannot_delete_other_users_category(self):
        self.login_as(2)  # alice tries to delete bob's category (id 2)
        r = self.client.post("/categories/2/delete", follow_redirects=True)
        self.assertIn(b"Category not found", r.data)

    # ---- Search & filter (FR-11 / FR-12) ----
    def test_search_by_keyword(self):
        self.login_as(2)
        r = self.client.get("/tasks?q=report")
        self.assertIn(b"Write report", r.data)
        self.assertNotIn(b"Buy milk", r.data)

    def test_filter_by_priority(self):
        self.login_as(2)
        r = self.client.get("/tasks?priority=Low")
        self.assertIn(b"Buy milk", r.data)
        self.assertNotIn(b"Write report", r.data)

    # ---- Admin user management (FR-19) ----
    def test_regular_user_cannot_open_admin_users(self):
        self.login_as(2)
        r = self.client.get("/admin/users")
        self.assertEqual(r.status_code, 302)

    def test_admin_can_deactivate_and_activate_user(self):
        self.login_as(1)
        self.client.post("/admin/users/2/toggle-status")
        self.assertEqual(self.get_user(2)["is_active"], 0)
        self.client.post("/admin/users/2/toggle-status")
        self.assertEqual(self.get_user(2)["is_active"], 1)

    def test_deactivated_user_cannot_login(self):
        self.login_as(1)
        self.client.post("/admin/users/2/toggle-status")
        other = create_app("testing", {"DATABASE_PATH": self.path}).test_client()
        r = other.post("/login", data={"username": "alice", "password": "Password123"}, follow_redirects=True)
        self.assertIn(b"deactivated", r.data)

    def test_admin_cannot_deactivate_admin(self):
        self.login_as(1)
        self.client.post("/admin/users/1/toggle-status")
        self.assertEqual(self.get_user(1)["is_active"], 1)

    def test_toggle_is_logged(self):
        self.login_as(1)
        self.client.post("/admin/users/3/toggle-status")
        conn = db.get_connection()
        row = conn.execute("SELECT * FROM activity_logs ORDER BY id DESC LIMIT 1").fetchone()
        conn.close()
        self.assertEqual(row["action"], "DEACTIVATE_USER")
        self.assertEqual(row["user_id"], 1)


if __name__ == "__main__":
    unittest.main()