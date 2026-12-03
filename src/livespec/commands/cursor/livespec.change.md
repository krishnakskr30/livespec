# /livespec.change

Author a brownfield delta proposal under `.livespec/changes/<slug>/`.

## Preconditions

- `.livespec/` exists at the project root.
- The user has described a change to existing behavior (or you have inferred one).

## What to do

1. If `.livespec/changes/<slug>/` does not exist, ask the user to first run
   `livespec change new <slug>` from the terminal (this is a CLI concern, not
   yours), OR invoke it via a terminal command if you are permitted.
2. Fill in `proposal.md`: motivation, one-paragraph summary, impact, alternatives,
   out of scope, linked artifacts.
3. Fill in `delta-spec.md` using the strict grammar:
   - `## ADD REQ-<NNN>: <title>` blocks for new requirements. Choose the next
     unused REQ ID by scanning every `spec.md` and every archived change.
   - `## MODIFY REQ-<EXISTING-ID>: <optional new title>` for changed requirements,
     with a `**Before.**` and an `**After.**` line.
   - `## REMOVE REQ-<EXISTING-ID>` for retired requirements, with a `**Reason.**`.
4. Fill in `migration-notes.md`: mechanical steps to move the codebase from its
   current state to the post-delta state.
5. Do NOT modify `spec.md` yet — that happens via `livespec sync <slug>` after
   the delta is approved and implemented.

## Do not

- Do not delete or reorder existing REQs in `spec.md`.
- Do not implement code changes in this phase.

## Output

- Paths to the three files you authored / updated.
- A one-paragraph summary of the change.
- A prompt to run `/livespec.plan <slug>` next (or `/livespec.implement <slug>` if
  the change is small enough to skip planning).
