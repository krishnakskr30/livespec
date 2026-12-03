# Drift Report

<!--
This template documents the schema. `livespec drift-check` produces reports
matching this shape; the /livespec.drift slash command (BYOA semantic mode)
appends per-REQ verdicts here.
-->

**Project:** `<project_root>`
**Scope:** `specs | changes | all`
**Generated:** `<ISO-8601 timestamp>`

## Summary
| Verdict | Count |
|---|---|
| ok | 0 |
| drifted | 0 |
| uncertain | 0 |
| orphan_spec | 0 |
| orphan_code | 0 |

## Requirements

### REQ-001 — ok
Files: `src/foo.py:42`, `src/bar.py:17`

Evidence: `<one-sentence justification, or the model's reasoning trace>`.

### REQ-002 — drifted
Files: `src/baz.py`

Evidence: `<what changed in code that violates the spec's acceptance criteria>`.

**Action.** Either update the code to satisfy REQ-002, or start a delta
(`livespec change new update-req-002`) to modify the requirement.
