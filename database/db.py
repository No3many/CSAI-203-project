
import sqlite3
import threading
from pathlib import Path

from flask import current_app, has_app_context


DATABASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = DATABASE_DIR / "task_management.db"
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


class DatabaseConnection:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def get_connection(self, database_path=None):
        if database_path is None:
            if has_app_context():
                database_path = current_app.config["DATABASE_PATH"]
            else:
                database_path = DATABASE_PATH

        path = Path(database_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        connection = sqlite3.connect(path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")

        return connection

    def initialize_database(self, database_path=None):
        connection = self.get_connection(database_path)

        try:
            with open(SCHEMA_PATH, "r", encoding="utf-8") as schema_file:
                connection.executescript(schema_file.read())

            connection.commit()
        finally:
            connection.close()


db_manager = DatabaseConnection()


def get_connection(database_path=None):
    return db_manager.get_connection(database_path)


def initialize_database(database_path=None):
    return db_manager.initialize_database(database_path)


if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully!")
