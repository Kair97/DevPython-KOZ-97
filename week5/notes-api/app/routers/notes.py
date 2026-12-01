from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.deps import get_pagination
from app.schemas import NoteCreate, NoteRead, NoteUpdate, Pagination

router = APIRouter(prefix="/notes", tags=["notes"])

notes: dict[int, NoteRead] = {}
next_id = 1


def get_note_or_404(note_id: int) -> NoteRead:
    if note_id not in notes:
        raise HTTPException(status_code=404, detail=f"Note {note_id} not found")
    return notes[note_id]


@router.get("", response_model=list[NoteRead])
def list_notes(
    page: Annotated[Pagination, Depends(get_pagination)],
    done: bool | None = None,
    q: str | None = None,
):
    result = list(notes.values())

    if done is not None:
        result = [note for note in result if note.done == done]

    if q:
        word = q.lower()
        result = [note for note in result if word in note.title.lower() or word in note.text.lower()]

    return result[page.offset : page.offset + page.limit]


@router.get("/{note_id}", response_model=NoteRead)
def get_note(note_id: int):
    return get_note_or_404(note_id)


@router.post("", response_model=NoteRead, status_code=status.HTTP_201_CREATED)
def create_note(data: NoteCreate):
    global next_id
    note = NoteRead(id=next_id, created_at=datetime.now(timezone.utc), **data.model_dump())
    notes[next_id] = note
    next_id += 1
    return note


@router.patch("/{note_id}", response_model=NoteRead)
def update_note(note_id: int, data: NoteUpdate):
    note = get_note_or_404(note_id)
    changes = data.model_dump(exclude_unset=True, exclude_none=True)
    updated = note.model_copy(update=changes)
    notes[note_id] = updated
    return updated


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id: int):
    get_note_or_404(note_id)
    del notes[note_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)
