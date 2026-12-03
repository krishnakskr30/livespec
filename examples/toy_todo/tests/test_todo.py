"""Tests for the toy_todo example.

Each test asserts the Acceptance criterion of one REQ from
``.livespec/specs/001-add-todo/spec.md``.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent / "src"))

from todo import (  # noqa: E402
    Todo,
    TodoNotFound,
    _reset_for_tests,
    add_todo,
    list_todos,
    toggle_todo,
)


@pytest.fixture(autouse=True)
def _fresh_store() -> None:
    _reset_for_tests()


def test_add_todo() -> None:
    """livespec: REQ-001"""
    todo = add_todo("write spec")
    assert isinstance(todo, Todo)
    assert todo.id == 1
    assert todo.title == "write spec"
    assert todo.completed is False

    second = add_todo("write code")
    assert second.id == 2


def test_list_todos() -> None:
    """livespec: REQ-002"""
    add_todo("a")
    add_todo("b")
    add_todo("c")
    titles = [t.title for t in list_todos()]
    assert titles == ["a", "b", "c"]


def test_toggle_todo() -> None:
    """livespec: REQ-003"""
    t = add_todo("toggle me")
    toggled = toggle_todo(t.id)
    assert toggled.completed is True
    toggled_again = toggle_todo(t.id)
    assert toggled_again.completed is False

    with pytest.raises(TodoNotFound):
        toggle_todo(9999)
