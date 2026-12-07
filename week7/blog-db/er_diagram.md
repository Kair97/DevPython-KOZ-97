# ER-диаграмма блога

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

- `users` → `posts`: один-ко-многим (у пользователя много постов).
- `users` → `comments`: один-ко-многим.
- `posts` → `comments`: один-ко-многим.
- `posts` ↔ `tags`: многие-ко-многим через таблицу `post_tags`.
