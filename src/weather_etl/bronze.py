"""Bronze layer: land raw API responses exactly as received."""

from dataclasses import dataclass

import psycopg
from psycopg.types.json import Jsonb


@dataclass(frozen=True)
class RawResponse:
    """One HTTP response from a source, before any interpretation."""

    source: str
    location_key: str
    request_url: str
    http_status: int
    payload: object | None  # parsed JSON, or None if the body wasn't JSON


INSERT_SQL = """
             INSERT INTO bronze.raw_response (source, location_key, request_url, http_status, payload)
             VALUES (%s, %s, %s, %s, %s)
             RETURNING id \
             """


def insert_raw_response(conn: psycopg.Connection, raw: RawResponse) -> int:
    """Insert one raw response; return its new bronze id."""
    payload = Jsonb(raw.payload) if raw.payload is not None else None
    row = conn.execute(
        INSERT_SQL,
        (raw.source, raw.location_key, raw.request_url, raw.http_status, payload),
    ).fetchone()
    return row[0]
