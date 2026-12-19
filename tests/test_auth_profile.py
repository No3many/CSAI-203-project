import os
import tempfile
import unittest
from pathlib import Path
from werkzeug.security import generate_password_hash
import database.db as db
from app import create_app


class AuthProfileTests(unittest.TestCase):

    def setUp(self):
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.path = path
        db.DATABASE_PATH = Path(path)
        db.initialize_database()
        conn = db.get_connection()
        pw = generate_password_hash("Password123")
        conn.execute(
            "INSERT INTO users (username, password_hash, role) VALUES ('admin1', ?, 'Administrator'), ('alice', ?, 'Regular User')",
            (pw, pw),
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

    def test_register_and_login_and_logout(self):
        r = self.client.post(
            "/register",
            data={"username": "bob_1", "password": "Password123", "confirm_password": "Password123"},
            follow_redirects=True,
        )
        self.assertIn(b"Registration successful", r.data)
        login = self.client.post(
            "/login",
            data={"username": "bob_1", "password": "Password123"},
            follow_redirects=True,
        )
        self.assertIn(b"Welcome, bob_1", login.data)
        out = self.client.get("/logout", follow_redirects=True)
        self.assertIn(b"logged out", out.data)

    def test_profile_update_username_and_password(self):
        self.login_as(2)
        r = self.client.post(
            "/profile",
            data={"username": "alice_new", "password": "NewPassword123", "confirm_password": "NewPassword123"},
            follow_redirects=True,
        )
        self.assertIn(b"Profile updated successfully", r.data)
        self.client.get("/logout")
        login = self.client.post(
            "/login",
            data={"username": "alice_new", "password": "NewPassword123"},
            follow_redirects=True,
        )
        self.assertIn(b"Welcome, alice_new", login.data)

    def test_profile_blocks_role_change(self):
        self.login_as(2)
        r = self.client.post(
            "/profile",
            data={"username": "alice", "role": "Administrator"},
            follow_redirects=True,
        )
        self.assertIn(b"not allowed to change your role", r.data)
        conn = db.get_connection()
        role = conn.execute("SELECT role FROM users WHERE id = 2").fetchone()[0]
        conn.close()
        self.assertEqual(role, "Regular User")

    def test_admin_logs_access_control(self):
        self.assertEqual(self.client.get("/admin/logs").status_code, 302)
        self.login_as(2)
        r_user = self.client.get("/admin/logs", follow_redirects=True)
        self.assertIn(b"Access denied", r_user.data)
        self.login_as(1)
        r_admin = self.client.get("/admin/logs")
        self.assertEqual(r_admin.status_code, 200)
        self.assertIn(b"System Activity Logs", r_admin.data)


if __name__ == "__main__":
    unittest.main()
