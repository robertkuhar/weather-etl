# weather-etl

[![CI](https://github.com/robertkuhar/weather-etl/actions/workflows/ci.yml/badge.svg)](https://github.com/robertkuhar/weather-etl/actions/workflows/ci.yml)

## Summary

`weather-etl` records historical weather observations for Kittitas County, WA.
It polls airport weather reports (METARs) from
[aviationweather.gov](https://aviationweather.gov/data/api/) on a schedule and
loads them into Postgres as a bronze / silver / gold ETL pipeline:

- **bronze**: raw API responses, stored exactly as received
- **silver**: parsed, typed, deduplicated observations
- **gold**: hourly and daily summaries

Schema changes are managed with Alembic migrations. The first station is
**KELN** (Ellensburg Bowers Field).

This is also a project for learning idiomatic Python.

### aviationweather.gov API

The datasource for bronze is [aviationweather.gov Data API](https://aviationweather.gov/data/api/)

```
curl -s -A "weather-etl/0.1.0 (https://github.com/robertkuhar/weather-etl)" \
  "https://aviationweather.gov/api/data/metar?ids=KELN&format=json" | jq
[
  {
    "icaoId": "KELN",
    "receiptTime": "2026-12-19T02:56:33.357Z",
    "obsTime": 1797648780,
    "reportTime": "2026-12-19T03:00:00.000Z",
    "temp": 3.3,
    "dewp": 1.1,
    "wdir": 320,
    "wspd": 8,
    "visib": "10+",
    "altim": 1014,
    "slp": 1015.4,
    "qcField": 6,
    "presTend": -0.8,
    "pcp3hr": 0.005,
    "metarType": "METAR",
    "rawOb": "METAR KELN 190253Z AUTO 32008KT 10SM OVC100 03/01 A2994 RMK AO2 SLP154 60000 T00330011 58008",
    "lat": 47.0338,
    "lon": -120.5314,
    "elev": 532,
    "name": "Ellensburg/Bowers Fld, WA, US",
    "cover": "OVC",
    "clouds": [
      {
        "cover": "OVC",
        "base": 10000
      }
    ],
    "fltCat": "VFR"
  }
]
```

## Roadmap

The project is built in milestones, one branch and pull request each.
See [ROADMAP.md](ROADMAP.md) for the full plan.

**Current:** M0 (repo, tests, CI), M1 (API exploration, test fixture), M2 (Postgres
bootstrap, Alembic migrations, bronze schema) and M3 (`weather-etl ingest` into
bronze.raw_response, with backfill and multiple stations) are complete.
Next is M5 (with M4 folded in): transforming bronze into silver.

## Requirements

- [uv](https://docs.astral.sh/uv/), which installs the right Python version and
  all dependencies (on macOS: `brew install uv`)
- PostgreSQL 16 (tested; uses `JSONB` and generated columns)

## Database

### Setup

Run once, as a Postgres superuser, to create the `weather_etl` role and the `weather_etl` database:

```bash
./scripts/bootstrap_db.sh
cp .env.example .env    # then set the password you chose in DATABASE_URL
uv run alembic upgrade head
```

### Migrations

Schema changes are [Alembic](https://alembic.sqlalchemy.org/) migrations in `migrations/versions/`,
written as plain SQL via `op.execute`. Alembic reads the connection string from `DATABASE_URL`.

```bash
uv run alembic current                 # revision the database is at
uv run alembic history                 # all migrations, newest first
uv run alembic upgrade head            # apply everything pending
uv run alembic downgrade -1            # undo the most recent migration
```

Create a new migration (revision IDs are UTC timestamps, ISO 8601 basic format):

```bash
uv run alembic revision --rev-id "$(date -u +%Y%m%dT%H%M%SZ)" -m "short description"
```

Then fill in `upgrade()` and `downgrade()`. Conventions:

- One SQL statement per `op.execute` call.
- `downgrade()` reverses `upgrade()` exactly; test both before opening a PR.
- Never edit a migration that has been applied; add a new one.

## Build

```bash
uv sync
```

Creates `.venv/` with the Python version from `.python-version` and installs
the exact dependencies pinned in `uv.lock`.

## Test

```bash
uv run pytest -v           # unit tests
uv run ruff check          # lint
uv run ruff format --check # formatting (use `uv run ruff format` to fix)
```

CI runs the same checks on every pull request and on every push to `main`.

## Run

```bash
uv run weather-etl --help
uv run weather-etl ingest                         # default stations, last 2 hours
uv run weather-etl ingest -s KELN -s KYKM --hours 168   # backfill a week for two stations
```

## References

- [aviationweather.gov Data API](https://aviationweather.gov/data/api/): the data source
- [uv documentation](https://docs.astral.sh/uv/)
- [pytest documentation](https://docs.pytest.org/)
- [Ruff documentation](https://docs.astral.sh/ruff/)
- [Alembic documentation](https://alembic.sqlalchemy.org/)
- [psycopg 3 documentation](https://www.psycopg.org/psycopg3/docs/)
