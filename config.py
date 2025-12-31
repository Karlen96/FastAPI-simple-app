import os
from functools import lru_cache
from getpass import getuser


# Get current system user (works on macOS/Linux)
_DEFAULT_DB_USER = os.getenv("DB_USER", getuser())


class Settings:
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        f"postgresql+psycopg://{_DEFAULT_DB_USER}@localhost:5432/example_prod"
    )
    DATABASE_NAME = os.getenv("DATABASE_NAME", "example_prod")
    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")


class DevSettings(Settings):
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        f"postgresql+psycopg://{_DEFAULT_DB_USER}@localhost:5432/example_dev"
    )
    DATABASE_NAME = os.getenv("DATABASE_NAME", "example_dev")
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")


class TestSettings(Settings):
    """Test settings class"""
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        f"postgresql+psycopg://{_DEFAULT_DB_USER}@localhost:5432/example_test"
    )
    DATABASE_NAME = os.getenv("DATABASE_NAME", "example_test")
    SECRET_KEY = os.getenv("SECRET_KEY", "test-secret-key")


@lru_cache
def get_settings():
    """Return settings based on ENV variable"""
    env = os.getenv("ENV", "dev")
    if env == "test":
        return TestSettings()
    if env == "dev":
        return DevSettings()
    return Settings()
