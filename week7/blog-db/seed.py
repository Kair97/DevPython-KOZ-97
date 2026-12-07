from sqlalchemy import select

from app.db import Session
from app.models import Comment, Post, Tag, User


def main() -> None:
    with Session() as session:
        if session.scalar(select(User).limit(1)):
            print("Database already has data")
            return

        aida = User(username="aida", email="aida@example.com")
        bekzat = User(username="bekzat", email="bekzat@example.com")
        dana = User(username="dana", email="dana@example.com")
        kairzhan = User(username="kairzhan", email="kairzhan@example.com")

        python = Tag(name="python")
        fastapi = Tag(name="fastapi")
        sql = Tag(name="sql")
        career = Tag(name="career")

        posts = [
            Post(title="Why I started learning Python", body="...", author=kairzhan, tags=[python, career]),
            Post(title="FastAPI in 10 minutes", body="...", author=kairzhan, tags=[python, fastapi]),
            Post(title="JOIN explained simply", body="...", author=aida, tags=[sql]),
            Post(title="Indexes: when do you need them", body="...", author=aida, tags=[sql]),
            Post(title="Async or sync endpoints", body="...", author=aida, tags=[python, fastapi]),
            Post(title="My first backend job interview", body="...", author=bekzat, tags=[career]),
            Post(title="SQLAlchemy 2.0 models", body="...", author=bekzat, tags=[python, sql]),
            Post(title="Notes about Alembic", body="...", author=dana, tags=[sql]),
        ]

        comment_plan = {
            0: [(aida, "Good start!"), (dana, "Same story for me")],
            1: [(aida, "Very clear"), (bekzat, "Thanks"), (dana, "Can you show Depends?"), (aida, "Waiting for part 2")],
            2: [(kairzhan, "Finally understood LEFT JOIN"), (bekzat, "Nice pictures")],
            4: [(kairzhan, "I use async everywhere"), (dana, "Not always needed")],
            5: [(aida, "Good luck!")],
            6: [(kairzhan, "Mapped[] is cool"), (aida, "Helpful"), (dana, "Bookmarked")],
        }

        for index, items in comment_plan.items():
            for author, text in items:
                posts[index].comments.append(Comment(author=author, text=text))

        session.add_all(posts)
        session.commit()
        print("Added 4 users, 4 tags, 8 posts, 14 comments")


if __name__ == "__main__":
    main()
