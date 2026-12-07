# Неделя 7 — схема блога: PostgreSQL, SQLAlchemy 2.0, Alembic

Схема блога из 5 таблиц, модели SQLAlchemy 2.0, миграции Alembic и 5 запросов: каждый на чистом SQL и через SQLAlchemy.

## ER-диаграмма

```mermaid
erDiagram
    users ||--o{ posts : writes
    users ||--o{ comments : writes
    posts ||--o{ comments : has
    posts ||--o{ post_tags : has
    tags ||--o{ post_tags : has

    users {
        int id PK
        varchar username UK
        varchar email UK
        timestamptz created_at
    }
    posts {
        int id PK
        varchar title
        text body
        int author_id FK
        timestamptz created_at
    }
    comments {
        int id PK
        text text
        int post_id FK
        int author_id FK
        timestamptz created_at
    }
    tags {
        int id PK
        varchar name UK
    }
    post_tags {
        int post_id PK, FK
        int tag_id PK, FK
    }
```

Та же диаграмма лежит в [er_diagram.md](er_diagram.md).

| Связь | Тип |
|---|---|
| users → posts | один-ко-многим |
| users → comments | один-ко-многим |
| posts → comments | один-ко-многим |
| posts ↔ tags (через `post_tags`) | многие-ко-многим |

## Запуск

PostgreSQL одной командой (как в уроке):

```bash
docker run -d --name pg -e POSTGRES_PASSWORD=postgres -p 5432:5432 postgres:16
docker exec -it pg createdb -U postgres blog
```

Проект:

```bash
cd week7/blog-db
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Адрес базы берётся из переменной `DATABASE_URL`. По умолчанию — `postgresql+psycopg://postgres:postgres@localhost:5432/blog` (см. `.env.example`). Если база другая:

```powershell
$env:DATABASE_URL = "postgresql+psycopg://USER:PASSWORD@localhost:5432/blog"
```

Миграции и данные:

```bash
alembic upgrade head
python seed.py
python queries.py
```

Другие команды Alembic:

```bash
alembic current
alembic downgrade base
alembic revision --autogenerate -m "describe change"
```

## Структура

```text
blog-db/
├── app/
│   ├── db.py         engine и Session
│   └── models.py     модели User, Post, Comment, Tag и таблица post_tags
├── alembic/
│   ├── env.py        берёт engine и Base.metadata из app
│   └── versions/
│       └── 0001_create_blog_tables.py
├── alembic.ini
├── seed.py           тестовые данные: 4 пользователя, 4 тега, 8 постов, 14 комментариев
├── queries.py        5 запросов, SQL + ORM
└── er_diagram.md
```

## Запросы и результаты

Результат `python queries.py` после `python seed.py`. SQL и ORM в каждом запросе возвращают одно и то же.

### 1. JOIN двух таблиц — пост и автор

```sql
SELECT p.title, u.username
FROM posts p
JOIN users u ON u.id = p.author_id
ORDER BY p.id
```

```python
select(Post.title, User.username).join(Post.author).order_by(Post.id)
```

```text
('Why I started learning Python', 'kairzhan')
('FastAPI in 10 minutes', 'kairzhan')
('JOIN explained simply', 'aida')
('My first backend job interview', 'bekzat')
('SQLAlchemy 2.0 models', 'bekzat')
('Notes about Alembic', 'dana')
('Indexes: when do you need them', 'aida')
('Async or sync endpoints', 'aida')
```

### 2. Агрегат с GROUP BY — сколько постов у каждого пользователя

```sql
SELECT u.username, COUNT(p.id) AS posts
FROM users u
LEFT JOIN posts p ON p.author_id = u.id
GROUP BY u.username
ORDER BY posts DESC, u.username
```

```python
posts = func.count(Post.id).label("posts")
select(User.username, posts).outerjoin(User.posts).group_by(User.username).order_by(desc(posts), User.username)
```

```text
('aida', 3)
('bekzat', 2)
('kairzhan', 2)
('dana', 1)
```

### 3. Топ-N — 3 поста с самым большим числом комментариев

```sql
SELECT p.title, COUNT(c.id) AS comments
FROM posts p
JOIN comments c ON c.post_id = p.id
GROUP BY p.id, p.title
ORDER BY comments DESC, p.id
LIMIT 3
```

```python
comments = func.count(Comment.id).label("comments")
select(Post.title, comments).join(Post.comments).group_by(Post.id, Post.title).order_by(desc(comments), Post.id).limit(3)
```

```text
('FastAPI in 10 minutes', 4)
('SQLAlchemy 2.0 models', 3)
('Why I started learning Python', 2)
```

### 4. Фильтр по связанной таблице — посты с тегом `python`

```sql
SELECT p.title
FROM posts p
JOIN post_tags pt ON pt.post_id = p.id
JOIN tags t ON t.id = pt.tag_id
WHERE t.name = 'python'
ORDER BY p.id
```

```python
select(Post.title).where(Post.tags.any(Tag.name == "python")).order_by(Post.id)
```

```text
('Why I started learning Python',)
('FastAPI in 10 minutes',)
('SQLAlchemy 2.0 models',)
('Async or sync endpoints',)
```

### 5. N+1 — каждый пост с автором и числом комментариев

На чистом SQL — один запрос:

```sql
SELECT p.title, u.username, COUNT(c.id) AS comments
FROM posts p
JOIN users u ON u.id = p.author_id
LEFT JOIN comments c ON c.post_id = p.id
GROUP BY p.id, p.title, u.username
ORDER BY p.id
```

**Проблема.** Если в ORM просто загрузить посты, а потом обращаться к `post.author` и `post.comments`, то SQLAlchemy делает отдельный запрос на каждое обращение (ленивая загрузка):

```python
posts = session.scalars(select(Post)).all()
for post in posts:
    post.author.username
    len(post.comments)
```

1 запрос на посты + 4 на авторов + 8 на комментарии = **13 запросов**. Чем больше постов, тем больше запросов — это и есть N+1.

**Исправление.** Сказать заранее, что связи нужно загрузить:

```python
select(Post).options(joinedload(Post.author), selectinload(Post.comments))
```

- `joinedload` — подтягивает автора тем же запросом через JOIN (хорошо для «один»);
- `selectinload` — грузит комментарии всех постов одним вторым запросом `WHERE post_id IN (...)` (хорошо для «много»).

Итог — **2 запроса** при любом количестве постов. Счётчик запросов сделан через `event.listens_for(engine, "before_cursor_execute")`.

```text
ORM without loading options -> 13 queries (N+1 problem)
ORM with joinedload + selectinload -> 2 queries
('Why I started learning Python', 'kairzhan', 2)
('FastAPI in 10 minutes', 'kairzhan', 4)
('JOIN explained simply', 'aida', 2)
('My first backend job interview', 'bekzat', 1)
('SQLAlchemy 2.0 models', 'bekzat', 3)
('Notes about Alembic', 'dana', 0)
('Indexes: when do you need them', 'aida', 0)
('Async or sync endpoints', 'aida', 2)
```
