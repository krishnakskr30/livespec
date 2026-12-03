# Tasks: add todo

- [x] **T-001** — Create `src/todo.py` with `Todo` dataclass and `TodoNotFound` exception (REQ-001, REQ-003)
- [x] **T-002** — Implement `add_todo` (REQ-001) with `livespec: REQ-001` marker
- [x] **T-003** — Implement `list_todos` (REQ-002) with `livespec: REQ-002` marker
- [x] **T-004** — Implement `toggle_todo` (REQ-003) with `livespec: REQ-003` marker
- [x] **T-005** — Add `tests/test_todo.py::test_add_todo`, `::test_list_todos`, `::test_toggle_todo`
- [x] **T-006** — Run `livespec drift-check --scope specs` and confirm exit 0

## Definition of done
- All tasks above are checked.
- `pytest -q` is green.
- `livespec drift-check --scope specs` exits 0.
