# Неделя 4 — Bookmarks API

REST API закладок на FastAPI. Данные хранятся в памяти (словарь), после перезапуска сервера всё стирается.

## Запуск

```bash
cd week4/bookmarks-api
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
fastapi dev main.py
```

или

```bash
uvicorn main:app --reload
```

Swagger UI: http://127.0.0.1:8000/docs

![Swagger UI](swagger.jpg)

## Эндпоинты

| Метод | Путь | Что делает | Код |
|---|---|---|---|
| GET | `/bookmarks` | список всех закладок | 200 |
| GET | `/bookmarks/{id}` | одна закладка | 200 / 404 |
| POST | `/bookmarks` | создать | 201 / 422 |
| PUT | `/bookmarks/{id}` | заменить целиком | 200 / 404 / 422 |
| DELETE | `/bookmarks/{id}` | удалить | 204 / 404 |

## Модели

- `BookmarkCreate` — что присылает клиент: `url` (`HttpUrl`), `title` (1–200 символов), `tags` (список строк, по умолчанию пустой).
- `BookmarkRead` — что отдаёт сервер: то же самое + `id`.

## Пример

```json
POST /bookmarks
{"url": "https://python.org", "title": "Python", "tags": ["dev"]}

201 Created
{"id": 1, "url": "https://python.org/", "title": "Python", "tags": ["dev"]}
```

Неверный url:

```json
POST /bookmarks
{"url": "not-a-url", "title": "Test"}

422 Unprocessable Entity
{"detail": [{"type": "url_parsing", "loc": ["body", "url"],
  "msg": "Input should be a valid URL, relative URL without a base", ...}]}
```

`loc` показывает, какое поле неправильное, `msg` — что именно не так.
