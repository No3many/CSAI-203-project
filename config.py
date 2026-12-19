
"""Application configuration."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"


class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "change-this-before-deployment"
    )

    DATABASE_PATH = DATABASE_DIR / "task_management.db"
    DEBUG = False
    TESTING = False


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    DEBUG = True

    # Separate database for testing
    DATABASE_PATH = DATABASE_DIR / "test_task_management.db"


class ProductionConfig(Config):
    DEBUG = False


configurations = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
