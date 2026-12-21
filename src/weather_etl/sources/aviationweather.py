"""aviationweather.gov METAR source."""

import httpx

from weather_etl.bronze import RawResponse
from weather_etl.config import USER_AGENT

SOURCE = "aviationweather.gov"
METAR_URL = "https://aviationweather.gov/api/data/metar"


def make_client() -> httpx.Client:
    """HTTP client with our User-Agent, a timeout, and retries on connection failures."""
    return httpx.Client(
        headers={"User-Agent": USER_AGENT},
        timeout=30,
        transport=httpx.HTTPTransport(retries=3),
    )


def fetch_metars(client: httpx.Client, station: str, hours: int) -> RawResponse:
    """Fetch METARs for one station over the last `hours`; never interprets the data."""
    response = client.get(METAR_URL, params={"ids": station, "format": "json", "hours": hours})
    try:
        payload = response.json()
    except ValueError:  # empty body or non-JSON (e.g. an HTML error page)
        payload = None
    return RawResponse(
        source=SOURCE,
        location_key=station,
        request_url=str(response.url),
        http_status=response.status_code,
        payload=payload,
    )
