# weather-etl — Roadmap

A Python ETL pipeline that polls airport weather observations (METARs) from
aviationweather.gov every hour and lands them in Postgres using a
bronze / silver / gold layout, with Alembic for schema migrations.

**Goal:** learn idiomatic Python by building something real. Robert writes the
code; Claude explains, reviews, and suggests.

**First station:** `KELN`: Ellensburg Bowers Field (reports hourly at :53).

---

## Design decisions (settled up front)

| Topic | Decision | Why |
|---|---|---|
| Shape | One package, one CLI (`weather-etl`) with subcommands | Shared config/DB/logging; each stage re-runnable on its own |
| Layers | Postgres schemas `bronze`, `silver`, `gold` in one database | Same mental model as Snowflake/Databricks |
| Bronze | Append-only raw JSON (`JSONB`) + request metadata | Replay transforms without re-fetching |
| Silver | One row per (location, observed_at, source), metric units | Clean, deduplicated, typed |
| Gold | Aggregates (hourly/daily), views first, tables when needed | Cheap to change early on |
| Time | Always `timestamptz`, stored in UTC | No time-zone bugs |
| Locations | `silver.location` carries lat/lon from day one | Makes the later move to lat/lon-based sources additive, not a rewrite |
| Sources | Each source implements a common interface (`fetch`, `parse`) | Not bound to one provider |
| Migrations | Alembic, migrations written as SQL via `op.execute` | Versioned, reviewable schema evolution |

**Stack:** Python 3.12+, uv, httpx, psycopg 3, Alembic, pydantic, typer, pytest, ruff.

---

## Milestones

Each milestone = one branch + one PR into `main`. Each lists the Python ideas it teaches.

### M0: Repo and tooling
- `uv init`, `pyproject.toml`, `src/weather_etl/` layout, `.gitignore` (incl. `.idea/`, `.venv/`, `.env`)
- ruff (lint + format), pytest wired up, a trivial passing test
- Public GitHub repo, `main` protected, work on branches
- **Learn:** packaging, virtual envs, `src` layout, entry points (`[project.scripts]`)

### M1: Explore the source in a REPL
- Fetch `https://aviationweather.gov/api/data/metar?ids=KELN&format=json&hours=3` with httpx
- Inspect the JSON: which fields, types, units, what's missing when wind is calm, etc.
- Save a real response as `tests/fixtures/metar_keln.json`
- Also look at `/api/data/stationinfo?ids=KELN`
- **Learn:** httpx, `json`, dicts/lists, comprehensions, f-strings, the REPL as a tool

### M2: Postgres and the first migration
- Create the `weather` database and a role; `DATABASE_URL` in `.env` (never committed)
- `alembic init`; migration 0001 creates schemas `bronze`, `silver`, `gold` and `bronze.raw_response`
  (`id`, `source`, `location_key`, `request_url`, `fetched_at`, `http_status`, `payload JSONB`)
- Practice `alembic upgrade head` / `downgrade -1`
- **Learn:** psycopg 3, connections and context managers (`with`), env-based config

### M3: `ingest` → bronze
- `weather-etl ingest --station KELN [--station ...]`
- Define a `WeatherSource` `Protocol`; implement `AviationWeatherSource.fetch()`
- Timeouts, retries with backoff, logging instead of `print`
- **Learn:** typer CLI, `typing.Protocol`, exceptions, `logging`, modules and imports

### M4: Locations
- Migration 0002: `silver.location` (`id`, `icao`, `name`, `lat`, `lon`, `elevation_m`, `country`, `state`)
- `weather-etl location add KELN` populates it from `stationinfo`
- **Learn:** dataclasses vs. pydantic models, upserts (`ON CONFLICT`)

### M5: `transform` → silver
- Migration 0003: `silver.observation` with unique key `(location_id, observed_at, source)`
- `AviationWeatherSource.parse()` → list of pydantic `Observation` models
- Normalize units (knots → m/s, inHg/hPa, etc.), keep the raw METAR string
- Idempotent: re-running produces no duplicates; track which bronze rows were processed
- Unit tests against the saved fixture
- **Learn:** pydantic validation, `Optional`/`None` handling, pytest fixtures and parametrize

### M6: `aggregate` → gold
- Migration 0004: `gold.hourly_summary` and `gold.daily_summary` views
  (min/max/avg temp, max gust, precip, observation count)
- `weather-etl report --station KELN --days 7` prints a table
- **Learn:** SQL window functions and `date_trunc`, formatting output, `datetime`/`zoneinfo`

### M7: Run it on a schedule
- `weather-etl run` = ingest → transform → aggregate
- cron (or launchd) on the Mac, hourly, a few minutes after :53
- Lock so two runs can't overlap; log to a file; non-zero exit on failure
- **Learn:** process exit codes, file locks, operational thinking

### M8: Second source, lat/lon based
- Add a lat/lon source (NWS `api.weather.gov` or Open-Meteo) behind the same `WeatherSource` interface
- Migration to evolve `silver.location` / `silver.observation` as needed (e.g., locations without an ICAO code)
- Gold comparison: station readings vs. model data for the same place
- **Learn:** designing for extension, refactoring with tests as a safety net

### Stretch ideas
- Backfill command (`--hours 72`)
- Data-quality checks (gaps in hourly coverage, impossible values)
- Integration tests against a throwaway Postgres (testcontainers)
- More Kittitas County / Cascades stations
