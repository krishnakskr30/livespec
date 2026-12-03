# Tasks: <feature name>

<!--
Ordered, minimal, checkable tasks. Each task should be small enough that a
single /livespec.role.coder invocation can complete it without further planning.

Every task references one or more REQ IDs from spec.md. The `livespec: REQ-xxx`
markers in the resulting code MUST match.
-->

- [ ] **T-001** — Scaffold module `<path>` (REQ-001)
- [ ] **T-002** — Implement `<function>` (REQ-001)
  - Signature: `def <fn>(arg: T) -> R:`
  - Add `livespec: REQ-001` marker in the docstring.
- [ ] **T-003** — Add unit tests in `tests/<file>` (REQ-001)
- [ ] **T-004** — Run `livespec drift-check --scope specs` and resolve any drift.

## Definition of done
- All tasks above are checked.
- `pytest -q` is green.
- `livespec drift-check --scope specs` exits 0.
- Constitution rules are respected (reviewer persona confirms).
