import httpx
from fastapi.testclient import TestClient

from app.client import WeatherClient
from app.config import Settings
from app.main import app, get_client

CITIES = {
    "Almaty": {"name": "Almaty", "country": "Kazakhstan", "latitude": 43.25, "longitude": 76.92},
    "Astana": {"name": "Astana", "country": "Kazakhstan", "latitude": 51.18, "longitude": 71.45},
}

TEMPERATURES = {43.25: 5.0, 51.18: -12.5}

test_settings = Settings(retries=3, retry_delay=0)


def fake_api(request: httpx.Request) -> httpx.Response:
    if "geocoding" in request.url.host:
        name = request.url.params["name"]
        if name in CITIES:
            return httpx.Response(200, json={"results": [CITIES[name]]})
        return httpx.Response(200, json={})

    latitude = float(request.url.params["latitude"])
    return httpx.Response(
        200,
        json={"current": {"temperature_2m": TEMPERATURES[latitude], "wind_speed_10m": 3.0}},
    )


def broken_api(request: httpx.Request) -> httpx.Response:
    return httpx.Response(503, json={"error": "down"})


def use_api(handler):
    async def override():
        transport = httpx.MockTransport(handler)
        async with httpx.AsyncClient(transport=transport) as http:
            yield WeatherClient(http, test_settings)

    app.dependency_overrides[get_client] = override
    return TestClient(app)


def test_weather_for_one_city():
    client = use_api(fake_api)
    response = client.get("/weather/Almaty")

    assert response.status_code == 200
    assert response.json() == {
        "city": "Almaty",
        "country": "Kazakhstan",
        "temperature": 5.0,
        "wind_speed": 3.0,
    }


def test_unknown_city_gives_404():
    client = use_api(fake_api)
    response = client.get("/weather/Atlantis")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "city_not_found"


def test_compare_many_cities():
    client = use_api(fake_api)
    response = client.get("/compare", params={"cities": "Almaty, Astana"})

    assert response.status_code == 200
    data = response.json()
    assert len(data["cities"]) == 2
    assert data["warmest"] == "Almaty"
    assert data["coldest"] == "Astana"


def test_external_error_gives_502():
    client = use_api(broken_api)
    response = client.get("/weather/Almaty")

    assert response.status_code == 502
    assert response.json()["error"]["code"] == "bad_gateway"


def test_client_retries_on_5xx():
    calls = []

    def flaky_api(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.host)
        if len(calls) == 1:
            return httpx.Response(500)
        return fake_api(request)

    client = use_api(flaky_api)
    response = client.get("/weather/Astana")

    assert response.status_code == 200
    assert len(calls) == 3


def test_client_retries_on_timeout():
    calls = []

    def slow_api(request: httpx.Request) -> httpx.Response:
        calls.append(1)
        raise httpx.ReadTimeout("too slow", request=request)

    client = use_api(slow_api)
    response = client.get("/weather/Almaty")

    assert response.status_code == 502
    assert len(calls) == 3
