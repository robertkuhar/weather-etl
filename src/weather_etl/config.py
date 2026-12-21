"""Application settings, read from the environment (.env locally)."""

import os
from importlib.metadata import version

from dotenv import load_dotenv

load_dotenv()

APP_NAME = "weather-etl"
APP_VERSION = version(APP_NAME)
USER_AGENT = f"{APP_NAME}/{APP_VERSION} (https://github.com/robertkuhar/weather-etl)"


def database_url() -> str:
    """The libpq connection string for psycopg.

    DATABASE_URL uses SQLAlchemy's form (postgresql+psycopg://...) because Alembic reads it too;
    psycopg itself wants plain postgresql://..., so strip the driver suffix.
    """
    return os.environ["DATABASE_URL"].replace("postgresql+psycopg://", "postgresql://", 1)
