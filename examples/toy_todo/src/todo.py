"""In-memory todo module for the LiveSpec toy_todo example."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class Todo:
    id: int
    title: str
    completed: bool = False


class TodoNotFound(Exception):
    """Raised when toggle_todo cannot locate the given id."""


_STORE: List[Todo] = []
_NEXT_ID: int = 1


def add_todo(title: str) -> Todo:
    """Add a new todo with the given title.

    livespec: REQ-001
    """
    global _NEXT_ID
    todo = Todo(id=_NEXT_ID, title=title, completed=False)
    _NEXT_ID += 1
    _STORE.append(todo)
    return todo


def list_todos() -> List[Todo]:
    """Return every todo in insertion order.

    livespec: REQ-002
    """
    return list(_STORE)


def toggle_todo(todo_id: int) -> Todo:
    """Flip a todo's completed flag; raise TodoNotFound if missing.

    livespec: REQ-003
    """
    for todo in _STORE:
        if todo.id == todo_id:
            todo.completed = not todo.completed
            return todo
    raise TodoNotFound(f"no todo with id={todo_id}")


def _reset_for_tests() -> None:
    global _NEXT_ID
    _STORE.clear()
    _NEXT_ID = 1
