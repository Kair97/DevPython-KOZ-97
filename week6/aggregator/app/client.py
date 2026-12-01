import asyncio

import httpx

from app.config import Settings
from app.schemas import CityWeather


class ExternalAPIError(Exception):
    pass


class CityNotFound(Exception):
    pass


class WeatherClient:
    def __init__(self, http: httpx.AsyncClient, settings: Settings):
        self.http = http
        self.settings = settings

    async def get_json(self, url: str, params: dict) -> dict:
        retries = self.settings.retries

        for attempt in range(1, retries + 1):
            try:
                response = await self.http.get(url, params=params)
            except httpx.TimeoutException:
                if attempt == retries:
                    raise ExternalAPIError("Weather service timeout")
                await asyncio.sleep(self.settings.retry_delay * attempt)
                continue
            except httpx.RequestError:
                raise ExternalAPIError("Weather service is unreachable")

            if response.status_code >= 500:
                if attempt == retries:
                    raise ExternalAPIError(f"Weather service error {response.status_code}")
                await asyncio.sleep(self.settings.retry_delay * attempt)
                continue

            if response.status_code != 200:
                raise ExternalAPIError(f"Weather service returned {response.status_code}")

            return response.json()

        raise ExternalAPIError("Weather service error")

    async def get_city_weather(self, name: str) -> CityWeather:
        geo = await self.get_json(self.settings.geo_url, {"name": name, "count": 1})
        results = geo.get("results")
        if not results:
            raise CityNotFound(f"City '{name}' not found")

        place = results[0]
        data = await self.get_json(
            self.settings.weather_url,
            {
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m,wind_speed_10m",
            },
        )

        try:
            current = data["current"]
            return CityWeather(
                city=place["name"],
                country=place.get("country", ""),
                temperature=current["temperature_2m"],
                wind_speed=current["wind_speed_10m"],
            )
        except (KeyError, TypeError):
            raise ExternalAPIError("Weather service returned unexpected data")
