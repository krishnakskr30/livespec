# toy_todo — the LiveSpec walking skeleton

This directory demonstrates the complete greenfield LiveSpec flow on a tiny
todo module. It is exercised by `tests/test_walking_skeleton.py`.

## Layout

```
toy_todo/
├── .livespec/
│   ├── memory/constitution.md
│   └── specs/001-add-todo/
│       ├── spec.md
│       ├── plan.md
│       └── tasks.md
├── src/todo.py           # implements REQ-001, REQ-002, REQ-003
└── tests/test_todo.py
```

## What you can try

Run the deterministic drift check against this example from the LiveSpec repo root:

```bash
livespec drift-check --scope specs --project-root examples/toy_todo
```

Expected: verdicts `ok` for REQ-001, REQ-002, REQ-003 (markers all present).

Then remove the `livespec: REQ-002` marker from `src/todo.py` and rerun; REQ-002
will flip to `orphan_spec` and the command will exit non-zero.
