
import sqlite3
from pathlib import Path


# Get the current database folder path
DATABASE_DIR = Path(__file__).resolve().parent

# Define database and schema file paths
DATABASE_PATH = DATABASE_DIR / "task_management.db"
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


# Connect to the database
def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    # Return rows as dictionaries-like objects
    connection.row_factory = sqlite3.Row

    # Enable foreign key relationships
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# Create database tables
def initialize_database():

    connection = get_connection()

    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as schema_file:

            schema = schema_file.read()

            connection.executescript(schema)

        connection.commit()

    finally:
        connection.close()


# Run this file directly to initialize the database
if __name__ == "__main__":

    initialize_database()

    print("Database initialized successfully!")
