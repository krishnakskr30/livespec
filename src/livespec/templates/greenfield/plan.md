# Plan: <feature name>

<!--
Technical blueprint. Written by the /livespec.plan slash command (or by a human)
AFTER spec.md is stable. Focus on shape and boundaries, not step-by-step tasks.
Tasks live in tasks.md.
-->

## Approach
One paragraph. High-level implementation strategy.

## Modules & data flow
- `path/to/module_a.py` — <role>
- `path/to/module_b.py` — <role>

```mermaid
flowchart LR
    Input --> ModuleA
    ModuleA --> ModuleB
    ModuleB --> Output
```

## Data model changes
- New dataclass / table / column: <name> — <purpose>
- Migration considerations (if any).

## Interfaces
| Function / endpoint | Inputs | Outputs | REQ IDs |
|---|---|---|---|
| `add_todo(item)` | `str` | `Todo` | REQ-001, REQ-003 |

## Dependencies
- New third-party packages (with rationale).
- New internal modules or services.

## Rollout / migration
- Backward-compat concerns.
- Feature flag or staged rollout, if applicable.

## Risks & mitigations
- Risk: ...
  - Mitigation: ...

## Explicit non-goals for this plan
- ...
