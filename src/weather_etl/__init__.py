"""weather-etl: aviationweather.gov METARs into Postgres, bronze/silver/gold."""

from weather_etl.cli import app


def main() -> None:
    app()
