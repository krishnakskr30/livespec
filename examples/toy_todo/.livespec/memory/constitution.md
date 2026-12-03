# Constitution — toy_todo

## 1. Coding standards
- All public functions are fully type-annotated.
- Public APIs carry a docstring naming inputs, outputs, and errors.

## 2. Testing
- Every REQ has at least one pytest node asserting its Acceptance.
- Tests live under `tests/` and run with `pytest -q`.

## 3. Spec-driven change management
- Every function that implements a requirement carries a `livespec: REQ-xxx` marker.
- `livespec drift-check --scope specs` MUST exit 0 before merging.

## 4. Architecture principles
- Domain layer (`src/todo.py`) is pure — no I/O, no globals except an in-memory store.
- Store mutations happen through explicit functions; no attribute setting from outside.

## 5. Security & privacy
- No secrets. No network.

## 6. Explainability
- Errors raise a typed exception; the exception class name is the reason code.
