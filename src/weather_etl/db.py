"""Postgres connections (psycopg 3)."""

import psycopg

from weather_etl.config import database_url


def connect() -> psycopg.Connection:
    """Open a connection. Use as a context manager: `with connect() as conn: ...`"""
    return psycopg.connect(database_url())
