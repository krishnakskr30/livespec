# Project Constitution

<!--
This is the LiveSpec constitution: architectural principles applied uniformly to
every feature in this project. Agents MUST read and obey this file before
running /livespec.specify, /livespec.plan, /livespec.tasks, or /livespec.implement.

Edit freely. Keep it short and enforceable. Each rule should be checkable by a
reviewer or a tool.
-->

## 1. Coding standards
- All public functions and methods are fully type-annotated.
- Public APIs have docstrings summarizing intent, arguments, return, and errors.
- Dead code is removed in the same PR that stops using it.

## 2. Testing
- Every new REQ has at least one automated test asserting its acceptance criteria.
- Tests live under `tests/` and are runnable with `pytest -q`.
- No test is skipped without a linked issue or a `@pytest.mark.skip(reason=...)`.

## 3. Spec-driven change management
- All non-trivial code changes reference at least one `REQ-xxx` marker in the code.
- Requirements never change silently — they are updated via
  `livespec change new` and merged via `livespec sync`.
- `livespec drift-check` MUST pass on every merged commit.

## 4. Architecture principles
<!--
Replace this block with your project's real architectural rules. Examples:

- Layers: domain / application / infrastructure. Domain must not import infra.
- Errors: no bare `except`; wrap third-party errors at boundaries.
- Concurrency: only `asyncio`; no threads or process pools.
-->
- (define your architectural rules here)

## 5. Security & privacy
- No secrets in source, tests, or specs. Use environment variables.
- User-supplied inputs are validated at the boundary.

## 6. Explainability
- User-facing decisions carry a machine-readable reason code alongside the human
  message, so that behavior can be traced.
