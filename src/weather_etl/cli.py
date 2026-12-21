"""Command-line interface: `weather-etl <command>`."""

import logging
from typing import Annotated

import httpx
import typer

from weather_etl import bronze, db
from weather_etl.sources import aviationweather

DEFAULT_STATIONS = ["KELN", "KYKM", "KEAT", "KSMP", "KSEA"]

app = typer.Typer(
    help="Kittitas County weather ETL: bronze -> silver -> gold.", no_args_is_help=True
)
log = logging.getLogger("weather_etl")


@app.callback()
def configure(
    verbose: Annotated[bool, typer.Option("--verbose", "-v", help="Debug logging")] = False,
) -> None:
    """Runs before every subcommand: set up logging."""
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


@app.command()
def ingest(
    station: Annotated[
        list[str] | None,
        typer.Option("--station", "-s", help="ICAO station code; repeat for several"),
    ] = None,
    hours: Annotated[int, typer.Option(min=1, help="Hours of history to fetch")] = 2,
) -> None:
    """Fetch METARs and land the raw responses in bronze.raw_response."""
    stations = [code.upper() for code in (station or DEFAULT_STATIONS)]
    failures = 0
    with aviationweather.make_client() as client, db.connect() as conn:
        for code in stations:
            try:
                raw = aviationweather.fetch_metars(client, code, hours)
            except httpx.HTTPError as exc:
                log.error("%s: fetch failed: %s", code, exc)
                failures += 1
                continue
            bronze_id = bronze.insert_raw_response(conn, raw)
            conn.commit()
            count = len(raw.payload) if isinstance(raw.payload, list) else 0
            log.info(
                "%s: HTTP %s, %d observations -> bronze id %d",
                code,
                raw.http_status,
                count,
                bronze_id,
            )
    if failures:
        raise typer.Exit(code=1)
