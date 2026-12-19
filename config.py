
"""Application configuration."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "database" / "task_management.db"
SECRET_KEY = os.environ.get(
    "SECRET_KEY", "change-this-before-deployment"
)


class Config:
    SECRET_KEY = SECRET_KEY
    DATABASE_PATH = DATABASE_PATH
    TESTING = False


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    DATABASE_PATH = BASE_DIR / "database" / "test_task_management.db"


class ProductionConfig(Config):
    DEBUG = False


configurations = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
