# Migration Notes: <slug>

<!--
The mechanical steps a human or an agent must run to move the codebase from
its current state to a state that satisfies `delta-spec.md`. This is *not*
part of `spec.md`; it is a one-shot operational checklist.
-->

## Preconditions
- [ ] Current branch is up to date with main.
- [ ] `pytest -q` passes.
- [ ] `livespec drift-check --scope specs` exits 0.

## Steps
- [ ] Update code to satisfy new / modified REQs (add `livespec: REQ-xxx` markers).
- [ ] Add / update tests referenced in each REQ's Acceptance line.
- [ ] Run `livespec sync <slug>` to merge the delta into `spec.md`.
- [ ] Run `livespec drift-check --scope specs` and confirm it exits 0.
- [ ] Update `README.md` or docs if user-facing behavior changed.

## Rollback
- Revert the sync commit; `spec.md` reverts to the pre-sync state.
- If code was already shipped, add a follow-up delta that reverses the change.

## Data / infra changes (if any)
- Schema migrations:
- Config or feature-flag flips:
- Observability changes:
