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

**Current:** M0 (repo, tests, CI) and M1 (API exploration, test fixture) are complete.
Next is M2: Postgres and the first Alembic migration.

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
