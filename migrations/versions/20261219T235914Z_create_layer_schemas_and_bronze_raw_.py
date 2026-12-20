"""create layer schemas and bronze raw_response

Revision ID: 20261219T235914Z
Revises:
Create Date: 2026-12-19 15:59:14.913293

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "20261219T235914Z"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create the bronze/silver/gold schemas and the bronze landing table."""
    op.execute("CREATE SCHEMA bronze")
    op.execute("CREATE SCHEMA silver")
    op.execute("CREATE SCHEMA gold")

    op.execute(
        """
        CREATE TABLE bronze.raw_response
        (
            id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            source       text        NOT NULL,
            location_key text        NOT NULL,
            request_url  text        NOT NULL,
            fetched_at   timestamptz NOT NULL DEFAULT now(),
            http_status  integer     NOT NULL,
            payload      jsonb
        )
        """,
    )

    op.execute(
        """
        CREATE INDEX raw_response_source_location_fetched_idx
            ON bronze.raw_response (source, location_key, fetched_at)
        """,
    )

    op.execute(
        """
        COMMENT ON TABLE bronze.raw_response IS
            'Append-only API responses exactly as received. '
            'Never updated; silver is rebuilt from here.'
        """,
    )

    op.execute(
        """
        COMMENT ON COLUMN bronze.raw_response.payload IS
            'Response body as JSONB; NULL if the response was not JSON (e.g. an HTTP error page).'
        """,
    )


def downgrade() -> None:
    """Reverse of upgrade, in the opposite order."""
    op.execute("DROP TABLE bronze.raw_response")
    op.execute("DROP SCHEMA gold")
    op.execute("DROP SCHEMA silver")
    op.execute("DROP SCHEMA bronze")
