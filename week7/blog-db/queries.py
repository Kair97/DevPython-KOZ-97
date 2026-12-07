from sqlalchemy import desc, event, func, select, text
from sqlalchemy.orm import joinedload, selectinload

from app.db import Session, engine
from app.models import Comment, Post, Tag, User

query_count = 0


@event.listens_for(engine, "before_cursor_execute")
def count_queries(conn, cursor, statement, parameters, context, executemany):
    global query_count
    query_count += 1


def show(title: str, rows) -> None:
    print(f"  {title}:")
    for row in rows:
        print("   ", tuple(row))


def join_two_tables(session) -> None:
    print("\n1. JOIN: post and its author")

    sql = text("""
        SELECT p.title, u.username
        FROM posts p
        JOIN users u ON u.id = p.author_id
        ORDER BY p.id
    """)
    show("SQL", session.execute(sql))

    stmt = select(Post.title, User.username).join(Post.author).order_by(Post.id)
    show("ORM", session.execute(stmt))


def group_by(session) -> None:
    print("\n2. GROUP BY: how many posts each user wrote")

    sql = text("""
        SELECT u.username, COUNT(p.id) AS posts
        FROM users u
        LEFT JOIN posts p ON p.author_id = u.id
        GROUP BY u.username
        ORDER BY posts DESC, u.username
    """)
    show("SQL", session.execute(sql))

    posts = func.count(Post.id).label("posts")
    stmt = (
        select(User.username, posts)
        .outerjoin(User.posts)
        .group_by(User.username)
        .order_by(desc(posts), User.username)
    )
    show("ORM", session.execute(stmt))


def top_n(session, n: int = 3) -> None:
    print(f"\n3. TOP-{n}: posts with most comments")

    sql = text("""
        SELECT p.title, COUNT(c.id) AS comments
        FROM posts p
        JOIN comments c ON c.post_id = p.id
        GROUP BY p.id, p.title
        ORDER BY comments DESC, p.id
        LIMIT :n
    """)
    show("SQL", session.execute(sql, {"n": n}))

    comments = func.count(Comment.id).label("comments")
    stmt = (
        select(Post.title, comments)
        .join(Post.comments)
        .group_by(Post.id, Post.title)
        .order_by(desc(comments), Post.id)
        .limit(n)
    )
    show("ORM", session.execute(stmt))


def filter_by_related(session, tag: str = "python") -> None:
    print(f"\n4. Filter by related table: posts with tag '{tag}'")

    sql = text("""
        SELECT p.title
        FROM posts p
        JOIN post_tags pt ON pt.post_id = p.id
        JOIN tags t ON t.id = pt.tag_id
        WHERE t.name = :tag
        ORDER BY p.id
    """)
    show("SQL", session.execute(sql, {"tag": tag}))

    stmt = select(Post.title).where(Post.tags.any(Tag.name == tag)).order_by(Post.id)
    show("ORM", session.execute(stmt))


def n_plus_one(session) -> None:
    global query_count
    print("\n5. N+1: every post with author and number of comments")

    sql = text("""
        SELECT p.title, u.username, COUNT(c.id) AS comments
        FROM posts p
        JOIN users u ON u.id = p.author_id
        LEFT JOIN comments c ON c.post_id = p.id
        GROUP BY p.id, p.title, u.username
        ORDER BY p.id
    """)
    show("SQL", session.execute(sql))

    session.expunge_all()
    query_count = 0
    posts = session.scalars(select(Post).order_by(Post.id)).all()
    rows = [(post.title, post.author.username, len(post.comments)) for post in posts]
    print(f"  ORM without loading options -> {query_count} queries (N+1 problem)")

    session.expunge_all()
    query_count = 0
    stmt = (
        select(Post)
        .options(joinedload(Post.author), selectinload(Post.comments))
        .order_by(Post.id)
    )
    posts = session.scalars(stmt).unique().all()
    rows = [(post.title, post.author.username, len(post.comments)) for post in posts]
    print(f"  ORM with joinedload + selectinload -> {query_count} queries")
    show("ORM", rows)


def main() -> None:
    with Session() as session:
        join_two_tables(session)
        group_by(session)
        top_n(session)
        filter_by_related(session)
        n_plus_one(session)


if __name__ == "__main__":
    main()
