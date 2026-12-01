# Неделя 6 — Project 2: сервис-агрегатор погоды

Сервис ходит во внешний API погоды, превращает ответ в свои модели и отдаёт через FastAPI.

## Какой API

[Open-Meteo](https://open-meteo.com) — бесплатный, **ключ не нужен**.

- Geocoding API — по названию города находит координаты;
- Forecast API — по координатам отдаёт текущую температуру и ветер.

Адреса API, таймаут и количество повторов задаются через `.env`. В репозитории только `.env.example`, сам `.env` в `.gitignore`. Если позже понадобится API с ключом, ключ тоже кладётся в `.env`.

## Запуск

```bash
cd week6/aggregator
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
fastapi dev app/main.py
```

Swagger UI: http://127.0.0.1:8000/docs

## Тесты

```bash
pytest -v
```

Тесты не ходят в интернет: внешний API подменяется через `httpx.MockTransport` и `app.dependency_overrides`.

## Эндпоинты

| Метод | Путь | Что делает |
|---|---|---|
| GET | `/weather/{city}` | погода в одном городе |
| GET | `/compare?cities=Almaty,Astana,Shymkent` | погода в нескольких городах **параллельно** (`asyncio.gather`) + самый тёплый и самый холодный |

Пример:

```json
GET /compare?cities=Almaty,Astana,Shymkent

{
  "cities": [
    {"city": "Almaty", "country": "Kazakhstan", "temperature": 4.1, "wind_speed": 3.1},
    {"city": "Astana", "country": "Kazakhstan", "temperature": -12.5, "wind_speed": 7.2},
    {"city": "Shymkent", "country": "Kazakhstan", "temperature": 10.1, "wind_speed": 2.9}
  ],
  "warmest": "Shymkent",
  "coldest": "Astana"
}
```

## Структура

```text
aggregator/
├── app/
│   ├── main.py      эндпоинты, обработчики ошибок, зависимость get_client
│   ├── client.py    клиент внешнего API (httpx.AsyncClient, таймаут, повторы)
│   ├── schemas.py   свои Pydantic-модели ответа
│   └── config.py    настройки из .env
├── tests/
│   └── test_api.py  6 тестов на pytest + TestClient
├── .env.example
├── pytest.ini
└── requirements.txt
```

## Как выполнены требования

| Требование | Где |
|---|---|
| Отдельный клиент на `httpx.AsyncClient` с таймаутом | `app/client.py`, `get_client` в `main.py` |
| Повтор при 5xx и таймауте | `WeatherClient.get_json`: до `RETRIES` попыток, пауза растёт |
| Чужая схема не утекает наружу | ответ Open-Meteo (`temperature_2m`, `wind_speed_10m`) превращается в `CityWeather` (`temperature`, `wind_speed`) |
| Параллельные запросы | `/compare` — `asyncio.gather` |
| Ошибки внешнего API → понятный ответ | `ExternalAPIError` → `502 {"error": {"code": "bad_gateway", ...}}`, неизвестный город → `404` |
| 3+ теста без сети | `tests/test_api.py` — 6 тестов |
