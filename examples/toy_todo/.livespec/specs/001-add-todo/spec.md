# Spec: add todo

## Summary
Give the toy_todo module a small in-memory API to add, list, and toggle todos.

## Non-goals
- Persistence.
- Concurrency.
- Multi-user scoping.

## Requirements

<!-- REQ-001 -->
### REQ-001: Add a todo item
**Statement.** `add_todo(title: str) -> Todo` MUST create a Todo with the given
title, `completed=False`, and a monotonically increasing integer id starting
at 1.

**Acceptance.** `pytest tests/test_todo.py::test_add_todo -q` passes.

<!-- REQ-002 -->
### REQ-002: List todos in insertion order
**Statement.** `list_todos() -> list[Todo]` MUST return every todo that has been
added, in the order they were added.

**Acceptance.** `pytest tests/test_todo.py::test_list_todos -q` passes.

<!-- REQ-003 -->
### REQ-003: Toggle a todo's completed flag
**Statement.** `toggle_todo(todo_id: int) -> Todo` MUST flip the `completed`
field of the todo with the given id and return the mutated Todo. If no todo
with that id exists, MUST raise `TodoNotFound`.

**Acceptance.** `pytest tests/test_todo.py::test_toggle_todo -q` passes,
including the not-found branch.

## Open questions
- (none)
