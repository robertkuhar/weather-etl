import httpx

from weather_etl.sources import aviationweather as aw


def make_client(handler) -> httpx.Client:
    return httpx.Client(
        transport=httpx.MockTransport(handler), headers={"User-Agent": aw.USER_AGENT}
    )


def test_fetch_metars_builds_request_and_keeps_json():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["ids"] == "KELN"
        assert request.url.params["hours"] == "3"
        assert request.headers["User-Agent"].startswith("weather-etl/")
        return httpx.Response(200, json=[{"icaoId": "KELN", "temp": -0.6}])

    raw = aw.fetch_metars(make_client(handler), "KELN", 3)

    assert raw.source == "aviationweather.gov"
    assert raw.location_key == "KELN"
    assert raw.http_status == 200
    assert raw.payload == [{"icaoId": "KELN", "temp": -0.6}]


def test_fetch_metars_non_json_body_gives_none_payload():
    raw = aw.fetch_metars(
        make_client(lambda r: httpx.Response(502, text="<html>Bad Gateway</html>")), "KELN", 1
    )

    assert raw.http_status == 502
    assert raw.payload is None
