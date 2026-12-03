# Constitution — clustering_case_study

## 1. Coding standards
- All public functions are fully type-annotated.
- Public APIs carry a docstring describing intent, inputs, outputs, and errors.
- Dataclasses over raw dicts for structured domain data.

## 2. Testing
- Every REQ has at least one pytest node named in its Acceptance line.
- Tests live under `tests/` and run with `pytest -q`.

## 3. Spec-driven change management
- Every function that implements a requirement carries a `livespec: REQ-xxx` marker.
- `livespec drift-check --scope all` MUST exit 0 before merging.
- Hard-rule changes MUST go through a brownfield delta, never inline in `spec.md`.

## 4. Architecture principles
- Stages are strict and explainable: pair evaluation, connected-component
  clustering, singleton merging. Each stage lives in its own function.
- Reason codes are first-class strings, sorted and deduplicated where they
  accumulate across stages.
- Hard constraints (region, category, requires_solo) live in `rule_engine.py`,
  never inline in clustering.

## 5. Security & privacy
- No PII other than opaque member IDs and coordinates.
- No network I/O in the domain layer.

## 6. Explainability
- Every cluster carries a sorted, deduplicated `reason_codes` list.
- Singleton clusters ALWAYS carry the reason code that explains WHY they are
  alone (e.g. `SOLO_REQUIRED`, `NO_COMPATIBLE_MATCH`).
