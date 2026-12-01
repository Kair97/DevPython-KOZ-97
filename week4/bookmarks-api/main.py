from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, Field, HttpUrl

app = FastAPI(title="Bookmarks API")


class BookmarkCreate(BaseModel):
    url: HttpUrl
    title: str = Field(min_length=1, max_length=200)
    tags: list[str] = []


class BookmarkRead(BaseModel):
    id: int
    url: HttpUrl
    title: str
    tags: list[str]


bookmarks: dict[int, BookmarkRead] = {}
next_id = 1


def get_or_404(bookmark_id: int) -> BookmarkRead:
    if bookmark_id not in bookmarks:
        raise HTTPException(status_code=404, detail="Bookmark not found")
    return bookmarks[bookmark_id]


@app.get("/bookmarks", response_model=list[BookmarkRead])
def list_bookmarks():
    return list(bookmarks.values())


@app.get("/bookmarks/{bookmark_id}", response_model=BookmarkRead)
def get_bookmark(bookmark_id: int):
    return get_or_404(bookmark_id)


@app.post("/bookmarks", response_model=BookmarkRead, status_code=status.HTTP_201_CREATED)
def create_bookmark(data: BookmarkCreate):
    global next_id
    bookmark = BookmarkRead(id=next_id, **data.model_dump())
    bookmarks[next_id] = bookmark
    next_id += 1
    return bookmark


@app.put("/bookmarks/{bookmark_id}", response_model=BookmarkRead)
def replace_bookmark(bookmark_id: int, data: BookmarkCreate):
    get_or_404(bookmark_id)
    bookmark = BookmarkRead(id=bookmark_id, **data.model_dump())
    bookmarks[bookmark_id] = bookmark
    return bookmark


@app.delete("/bookmarks/{bookmark_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_bookmark(bookmark_id: int):
    get_or_404(bookmark_id)
    del bookmarks[bookmark_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)
