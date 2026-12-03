# Spec: <feature name>

<!--
LiveSpec spec template.

Each requirement below is a REQ block. REQ IDs are stable, opaque, monotonic
identifiers (REQ-001, REQ-002, ...). Once assigned, a REQ ID is NEVER reused.
When a requirement is retired, mark it REMOVED via `livespec change new` and
`livespec sync` — do not delete it inline.

Code that implements a REQ MUST reference it via a `livespec: REQ-xxx` marker
in a docstring or comment near the implementation. Example:

    def add_todo(item: str) -> Todo:
        \"\"\"Add a new todo.

        livespec: REQ-001
        \"\"\"
        ...
-->

## Summary
One paragraph. What problem this feature solves and for whom.

## Non-goals
Bullet list. What this feature explicitly does NOT do.

## Requirements

<!-- REQ-001 -->
### REQ-001: <short imperative title>
**Statement.** A single, testable sentence stating what the system MUST do.

**Acceptance.** A checkable criterion. Prefer a concrete command:
- `pytest tests/test_<feature>.py::test_<name> -q` passes, OR
- `curl -s http://localhost:8000/<endpoint>` returns HTTP 200 with body matching `<schema>`.

**Notes.** Optional. Rationale, edge cases, links to design docs.

<!-- REQ-002 -->
### REQ-002: <short imperative title>
**Statement.** ...

**Acceptance.** ...

## Open questions
- Unresolved product / technical decisions that MUST be answered before implementation.
