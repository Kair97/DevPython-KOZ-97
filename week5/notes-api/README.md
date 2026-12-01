# Неделя 5 — Project 1: Notes REST API

CRUD для заметок на FastAPI. Данные хранятся в памяти.

## Запуск

```bash
cd week5/notes-api
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
fastapi dev app/main.py
```

Swagger UI: http://127.0.0.1:8000/docs

## Структура

```text
notes-api/
├── app/
│   ├── main.py          создание app, middleware, CORS, обработчики ошибок
│   ├── config.py        настройки (pydantic-settings, читает .env)
│   ├── deps.py          общие зависимости (пагинация)
│   ├── schemas.py       Pydantic-модели входа и выхода
│   └── routers/
│       └── notes.py     эндпоинты /notes
├── .env.example
└── requirements.txt
```

### Почему так

- **Каждый файл отвечает за одно.** Нужно поменять настройки — `config.py`, новая модель — `schemas.py`.
- **`routers/`** — когда появятся новые сущности (users, tags), для каждой будет свой файл-роутер, а `main.py` только подключает их через `include_router`.
- **`deps.py`** — пагинация нужна во многих эндпоинтах, поэтому она вынесена в одну зависимость и подключается через `Depends`.
- **`main.py`** собирает всё вместе и ничего не знает про логику заметок.
- Это каркас, который будет расти: на следующих неделях добавится база данных и слой сервисов.

## Эндпоинты

| Метод | Путь | Что делает | Код |
|---|---|---|---|
| GET | `/notes?limit=&offset=&done=&q=` | список с пагинацией и фильтрами | 200 |
| GET | `/notes/{id}` | одна заметка | 200 / 404 |
| POST | `/notes` | создать | 201 / 422 |
| PATCH | `/notes/{id}` | изменить только присланные поля | 200 / 404 / 422 |
| DELETE | `/notes/{id}` | удалить | 204 / 404 |

- `limit` — сколько вернуть (по умолчанию 10, максимум `PAGE_SIZE_MAX`);
- `offset` — сколько пропустить;
- `done=true/false` — фильтр по статусу;
- `q=текст` — поиск в title и text (без учёта регистра).

## Единый формат ошибки

Все ошибки (404, 422 и другие) возвращаются так:

```json
{"error": {"code": "not_found", "message": "Note 99 not found"}}
{"error": {"code": "validation_error", "message": "body.title: String should have at least 1 character"}}
```

Это делают два обработчика в `main.py`: для `HTTPException` и для `RequestValidationError`.

## Настройки

| Переменная | По умолчанию | Что значит |
|---|---|---|
| `APP_NAME` | `Notes API` | название в Swagger |
| `PAGE_SIZE_MAX` | `50` | максимальный `limit` |

## Middleware и CORS

- Middleware `log_requests` пишет в лог каждый запрос: `GET /notes -> 200 (4.8 ms)`.
- CORS разрешён для `http://localhost:3000` (там будет фронтенд).
