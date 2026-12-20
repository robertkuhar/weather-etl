# CLAUDE.md

Context for Claude (in any tool) working in this repository.

## What this project is

`weather-etl` polls airport weather observations (METARs) from aviationweather.gov
on a schedule and lands them in Postgres as a bronze / silver / gold ETL pipeline,
with Alembic schema migrations. See `ROADMAP.md` for the milestone plan.

**This is a learning project.** Robert is an experienced engineer (Java, Clojure)
learning idiomatic Python by building this.

## How to help

- **Robert writes the code.** Explain idioms, review diffs, answer questions, and
  suggest approaches. Don't write whole features or milestones unless he asks.
  Small snippets to illustrate a point are fine; boilerplate/config (CI, tool
  settings) can be provided directly.
- When something in Python differs from Java/Clojure, say so and explain the
  Pythonic way.
- Keep the repo IDE-independent: `.idea/` is never committed. The command line
  (`uv run ...`) and CI are the source of truth for running things.
- Give dates/times in ISO 8601 with seconds and UTC offset,
  e.g. `2026-12-18T07:53:00-08:00`.

## Workflow

- GitHub: `robertkuhar/weather-etl` (public). After the initial bootstrap commit,
  all work happens on branches and merges to `main` via PR; only Robert merges.
- One milestone = one branch + one PR.
- GitHub Actions (`.github/workflows/ci.yml`) runs ruff and pytest on every push
  and PR.

## Stack

Python (version in `.python-version`), uv, httpx, psycopg 3, Alembic, pydantic,
typer, pytest, ruff. Postgres runs locally on Robert's Mac.

Common commands:

```bash
uv sync                  # install deps into .venv
uv run pytest            # tests
uv run ruff check        # lint
uv run ruff format       # format
uv run weather-etl       # run the CLI
```

## Architecture decisions (settled)

- **Shape:** one package (`src/weather_etl/`), one CLI `weather-etl` with
  subcommands: `ingest` (→ bronze), `transform` (→ silver), `aggregate` (→ gold),
  `run` (all three; what cron calls), plus `report`.
- **Layers** are Postgres schemas in one database:
  - **bronze**: append-only raw API responses as `JSONB`, plus source, location
    key, request URL, `fetched_at`, HTTP status. Never updated or cleaned.
    Exists so transforms can be replayed without re-fetching.
  - **silver**: typed, validated, deduplicated. `silver.observation` has one row
    per `(location_id, observed_at, source)` (unique key). `silver.location`
    holds station metadata including lat/lon/elevation.
  - **gold**: aggregates (hourly/daily summaries) shaped around questions.
    Views first; tables only if needed.
  - Each layer must be fully rebuildable from the one before it.
- **Units:** silver stores what the source measured (metric/aviation units).
  Column names carry the unit: `temp_c`, `dewp_c`, `wind_speed_kt`,
  `visibility_mi`, `altimeter_hpa`, `elevation_m`. Convenience conversions
  (e.g. `temp_f`) are Postgres **generated columns**, never written by Python.
- **Time:** always `timestamptz`, stored in UTC. Use the METAR `obsTime`
  (Unix epoch seconds) as `observed_at`, not `reportTime` (rounded to the hour).
- **Sources** implement a common interface (`typing.Protocol` with `fetch` and
  `parse`) so the pipeline isn't bound to one provider. A lat/lon-based source
  (NWS or Open-Meteo) is planned later (ROADMAP M8).
- **Migrations:** Alembic, written as SQL via `op.execute` (one statement per call).
  Revision IDs are UTC timestamps in ISO 8601 basic format; create new ones with
  `uv run alembic revision --rev-id "$(date -u +%Y%m%dT%H%M%SZ)" -m "description"`.
  The database URL comes from `DATABASE_URL` (loaded from `.env` in `migrations/env.py`).
  Never edit a migration that has been applied; add a new one.
- **Secrets and config:** `DATABASE_URL` (and any contact details) live in
  `.env`, which is never committed.

## Data source: aviationweather.gov

- No API key. Send a User-Agent identifying the app, e.g.
  `weather-etl/0.1 (+https://github.com/robertkuhar/weather-etl)`.
- Latest METAR: `https://aviationweather.gov/api/data/metar?ids=KELN&format=json`
  (`ids` is comma-separated; `hours=N` returns the last N hours).
- Station info: `https://aviationweather.gov/api/data/stationinfo?ids=KELN&format=json`.
- First station: **KELN**, Ellensburg Bowers Field, WA (reports hourly at :53).
- METAR JSON units: `temp`/`dewp` °C; `wspd` knots; `visib` statute miles;
  `altim`/`slp` hPa; `elev` meters; cloud bases feet. Each METAR also includes
  `lat`, `lon`, `elev`, `name`, and the raw report in `rawOb` (keep it in silver).
