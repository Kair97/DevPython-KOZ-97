import asyncio
from typing import Annotated

import httpx
from fastapi import Depends, FastAPI, Query, Request
from fastapi.responses import JSONResponse

from app.client import CityNotFound, ExternalAPIError, WeatherClient
from app.config import get_settings
from app.schemas import CityWeather, CompareResult

settings = get_settings()

app = FastAPI(title=settings.app_name)


async def get_client():
    async with httpx.AsyncClient(timeout=settings.timeout) as http:
        yield WeatherClient(http, settings)


def error_response(status_code: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message}},
    )


@app.exception_handler(ExternalAPIError)
async def external_error_handler(request: Request, exc: ExternalAPIError):
    return error_response(502, "bad_gateway", str(exc))


@app.exception_handler(CityNotFound)
async def city_not_found_handler(request: Request, exc: CityNotFound):
    return error_response(404, "city_not_found", str(exc))


@app.get("/weather/{city}", response_model=CityWeather)
async def get_weather(city: str, client: Annotated[WeatherClient, Depends(get_client)]):
    return await client.get_city_weather(city)


@app.get("/compare", response_model=CompareResult)
async def compare(
    client: Annotated[WeatherClient, Depends(get_client)],
    cities: str = Query(examples=["Almaty,Astana,Shymkent"]),
):
    names = [name.strip() for name in cities.split(",") if name.strip()]
    if not names:
        return error_response(422, "validation_error", "Give at least one city")

    tasks = [client.get_city_weather(name) for name in names]
    results = await asyncio.gather(*tasks)

    warmest = max(results, key=lambda item: item.temperature)
    coldest = min(results, key=lambda item: item.temperature)

    return CompareResult(cities=results, warmest=warmest.city, coldest=coldest.city)
