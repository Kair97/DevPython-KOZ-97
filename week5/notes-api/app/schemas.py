from datetime import datetime

from pydantic import BaseModel, Field


class NoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    text: str = ""
    done: bool = False


class NoteUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    text: str | None = None
    done: bool | None = None


class NoteRead(BaseModel):
    id: int
    title: str
    text: str
    done: bool
    created_at: datetime


class Pagination(BaseModel):
    limit: int
    offset: int
