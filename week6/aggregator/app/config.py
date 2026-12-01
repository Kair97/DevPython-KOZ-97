from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    app_name: str = "Weather Aggregator"
    geo_url: str = "https://geocoding-api.open-meteo.com/v1/search"
    weather_url: str = "https://api.open-meteo.com/v1/forecast"
    timeout: float = 5.0
    retries: int = 3
    retry_delay: float = 0.5


@lru_cache
def get_settings() -> Settings:
    return Settings()
