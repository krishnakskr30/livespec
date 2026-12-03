# Plan: add todo

## Approach
A single module `src/todo.py` holds an in-memory store keyed by id.
Public functions are `add_todo`, `list_todos`, `toggle_todo`. Errors raise
`TodoNotFound`.

## Modules & data flow
- `src/todo.py` — dataclass `Todo`, in-memory `_STORE`, three public functions.

## Interfaces
| Function | Inputs | Outputs | REQ IDs |
|---|---|---|---|
| `add_todo(title)` | `str` | `Todo` | REQ-001 |
| `list_todos()` | (none) | `list[Todo]` | REQ-002 |
| `toggle_todo(id)` | `int` | `Todo` (raises `TodoNotFound`) | REQ-003 |

## Dependencies
Standard library only.

## Rollout / migration
N/A — greenfield.

## Risks & mitigations
- Global mutable state: acceptable for the example; documented in the constitution.
