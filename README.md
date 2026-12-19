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

## Roadmap

The project is built in milestones, one branch and pull request each.
See [ROADMAP.md](ROADMAP.md) for the full plan.

**Current:** M0 (repo, tests and CI) is complete. Next is M1: exploring the
aviationweather.gov API.

## Requirements

- [uv](https://docs.astral.sh/uv/), which installs the right Python version and
  all dependencies (on macOS: `brew install uv`)
- Postgres, from milestone M2 onward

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
uv run weather-etl
```

## References

- [aviationweather.gov Data API](https://aviationweather.gov/data/api/): the data source
- [uv documentation](https://docs.astral.sh/uv/)
- [pytest documentation](https://docs.pytest.org/)
- [Ruff documentation](https://docs.astral.sh/ruff/)
- [Alembic documentation](https://alembic.sqlalchemy.org/)
- [psycopg 3 documentation](https://www.psycopg.org/psycopg3/docs/)
