# weather-etl — Roadmap

A Python ETL pipeline that polls airport weather observations (METARs) from
aviationweather.gov every hour and lands them in Postgres using a
bronze / silver / gold layout, with Alembic for schema migrations.

**Goal:** learn idiomatic Python by building something real. Robert writes the
code; Claude explains, reviews, and suggests.

**First station:** `KELN`: Ellensburg Bowers Field (reports hourly at :53).

## Status

- **Done:** M0 (repo, tests, CI), M1 (API explored; a week of KELN data saved as a test fixture),
  M2 (Postgres bootstrap, Alembic, bronze schema), M3 (`weather-etl ingest` into bronze)
- **Target for Monday 2026-12-21:** M5 (with M4 folded in), M6, M7
- **After that:** M8 and the stretch ideas

---

## Design decisions (settled up front)

| Topic | Decision | Why |
|---|---|---|
| Shape | One package, one CLI (`weather-etl`) with subcommands | Shared config/DB/logging; each stage re-runnable on its own |
| Layers | Postgres schemas `bronze`, `silver`, `gold` in one database | Same mental model as Snowflake/Databricks |
| Bronze | Append-only raw JSON (`JSONB`) + request metadata | Replay transforms without re-fetching |
| Silver | One row per (location, observed_at, source); source units, unit in column names | Clean, deduplicated, typed |
| Gold | Aggregates (hourly/daily), views first, tables when needed | Cheap to change early on |
| Time | Always `timestamptz`, stored in UTC | No time-zone bugs |
| Locations | `silver.location` carries lat/lon from day one | Makes the later move to lat/lon-based sources additive, not a rewrite |
| Sources | Each source implements a common interface (`fetch`, `parse`) | Not bound to one provider |
| Migrations | Alembic, migrations written as SQL via `op.execute`; revision IDs are UTC timestamps (ISO 8601 basic, e.g. `20261219T235914Z`) | Versioned, reviewable schema evolution; IDs don't collide across branches |

**Stack:** Python 3.15, uv, httpx, psycopg 3, Alembic, pydantic, typer, pytest, ruff.

---

## Milestones

Each milestone = one branch + one PR into `main`. Each lists the Python ideas it teaches.

### M0: Repo and tooling
- `uv init`, `pyproject.toml`, `src/weather_etl/` layout, `.gitignore` (incl. `.idea/`, `.venv/`, `.env`)
- ruff (lint + format), pytest wired up, a trivial passing test
- Public GitHub repo, `main` protected, work on branches
- **Learn:** packaging, virtual envs, `src` layout, entry points (`[project.scripts]`)

### M1: Explore the source in a REPL
- Fetch `https://aviationweather.gov/api/data/metar?ids=KELN&format=json&hours=168` with httpx
- Inspect the JSON: which fields, types, units, what's missing when wind is calm, etc.
- Save a real response as `tests/fixtures/metar_keln.json`
- Also looked at `/api/data/stationinfo?ids=KELN` (optional: adds state, country, IATA/FAA codes)
- **Learn:** httpx, `json`, dicts/lists, comprehensions, f-strings, the REPL as a tool

### M2: Postgres and the first migration
- `scripts/bootstrap_db.sh` (run once as a superuser) creates the `weather_etl` role and database;
  `DATABASE_URL` in `.env` (never committed; `.env.example` is the template)
- `alembic init`; the first migration creates schemas `bronze`, `silver`, `gold` and `bronze.raw_response`
  (`id`, `source`, `location_key`, `request_url`, `fetched_at`, `http_status`, `payload JSONB`)
- Practice `alembic upgrade head` / `downgrade -1`
- **Learn:** psycopg 3, connections and context managers (`with`), env-based config

### M3: `ingest` → bronze
- `weather-etl ingest --station KELN [--station ...]`
- `sources/aviationweather.py`: `fetch_metars()` returns a source-neutral `RawResponse` for bronze
  (a `WeatherSource` `Protocol` is deferred until `parse()` or a second source exists)
- Timeouts, retries with backoff, logging instead of `print`
- `--hours N` to backfill history (the API returned a full week for KELN)
- Several stations: KELN plus nearby airports for comparisons in gold
- **Learn:** typer CLI, `typing.Protocol`, exceptions, `logging`, modules and imports

### M4: Locations
- Folded into M5: every METAR already includes `lat`, `lon`, `elev` and `name`,
  so `silver.location` is populated during the transform.
- Optional later: `weather-etl location add` using `stationinfo` for state/country.

### M5: `transform` → silver
- Migration: `silver.observation` with unique key `(location_id, observed_at, source)`
- `AviationWeatherSource.parse()` → list of pydantic `Observation` models
- Migration also creates `silver.location`, populated from each METAR's `lat`/`lon`/`elev`/`name` (upsert with `ON CONFLICT`)
- Keep source units with unit-suffixed column names (`temp_c`, `wind_speed_kt`); conversions (`temp_f`) as generated columns; keep the raw METAR string
- Idempotent: re-running produces no duplicates; track which bronze rows were processed
- Unit tests against the saved fixture
- **Learn:** pydantic validation, `Optional`/`None` handling, pytest fixtures and parametrize

### M6: `aggregate` → gold
- Migration: `gold.hourly_summary` and `gold.daily_summary` views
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
- Data-quality checks (gaps in hourly coverage, impossible values)
- Integration tests against a throwaway Postgres (testcontainers)
