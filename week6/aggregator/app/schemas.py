from pydantic import BaseModel


class CityWeather(BaseModel):
    city: str
    country: str
    temperature: float
    wind_speed: float


class CompareResult(BaseModel):
    cities: list[CityWeather]
    warmest: str
    coldest: str
