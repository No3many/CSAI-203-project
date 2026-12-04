"""Application configuration."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "database" / "task_management.db"
SECRET_KEY = "change-this-before-deployment"
