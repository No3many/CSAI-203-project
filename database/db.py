import sqlite3
import threading
from pathlib import Path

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

    def get_connection(self):
        connection = sqlite3.connect(DATABASE_PATH)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize_database(self):
        connection = self.get_connection()
        try:
            with open(SCHEMA_PATH, "r", encoding="utf-8") as schema_file:
                connection.executescript(schema_file.read())
            connection.commit()
        finally:
            connection.close()


db_manager = DatabaseConnection()


def get_connection():
    return db_manager.get_connection()


def initialize_database():
    return db_manager.initialize_database()


if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully!")
